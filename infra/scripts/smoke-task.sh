#!/usr/bin/env bash
# M1 smoke test: run one smoke task and report whether it wrote to S3 with no internet route
# (design §11 and §12, R8.3). This is the second half of M1's done-when.
#
#   AGENTS NEVER RUN THIS SCRIPT. It calls AWS (CloudFormation, ECS, S3). Ahmad runs it from his
#   machine after deploy-dev has deployed the stacks (README §5).
#
# Usage:   AWS_REGION=ap-southeast-5 infra/scripts/smoke-task.sh <stage> <FARGATE|FARGATE_SPOT>
# Example: AWS_REGION=ap-southeast-5 infra/scripts/smoke-task.sh dev FARGATE
#
# Exit code: the smoke container's own (0 = egress blocked and the S3 write worked; 1 = egress open;
# 2 = the write failed), or 3 when the task never ran its container (for example no Spot capacity).
set -euo pipefail

usage() { echo "usage: AWS_REGION=<region> $0 <stage> <FARGATE|FARGATE_SPOT>" >&2; exit 64; }
[[ $# -eq 2 ]] || usage
stage="$1"
capacity="$2"
[[ "$capacity" == "FARGATE" || "$capacity" == "FARGATE_SPOT" ]] || usage
: "${AWS_REGION:?set AWS_REGION to the stage Region, for example the value in infra/config/${stage}.json}"
export AWS_REGION

output() { # <stack> <output key>
  aws cloudformation describe-stacks --stack-name "sumo-sim-${stage}-$1" \
    --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue" --output text
}

cluster="$(output compute ClusterName)"
task_definition="$(output compute SmokeTaskDefinitionArn)"
subnets="$(output network TaskSubnetIds)"
security_group="$(output network TaskSecurityGroupId)"
bucket="$(output data BucketName)"
echo "cluster=${cluster} capacity=${capacity} region=${AWS_REGION}"

task_arn="$(aws ecs run-task \
  --cluster "$cluster" \
  --task-definition "$task_definition" \
  --capacity-provider-strategy "capacityProvider=${capacity},weight=1" \
  --network-configuration "awsvpcConfiguration={subnets=[${subnets}],securityGroups=[${security_group}],assignPublicIp=DISABLED}" \
  --propagate-tags TASK_DEFINITION \
  --count 1 \
  --query 'tasks[0].taskArn' --output text)"
if [[ -z "$task_arn" || "$task_arn" == "None" ]]; then
  echo "run-task started no task (see the failures above, for example no ${capacity} capacity)" >&2
  exit 3
fi
echo "task=${task_arn}"

aws ecs wait tasks-stopped --cluster "$cluster" --tasks "$task_arn"

aws ecs describe-tasks --cluster "$cluster" --tasks "$task_arn" \
  --query 'tasks[0].{lastStatus:lastStatus,stopCode:stopCode,stoppedReason:stoppedReason,capacityProvider:capacityProviderName,exitCode:containers[0].exitCode,containerReason:containers[0].reason}' \
  --output table
exit_code="$(aws ecs describe-tasks --cluster "$cluster" --tasks "$task_arn" --query 'tasks[0].containers[0].exitCode' --output text)"

echo "objects under s3://${bucket}/runs/study_id=smoke-m1/:"
aws s3 ls "s3://${bucket}/runs/study_id=smoke-m1/" || true

if [[ "$exit_code" =~ ^[0-9]+$ ]]; then
  echo "smoke container exit code: ${exit_code}"
  exit "$exit_code"
fi
echo "the smoke container never ran (exit code: ${exit_code})" >&2
exit 3
