/** Jest runs every CDK assertion test in-process. No test calls AWS (R9.3). */
module.exports = {
  testEnvironment: 'node',
  roots: ['<rootDir>/test'],
  testMatch: ['**/*.test.ts'],
  transform: {
    '^.+\.tsx?$': ['ts-jest', { tsconfig: 'tsconfig.json' }],
  },
  // Synthesizing a full app takes a few seconds per test file.
  testTimeout: 60000,
  // List every test by name, also when Jest detects an AI agent (its agent reporter prints only failures).
  // The evidence file must show which tests ran (AGENTS §6.4).
  verbose: true,
  reporters: ['default'],
};
