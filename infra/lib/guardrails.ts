/**
 * Guardrails: pure checks over a synthesized CloudFormation template (design §15, R9.1, AGENTS §7).
 *
 * Each guard returns a list of violations, empty when the template is fine. The stack tests and
 * app.test.ts run them on every template; guardrails.test.ts proves each one catches a template
 * broken on purpose, so a guard that passes everything cannot go unnoticed.
 */

export interface CfnTemplate {
  Resources?: Record<string, { Type: string; Properties?: any; [k: string]: any }>;
  [k: string]: any;
}

type Guard = (t: CfnTemplate) => string[];

const entries = (t: CfnTemplate) => Object.entries(t.Resources ?? {});
const ofType = (t: CfnTemplate, ...types: string[]) => entries(t).filter(([, r]) => types.includes(r.Type));
const asArray = <T>(v: T | T[] | undefined): T[] => (v === undefined ? [] : Array.isArray(v) ? v : [v]);

/** Renders a CloudFormation value to text, joining Fn::Join parts, so prefixes can be read off it. */
export function render(v: any): string {
  if (typeof v === 'string') return v;
  if (v && typeof v === 'object') {
    if (Array.isArray(v['Fn::Join'])) {
      const [sep, parts] = v['Fn::Join'];
      return (parts as any[]).map(render).join(sep);
    }
    if (v.Ref) return `\${${v.Ref}}`;
    if (v['Fn::GetAtt']) return `\${${asArray(v['Fn::GetAtt']).join('.')}}`;
    if (v['Fn::ImportValue']) return `\${Import:${render(v['Fn::ImportValue'])}}`;
    if (v['Fn::Sub']) return render(asArray(v['Fn::Sub'])[0]);
  }
  return JSON.stringify(v);
}

/** No NAT gateway (R3.2, AGENTS §11 rule 3). */
export const natGateways: Guard = (t) => ofType(t, 'AWS::EC2::NatGateway').map(([id]) => `${id}: NAT gateway`);

/** No internet gateway, gateway attachment or egress-only gateway (R3.2). */
export const internetGateways: Guard = (t) =>
  ofType(t, 'AWS::EC2::InternetGateway', 'AWS::EC2::VPCGatewayAttachment', 'AWS::EC2::EgressOnlyInternetGateway').map(
    ([id, r]) => `${id}: ${r.Type}`,
  );

/** No subnet that hands out public IPs (R3.2). */
export const publicSubnets: Guard = (t) =>
  ofType(t, 'AWS::EC2::Subnet')
    .filter(([, r]) => r.Properties?.MapPublicIpOnLaunch === true || r.Properties?.AssignIpv6AddressOnCreation === true)
    .map(([id]) => `${id}: subnet assigns public addresses`);

/** No route to 0.0.0.0/0 or ::/0 (R3.2). */
export const defaultRoutes: Guard = (t) =>
  ofType(t, 'AWS::EC2::Route')
    .filter(([, r]) => r.Properties?.DestinationCidrBlock === '0.0.0.0/0' || r.Properties?.DestinationIpv6CidrBlock === '::/0')
    .map(([id]) => `${id}: default route`);

const BPA_FLAGS = ['BlockPublicAcls', 'BlockPublicPolicy', 'IgnorePublicAcls', 'RestrictPublicBuckets'];
const isAnyone = (p: any) => p === '*' || (p && typeof p === 'object' && asArray(p.AWS).includes('*'));

/** No bucket that allows public access: all four Block Public Access flags on, no public ACL, no open Allow (R4.1). */
export const publicBuckets: Guard = (t) => {
  const out: string[] = [];
  for (const [id, r] of ofType(t, 'AWS::S3::Bucket')) {
    const bpa = r.Properties?.PublicAccessBlockConfiguration ?? {};
    for (const flag of BPA_FLAGS) if (bpa[flag] !== true) out.push(`${id}: ${flag} is not true`);
    const acl = r.Properties?.AccessControl;
    if (acl && /Public|AuthenticatedRead/.test(acl)) out.push(`${id}: public ACL ${acl}`);
  }
  for (const [id, r] of ofType(t, 'AWS::S3::BucketPolicy')) {
    for (const s of asArray(r.Properties?.PolicyDocument?.Statement)) {
      if (s.Effect === 'Allow' && isAnyone(s.Principal) && !s.Condition) out.push(`${id}: Allow to anyone with no condition`);
    }
  }
  return out;
};

/** Every bucket's policy denies requests that are not TLS (R4.1, aws.md › Data: enforceSSL). */
export const nonTlsBuckets: Guard = (t) => {
  const tlsDenied = new Set<string>();
  for (const [, r] of ofType(t, 'AWS::S3::BucketPolicy')) {
    const denies = asArray(r.Properties?.PolicyDocument?.Statement).some(
      (s: any) => s.Effect === 'Deny' && isAnyone(s.Principal) && s.Condition?.Bool?.['aws:SecureTransport'] === 'false',
    );
    if (denies) tlsDenied.add(render(r.Properties?.Bucket));
  }
  return ofType(t, 'AWS::S3::Bucket')
    .filter(([id]) => !tlsDenied.has(`\${${id}}`))
    .map(([id]) => `${id}: no bucket policy statement denies non-TLS requests`);
};

const S3_WRITE = /^(\*|s3:\*|s3:(Put|Delete|Abort|Replicate|Restore|Create|Copy|Update|Bypass)\w*)$/;
const WRITE_PREFIXES = ['results/', 'runs/', 'viewer-data/', 'worlds/'];

/** Roles that ECS tasks can assume (the task and execution roles). */
function ecsTaskRoles(t: CfnTemplate): string[] {
  return ofType(t, 'AWS::IAM::Role')
    .filter(([, r]) =>
      asArray(r.Properties?.AssumeRolePolicyDocument?.Statement).some((s: any) => asArray(s.Principal?.Service).includes('ecs-tasks.amazonaws.com')),
    )
    .map(([id]) => id);
}

/** A task role may write only under results/, runs/, viewer-data/ and worlds/ (R6.1, AGENTS §7). */
export const taskRoleWritesOutsidePrefixes: Guard = (t) => {
  const out: string[] = [];
  const roles = ecsTaskRoles(t);
  const statementsOf = (roleId: string): any[] => {
    const inline = asArray(t.Resources![roleId].Properties?.Policies).flatMap((p: any) => asArray(p.PolicyDocument?.Statement));
    const attached = ofType(t, 'AWS::IAM::Policy', 'AWS::IAM::ManagedPolicy')
      .filter(([, p]) => asArray(p.Properties?.Roles).some((r: any) => r?.Ref === roleId))
      .flatMap(([, p]) => asArray(p.Properties?.PolicyDocument?.Statement));
    return [...inline, ...attached];
  };
  for (const roleId of roles) {
    if (asArray(t.Resources![roleId].Properties?.ManagedPolicyArns).length > 0) out.push(`${roleId}: has managed policies`);
    for (const s of statementsOf(roleId)) {
      if (s.Effect !== 'Allow') continue;
      const writes = asArray<string>(s.Action).filter((a) => S3_WRITE.test(a));
      if (writes.length === 0) continue;
      if (s.NotResource) out.push(`${roleId}: ${writes.join(',')} with NotResource`);
      for (const res of asArray(s.Resource)) {
        const text = render(res);
        const ok = WRITE_PREFIXES.some((p) => text.endsWith(`/${p}*`));
        if (!ok) out.push(`${roleId}: ${writes.join(',')} on ${text}`);
      }
    }
  }
  return out;
};

interface IngressRule {
  where: string;
  group: string;
  rule: any;
}

/** Every ingress rule in the template, inline or as its own resource, with the group it opens. */
export function ingressRules(t: CfnTemplate): IngressRule[] {
  const rules: IngressRule[] = [];
  for (const [id, r] of ofType(t, 'AWS::EC2::SecurityGroup')) {
    for (const rule of asArray(r.Properties?.SecurityGroupIngress)) rules.push({ where: `${id} (inline)`, group: `\${${id}.GroupId}`, rule });
  }
  for (const [id, r] of ofType(t, 'AWS::EC2::SecurityGroupIngress')) rules.push({ where: id, group: render(r.Properties?.GroupId), rule: r.Properties });
  return rules;
}

/** The only ingress allowed anywhere: TCP 443 from a security group (the endpoints, from the tasks; R3.5). */
export const securityGroupIngress: Guard = (t) =>
  ingressRules(t)
    .filter(({ rule }) => !(rule.IpProtocol === 'tcp' && rule.FromPort === 443 && rule.ToPort === 443 && rule.SourceSecurityGroupId && !rule.CidrIp && !rule.CidrIpv6 && !rule.SourcePrefixListId))
    .map(({ where, rule }) => `${where}: ingress ${rule.IpProtocol} ${rule.FromPort}-${rule.ToPort} from ${rule.CidrIp ?? rule.CidrIpv6 ?? rule.SourcePrefixListId ?? render(rule.SourceSecurityGroupId)}`);

/** The task security group (by logical id) allows no ingress at all (R3.4). */
export function ingressIntoGroup(t: CfnTemplate, groupLogicalId: string): string[] {
  return ingressRules(t)
    .filter(({ group }) => group === `\${${groupLogicalId}.GroupId}`)
    .map(({ where }) => `${where}: ingress into ${groupLogicalId}`);
}

/**
 * A security group with no inline egress keeps AWS's default allow-all egress, and separate
 * AWS::EC2::SecurityGroupEgress resources only add to it. So every group must list its egress inline.
 */
export const defaultEgressKept: Guard = (t) =>
  ofType(t, 'AWS::EC2::SecurityGroup')
    .filter(([, r]) => asArray(r.Properties?.SecurityGroupEgress).length === 0)
    .map(([id]) => `${id}: no inline egress, so AWS's default allow-all egress stays`);

/** No egress rule to the whole internet (R3.2, AGENTS §11 rule 3). */
export const openEgress: Guard = (t) => {
  const out: string[] = [];
  const open = (e: any) => e.CidrIp === '0.0.0.0/0' || e.CidrIpv6 === '::/0';
  for (const [id, r] of ofType(t, 'AWS::EC2::SecurityGroup')) {
    for (const e of asArray(r.Properties?.SecurityGroupEgress)) if (open(e)) out.push(`${id}: egress to ${e.CidrIp ?? e.CidrIpv6}`);
  }
  for (const [id, r] of ofType(t, 'AWS::EC2::SecurityGroupEgress')) if (open(r.Properties ?? {})) out.push(`${id}: egress to the internet`);
  return out;
};

/** No Glue crawler anywhere: crawlers rewrite hand-set schemas (FS › Decisions, Catalog; R4.3). */
export const glueCrawlers: Guard = (t) => ofType(t, 'AWS::Glue::Crawler').map(([id]) => `${id}: Glue crawler`);

export const GUARDS: Readonly<Record<string, Guard>> = {
  natGateways,
  internetGateways,
  publicSubnets,
  defaultRoutes,
  publicBuckets,
  nonTlsBuckets,
  taskRoleWritesOutsidePrefixes,
  securityGroupIngress,
  defaultEgressKept,
  openEgress,
  glueCrawlers,
};

/** Every guard over one template; the violations, each labelled with its guard. */
export function checkTemplate(t: CfnTemplate): string[] {
  return Object.entries(GUARDS).flatMap(([name, guard]) => guard(t).map((v) => `${name}: ${v}`));
}
