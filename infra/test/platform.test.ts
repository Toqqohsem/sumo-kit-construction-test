/**
 * The simulation image's platform against `tasks.architecture` (ticket #40; more of its stated rules: ticket #73).
 *
 * A `--platform=` on a Dockerfile's last `FROM` decides the image's platform whatever the build asks for, so the
 * app refuses a pin that differs from the task architecture. That is ticket #40's premise, and it was not measured:
 * of the two builds that M1's docs/60 holds of a pin against the build's platform, the one on `FROM scratch` gave
 * the build's platform and not the pin, and the other settles nothing. Every test reaches that check through the
 * compute stack or through `buildApp`, as a synthesis does. No Dockerfile here is ever built: the tests show what
 * the guard does with a file, and nothing of what Docker does with it.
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

  describe('ticket #73: the first two parts of the value, and the last FROM', () => {
    // T1. Fails when only the architecture part of the value is compared.
    test('a first part that differs is refused though the architecture matches: windows/amd64 with X86_64, windows/arm64 with ARM64', () => {
      expectRefused('X86_64', folderWith('FROM --platform=windows/amd64 debian\nRUN true\n'), 'windows/amd64');
      expectRefused('ARM64', folderWith('FROM --platform=windows/arm64 debian\nRUN true\n'), 'windows/arm64');
    });

    // T2. Fails with X86_64 when the last FROM that carries a --platform= is taken instead of the last FROM.
    test('a first stage on linux/arm64 and a last FROM with no flag, on another image, is accepted with either architecture', () => {
      const dir = folderWith(['FROM --platform=linux/arm64 alpine AS tools', 'RUN true', 'FROM debian', 'RUN true', ''].join('\n'));
      expectAccepted('X86_64', dir);
      expectAccepted('ARM64', dir);
    });

    // T11. Fails when the value only has to start with the wanted platform.
    test('a second part that only starts with the wanted architecture is refused: linux/amd64x with X86_64, linux/arm64x with ARM64', () => {
      expectRefused('X86_64', folderWith('FROM --platform=linux/amd64x debian\nRUN true\n'), 'linux/amd64x');
      expectRefused('ARM64', folderWith('FROM --platform=linux/arm64x debian\nRUN true\n'), 'linux/arm64x');
    });
  });

  describe('ticket #73: how the lines are read', () => {
    // T3. Fails when white space before FROM is no longer allowed.
    test('blanks or a tab before FROM: the FROM is read, and linux/arm64 with X86_64 is refused', () => {
      for (const indent of ['  ', '\t']) {
        const dir = folderWith(`${indent}FROM --platform=linux/arm64 debian\nRUN true\n`);
        expectRefused('X86_64', dir, 'linux/arm64');
      }
    });

    // T10. Fails when FROM is taken in upper case and in lower case only.
    test('a mixed-case From is read too: linux/arm64 with X86_64 is refused', () => {
      const dir = folderWith('From --platform=linux/arm64 debian\nRun true\n');
      expectRefused('X86_64', dir, 'linux/arm64');
    });

    // T12. Fails when only a space, and no tab, may stand after the word FROM, before --platform= or after the value.
    test('tabs between the words of a FROM: linux/arm64 is read, accepted with ARM64 and refused with X86_64', () => {
      const dir = folderWith('FROM\t--platform=linux/arm64\tdebian\nRUN true\n');
      expectAccepted('ARM64', dir);
      expectRefused('X86_64', dir, 'linux/arm64');
    });

    // T13. Fails when a line counts as a FROM because it starts with the letters FROM.
    test('a line whose first word only starts with FROM is not a FROM: accepted with X86_64, refused with ARM64 naming linux/amd64', () => {
      const dir = folderWith(['FROM --platform=linux/amd64 debian', 'FROMX --platform=linux/arm64 debian', ''].join('\n'));
      expectAccepted('X86_64', dir);
      expectRefused('ARM64', dir, 'linux/amd64');
    });

    // T4. The indented comment line (a blank and a tab before #) fails it when white space before # is no longer
    // allowed, or when only spaces are. The line of blanks only fails it when white space on an otherwise empty line
    // is no longer allowed.
    test('an indented comment line and a line of blanks only do not end a continued FROM: refused with X86_64', () => {
      const dir = folderWith(['FROM \\', ' \t# the base image', ' \t ', '  --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
      expect(backslashes(dir)).toBe(1);
      const lines = fs.readFileSync(path.join(dir, 'Dockerfile'), 'utf8').split('\n');
      expect(lines[1]).toBe(' \t# the base image');
      expect(lines[2]).toBe(' \t ');
      expectRefused('X86_64', dir, 'linux/arm64');
    });

    // T5. Fails when only spaces may follow the backslash, when at most one space or tab may, and when spaces and
    // tabs may not be mixed.
    test('a tab, or spaces and tabs mixed, after the backslash continue the FROM: refused with X86_64', () => {
      for (const after of ['\t', ' \t \t']) {
        const dir = folderWith([`FROM \\${after}`, '  --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
        expect(backslashes(dir)).toBe(1);
        expect(fs.readFileSync(path.join(dir, 'Dockerfile'), 'utf8').split('\n')[0]).toBe(after === '\t' ? 'FROM \\\t' : 'FROM \\ \t \t');
        expectRefused('X86_64', dir, 'linux/arm64');
      }
    });

    // T6. Fails when comment lines are kept: the comment's backslash then joins the FROM to the comment. The second
    // comment line is indented (a blank and a tab before #): it fails the test when such a line is dropped only
    // inside a continued instruction.
    test('a comment line that ends in a backslash, before the FROM, does not swallow the FROM: refused with X86_64', () => {
      for (const comment of ['# the base image, pinned below \\', ' \t# the base image, pinned below \\']) {
        const dir = folderWith([comment, 'FROM --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
        expect(backslashes(dir)).toBe(1);
        expectRefused('X86_64', dir, 'linux/arm64');
      }
    });

    // T8. M1's report states the rule on line 349 of docs/50-implementations/m1-infra-baseline.md, under "How the
    // Dockerfile is read": "a line that ends in a backslash, with or without spaces or tabs after it, is joined with
    // the next kept line". A form feed is neither a space nor a tab, so the guard does not join this line with the
    // next one. It keeps the FROM without a platform, which it accepts with either architecture. Fails with X86_64
    // when any white space may follow the backslash.
    test('a form feed (U+000C) after the backslash does not continue the FROM: no platform is read, accepted with either architecture', () => {
      const dir = folderWith(['FROM \\\f', '  --platform=linux/arm64 debian', 'RUN true', ''].join('\n'));
      expect(backslashes(dir)).toBe(1);
      expect(fs.readFileSync(path.join(dir, 'Dockerfile'), 'utf8').split('\n')[0]).toBe('FROM \\\f');
      expectAccepted('X86_64', dir);
      expectAccepted('ARM64', dir);
    });
  });

  describe('ticket #73: the refusal’s line', () => {
    // T7, and the test of the reason's words. The stage is the fixture config's, `test`. The values are ones the rule
    // settles: the other platform as written, in both directions, and two values that are neither platform, one of
    // them with the wanted architecture as its second part.
    test('the line starts with config/test.json: tasks.architecture: and ends with the reason, for the other platform and for values that are neither', () => {
      const cases: [Architecture, string][] = [
        ['X86_64', 'linux/arm64'],
        ['X86_64', 'linux/arm/v7'],
        ['X86_64', 'windows/amd64'],
        ['ARM64', 'linux/amd64'],
      ];
      for (const [architecture, pinned] of cases) {
        const dir = folderWith(`FROM --platform=${pinned} debian\nRUN true\n`);
        const error = thrownBy(() => synth(architecture, dir));
        expectRefusal(error, architecture, dir, pinned);
        expect((error as ConfigError).problems).toEqual([
          `config/test.json: tasks.architecture: is ${architecture} (${WANTED[architecture]}) but ${path.join(dir, 'Dockerfile')} ` +
            `pins --platform=${pinned} on its last FROM: compared as written, the first two parts of that value are not ` +
            `${WANTED[architecture]}; if the image is then built for another CPU architecture than ${architecture}, ` +
            'its tasks stop at start ("exec format error")',
        ]);
      }
    });
  });

  describe('ticket #73: a Dockerfile that is a folder', () => {
    // T9. Node's own error for a folder (EISDIR) names no path.
    test('a Dockerfile that is a folder ends synthesis with an error that names its path, and that is no ConfigError', () => {
      const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sumo-sim-platform-'));
      temporaryFolders.push(dir);
      fs.mkdirSync(path.join(dir, 'Dockerfile'));
      const error = thrownBy(() => synth('X86_64', dir));
      expect((error as Error).message).toContain(path.join(dir, 'Dockerfile'));
      expect(error).not.toBeInstanceOf(ConfigError);
    });
  });
});
