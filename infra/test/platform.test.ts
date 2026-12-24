/**
 * The simulation image's platform against `tasks.architecture` (ticket #40).
 *
 * A `--platform=` on a Dockerfile's last `FROM` decides the image's platform whatever the build asks for, so the
 * app refuses a pin that differs from the task architecture. Every test reaches that check through the compute
 * stack or through `buildApp`, as a synthesis does. No Dockerfile here is ever built.
 */
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { App } from 'aws-cdk-lib';
import { Template } from 'aws-cdk-lib/assertions';
import { buildApp } from '../lib/app';
import { ComputeStack } from '../lib/compute-stack';
import { Architecture, ConfigError, StageConfig } from '../lib/config';
import { DataStack, REPO_ROOT } from '../lib/data-stack';
import { NetworkStack } from '../lib/network-stack';
import { projectStackProps } from '../lib/project-stack';
import { FIXTURES, fixtureConfig } from './helpers';

const REAL_SIM = path.join(REPO_ROOT, 'sim');
const FIXTURE_SIM = path.join(FIXTURES, 'sim');
const NO_SIM = path.join(FIXTURES, 'no-sim-here');
/** The Docker platform each task architecture needs, written out here so the tests do not lean on the code. */
const WANTED: Record<Architecture, string> = { X86_64: 'linux/amd64', ARM64: 'linux/arm64' };

const temporaryFolders: string[] = [];

/** Writes the text as `Dockerfile` into a fresh temporary folder and returns the folder. */
function folderWith(dockerfile: string): string {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sumo-sim-platform-'));
  temporaryFolders.push(dir);
  fs.writeFileSync(path.join(dir, 'Dockerfile'), dockerfile);
  return dir;
}

/** How many backslashes the folder's Dockerfile really holds: an escape too many or too few would change the case. */
function backslashes(dir: string): number {
  return fs.readFileSync(path.join(dir, 'Dockerfile'), 'utf8').split(String.fromCharCode(92)).length - 1;
}

function configFor(architecture: Architecture): StageConfig {
  return fixtureConfig((r) => (r.tasks.architecture = architecture));
}

function synth(architecture: Architecture, simDirectory: string): Template {
  const config = configFor(architecture);
  const app = new App();
  const network = new NetworkStack(app, 'Network', projectStackProps(config, 'network', 'network'));
  const data = new DataStack(app, 'Data', projectStackProps(config, 'data', 'data'));
  const stack = new ComputeStack(app, 'Compute', { ...projectStackProps(config, 'compute', 'compute'), network, data, simDirectory });
  return Template.fromStack(stack);
}

const sessionTaskDefinition = (t: Template) =>
  Object.values<any>(t.toJSON().Resources).find((r) => r.Type === 'AWS::ECS::TaskDefinition' && r.Properties.Family === 'sumo-sim-test-session');

/** Accepted: the session task definition is there, with the architecture asked for. */
function expectAccepted(architecture: Architecture, simDirectory: string): void {
  const session = sessionTaskDefinition(synth(architecture, simDirectory));
  expect(session).toBeDefined();
  expect(session.Properties.RuntimePlatform.CpuArchitecture).toBe(architecture);
}

/** Runs the build and returns what it throws. */
function thrownBy(build: () => unknown): unknown {
  try {
    build();
  } catch (e) {
    return e;
  }
  throw new Error('nothing was thrown: the pair was accepted');
}

/** Refused: one ConfigError line naming the architecture, the Dockerfile and the platform it pins. */
function expectRefusal(error: unknown, architecture: Architecture, simDirectory: string, pinned: string): void {
  expect(error).toBeInstanceOf(ConfigError);
  const refusal = error as ConfigError;
  expect(refusal.problems).toHaveLength(1);
  expect(refusal.message).toContain(`tasks.architecture: is ${architecture} (${WANTED[architecture]})`);
  expect(refusal.message).toContain(path.join(simDirectory, 'Dockerfile'));
  expect(refusal.message).toContain(`--platform=${pinned} on its last FROM`);
}

function expectRefused(architecture: Architecture, simDirectory: string, pinned: string): void {
  expectRefusal(
    thrownBy(() => synth(architecture, simDirectory)),
    architecture,
    simDirectory,
    pinned,
  );
}

afterAll(() => {
  for (const dir of temporaryFolders) fs.rmSync(dir, { recursive: true, force: true });
});

describe('the simulation image platform and tasks.architecture (ticket #40)', () => {
  describe('the repository’s sim/Dockerfile', () => {
    test('with ARM64 it is refused: it pins --platform=linux/amd64', () => {
      expectRefused('ARM64', REAL_SIM, 'linux/amd64');
    });

    test('with X86_64 it is accepted', () => {
      expectAccepted('X86_64', REAL_SIM);
    });

    test('buildApp refuses it with ARM64, with a ConfigError that names the architecture, the file and the pin', () => {
      const error = thrownBy(() => buildApp(new App(), configFor('ARM64'), { bootstrap: false, simDirectory: REAL_SIM }));
      expectRefusal(error, 'ARM64', REAL_SIM, 'linux/amd64');
    });
  });

  describe('a platform pinned on the only FROM', () => {
    test('linux/arm64 with X86_64 is refused', () => {
      const dir = folderWith('FROM --platform=linux/arm64 debian\nRUN true\n');
      expectRefused('X86_64', dir, 'linux/arm64');
    });

    test('linux/amd64 with X86_64 is accepted', () => {
      const dir = folderWith('FROM --platform=linux/amd64 debian\nRUN true\n');
      expectAccepted('X86_64', dir);
    });

    test('linux/arm64 with ARM64 is accepted', () => {
      const dir = folderWith('FROM --platform=linux/arm64 debian\nRUN true\n');
      expectAccepted('ARM64', dir);
    });

    test('a lower-case from is read too: linux/arm64 with X86_64 is refused', () => {
      const dir = folderWith('from --platform=linux/arm64 debian\nrun true\n');
      expectRefused('X86_64', dir, 'linux/arm64');
    });
  });

  describe('nothing to compare', () => {
    test('a Dockerfile with no platform is accepted with either architecture', () => {
      // infra/test/fixtures/sim/Dockerfile: a comment line, then `FROM scratch`.
      expectAccepted('X86_64', FIXTURE_SIM);
      expectAccepted('ARM64', FIXTURE_SIM);
    });

    test('a build variable as the platform is accepted with either architecture', () => {
      for (const dockerfile of ['FROM --platform=$BUILDPLATFORM debian\nRUN true\n', 'FROM --platform=${TARGETPLATFORM} debian\nRUN true\n']) {
        const dir = folderWith(dockerfile);
        expectAccepted('X86_64', dir);
        expectAccepted('ARM64', dir);
      }
    });

    test('a folder with no Dockerfile gives no error and no session task definition, as before', () => {
      expect(fs.existsSync(NO_SIM)).toBe(false);
      const t = synth('ARM64', NO_SIM);
      expect(sessionTaskDefinition(t)).toBeUndefined();
      // The smoke task definition is still there, so the stack really was built.
      const others = Object.values<any>(t.findResources('AWS::ECS::TaskDefinition'));
      expect(others.map((td) => td.Properties.Family)).toEqual(['sumo-sim-test-smoke']);
      expect(others[0].Properties.RuntimePlatform.CpuArchitecture).toBe('ARM64');
    });
  });

  describe('only the last FROM counts', () => {
    test('a first stage on linux/arm64 and a last stage on linux/amd64 is accepted with X86_64', () => {
      const dir = folderWith(
        ['FROM --platform=linux/arm64 alpine AS tools', 'RUN true', 'FROM --platform=linux/amd64 debian', 'RUN true', ''].join('\n'),
      );
      expectAccepted('X86_64', dir);
    });

    test('a first stage on linux/arm64 and a last stage on linux/amd64 is refused with ARM64, naming linux/amd64', () => {
      const dir = folderWith(
        ['FROM --platform=linux/arm64 alpine AS tools', 'RUN true', 'FROM --platform=linux/amd64 debian', 'RUN true', ''].join('\n'),
      );
      expectRefused('ARM64', dir, 'linux/amd64');
    });

    test('a commented-out FROM after the real one is ignored: accepted with X86_64', () => {
      const dir = folderWith(['FROM --platform=linux/amd64 debian', '# FROM --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
      expectAccepted('X86_64', dir);
    });

    test('a commented-out FROM after the real one is ignored: refused with ARM64, naming linux/amd64', () => {
      const dir = folderWith(['FROM --platform=linux/amd64 debian', '# FROM --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
      expectRefused('ARM64', dir, 'linux/amd64');
    });
  });

  describe('the platform is compared as written, by its first two parts', () => {
    test('linux/arm64/v8 with ARM64 is accepted', () => {
      const dir = folderWith('FROM --platform=linux/arm64/v8 debian\nRUN true\n');
      expectAccepted('ARM64', dir);
    });

    test('linux/arm64/v8 with X86_64 is refused, naming linux/arm64/v8 in full', () => {
      const dir = folderWith('FROM --platform=linux/arm64/v8 debian\nRUN true\n');
      expectRefused('X86_64', dir, 'linux/arm64/v8');
    });

    test('linux/arm/v7 is refused with X86_64', () => {
      const dir = folderWith('FROM --platform=linux/arm/v7 debian\nRUN true\n');
      expectRefused('X86_64', dir, 'linux/arm/v7');
    });

    test('linux/arm/v7 is refused with ARM64', () => {
      const dir = folderWith('FROM --platform=linux/arm/v7 debian\nRUN true\n');
      expectRefused('ARM64', dir, 'linux/arm/v7');
    });
  });

  describe('continued lines', () => {
    test('a continued RUN whose next line starts with "from" is not a FROM: accepted with X86_64', () => {
      const dir = folderWith(['FROM --platform=linux/amd64 debian', 'RUN echo copied \\', 'from --platform=linux/arm64 somewhere', ''].join('\n'));
      expect(backslashes(dir)).toBe(1);
      expectAccepted('X86_64', dir);
    });

    test('a continued RUN whose next line starts with "from" is not a FROM: refused with ARM64, naming linux/amd64', () => {
      const dir = folderWith(['FROM --platform=linux/amd64 debian', 'RUN echo copied \\', 'from --platform=linux/arm64 somewhere', ''].join('\n'));
      expect(backslashes(dir)).toBe(1);
      expectRefused('ARM64', dir, 'linux/amd64');
    });

    test('a platform on the continuation line of a FROM is read: refused with X86_64', () => {
      const dir = folderWith(['FROM \\', '  --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
      expect(backslashes(dir)).toBe(1);
      expectRefused('X86_64', dir, 'linux/arm64');
    });

    test('a platform on the continuation line of a FROM is read: accepted with ARM64', () => {
      const dir = folderWith(['FROM \\', '  --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
      expect(backslashes(dir)).toBe(1);
      expectAccepted('ARM64', dir);
    });

    test('a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64', () => {
      const dir = folderWith(['FROM \\ ', '# the base image', '', '  --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
      expect(backslashes(dir)).toBe(1);
      expect(fs.readFileSync(path.join(dir, 'Dockerfile'), 'utf8').split('\n')[0].endsWith(' ')).toBe(true);
      expectRefused('X86_64', dir, 'linux/arm64');
    });
  });

  describe('CRLF line endings', () => {
    test('a pinned FROM is refused with X86_64, and the named platform holds no carriage return', () => {
      const dir = folderWith('FROM --platform=linux/arm64 debian\r\nRUN true\r\n');
      const error = thrownBy(() => synth('X86_64', dir));
      expectRefusal(error, 'X86_64', dir, 'linux/arm64');
      expect((error as ConfigError).message).not.toContain('\r');
    });

    test('a pinned FROM is accepted with ARM64', () => {
      const dir = folderWith('FROM --platform=linux/arm64 debian\r\nRUN true\r\n');
      expectAccepted('ARM64', dir);
    });

    test('a platform on the continuation line of a FROM is still read: refused with X86_64', () => {
      const dir = folderWith('FROM \\\r\n  --platform=linux/arm64 debian\r\nRUN true\r\n');
      expect(backslashes(dir)).toBe(1);
      const error = thrownBy(() => synth('X86_64', dir));
      expectRefusal(error, 'X86_64', dir, 'linux/arm64');
      expect((error as ConfigError).message).not.toContain('\r');
    });
  });
});
