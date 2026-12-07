/** The study-runner template with typed test values for every placeholder (M4 design §6, §12). No AWS. */
import { readTemplate, substitute } from '../lib/workflow-template';

export const TEST_VALUES: Record<string, string> = {
  Bucket: 'test-bucket',
  Cluster: 'test-cluster',
  SessionTaskDefinition: 'test-session',
  Subnets: '["subnet-a","subnet-b"]',
  SecurityGroup: 'sg-test',
  SpotEnabled: 'true',
  MaxConcurrency: '10',
  ToleratedFailurePercentage: '5',
  ChildTimeoutSeconds: '7200',
  SpotRetries: '2',
  ExpandFunction: 'test-expand',
  SummaryFunction: 'test-summary',
  WorkGroup: 'test-workgroup',
  GlueDatabase: 'sumo_sim',
  Tables: '["tripinfo","edgedata","gate_queue","stats","conflicts","runs"]',
  KpiQuery: JSON.stringify('SELECT 1 FROM runs WHERE study_id = ?'),
  KpiParameterCount: '6',
  EventSource: 'sumo-sim.test',
};

const raw = readTemplate();
export const asl = JSON.parse(substitute(raw, TEST_VALUES));
export { raw };
