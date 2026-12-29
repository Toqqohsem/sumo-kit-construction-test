/** The Docker build platform that matches a task's CPU architecture (R5.8, design §13 "exec format error"). */
import * as fs from 'node:fs';
import * as path from 'node:path';
import { Platform } from 'aws-cdk-lib/aws-ecr-assets';
import { Architecture, ConfigError } from '../config';

export function assetPlatform(architecture: Architecture): Platform {
  return architecture === 'ARM64' ? Platform.LINUX_ARM64 : Platform.LINUX_AMD64;
}

/**
 * Refuses, at synthesis, a `tasks.architecture` that differs from the platform pinned on the last `FROM` of the
 * simulation image's Dockerfile (ticket #40; the reason's words, the folder case and this comment: ticket #73).
 *
 * A `--platform=` on a Dockerfile's last `FROM` decides the image's platform whatever the build asks for, so a
 * pin that differs from `tasks.architecture` gives an image the tasks cannot start ("exec format error").
 * That is ticket #40's premise, and it was not measured. M1's docs/60 holds two builds of a pin against the
 * build's platform, both by the agent host's legacy builder: on `FROM scratch` the image took the build's
 * platform and not the pin, and the other build settles nothing.
 *
 * How the file is read: lines are split on LF or CRLF, comment and blank lines are dropped, a line that ends in a
 * backslash, with or without spaces or tabs after it, is joined with the next kept line, and `FROM` is taken in
 * any letter case. That Docker reads a file so is shown for one case only: a `FROM` continued across a blank
 * after the backslash, a comment line and an empty line (M1's docs/60, "Extra: how Docker reads a continued
 * `FROM`").
 * No `FROM`, or no `--platform=` on the last one, is accepted: nothing to compare. A value that starts with `$`
 * (written as a build variable, such as `$BUILDPLATFORM`) is accepted: nothing to compare. Such a value can itself
 * be the mismatch, when it stands for another platform than the tasks need (not measured).
 * A literal value is compared as written, by its first two parts (`linux/arm64/v8` is `linux/arm64`).
 * A guard only: it reads no `# escape=` directive, no heredoc and no line that ends in two or more backslashes
 * (it takes such a line as continued), and it follows no `FROM <earlier stage>`.
 * A `Dockerfile` that is a folder is an error that names its path: Node's own error for it names none.
 */
export function checkImagePlatform(stage: string, architecture: Architecture, imageDirectory: string): void {
  const dockerfile = path.join(imageDirectory, 'Dockerfile');
  if (fs.statSync(dockerfile).isDirectory()) {
    throw new Error(`${dockerfile} is a folder, not a file: the simulation image's Dockerfile cannot be read`);
  }
  const instructions: string[] = [];
  let continued = false;
  for (const line of fs.readFileSync(dockerfile, 'utf8').split(/\r?\n/)) {
    if (/^\s*(?:#|$)/.test(line)) continue;
    const text = line.replace(/\\[ \t]*$/, '');
    if (continued) instructions[instructions.length - 1] += text;
    else instructions.push(text);
    continued = text !== line;
  }
  const lastFrom = instructions.filter((instruction) => /^\s*FROM(?:\s|$)/i.test(instruction)).pop();
  // `lastFrom` starts with `FROM`, after any white space, so `--platform=` never stands at its start.
  const pinned = lastFrom?.match(/\s--platform=(\S*)/)?.[1];
  if (pinned === undefined || pinned.startsWith('$')) return;
  const wanted = assetPlatform(architecture).platform;
  if (pinned.split('/').slice(0, 2).join('/') === wanted) return;
  // The reason says what the guard compared, and what follows by M1 design §13 if the image is built for another
  // CPU architecture. It does not say what Docker builds from the value: that is not known for every refused value.
  throw new ConfigError([
    `config/${stage}.json: tasks.architecture: is ${architecture} (${wanted}) but ${dockerfile} pins --platform=${pinned} ` +
      `on its last FROM: compared as written, the first two parts of that value are not ${wanted}; ` +
      `if the image is then built for another CPU architecture than ${architecture}, its tasks stop at start ("exec format error")`,
  ]);
}
