/** The Docker build platform that matches a task's CPU architecture (R5.8, design §13 "exec format error"). */
import * as fs from 'node:fs';
import * as path from 'node:path';
import { Platform } from 'aws-cdk-lib/aws-ecr-assets';
import { Architecture, ConfigError } from '../config';

export function assetPlatform(architecture: Architecture): Platform {
  return architecture === 'ARM64' ? Platform.LINUX_ARM64 : Platform.LINUX_AMD64;
}

/**
 * Refuses, at synthesis, a task architecture the image is not built for (ticket #40).
 *
 * A `--platform=` on a Dockerfile's last `FROM` decides the image's platform whatever the build asks for, so a
 * pin that differs from `tasks.architecture` gives an image the tasks cannot start ("exec format error").
 * Read as Docker reads it: comment and blank lines dropped, backslash continuations joined, `FROM` in any
 * letter case. No `FROM`, no pin, or a build variable (`$BUILDPLATFORM`) is accepted: nothing to compare.
 * A literal pin is compared as written, by its first two parts (`linux/arm64/v8` is `linux/arm64`).
 * A guard only: it reads no `# escape=` directive and no heredoc, and follows no `FROM <earlier stage>`.
 */
export function checkImagePlatform(stage: string, architecture: Architecture, imageDirectory: string): void {
  const dockerfile = path.join(imageDirectory, 'Dockerfile');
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
  const pinned = lastFrom?.match(/(?:^|\s)--platform=(\S*)/)?.[1];
  if (pinned === undefined || pinned.startsWith('$')) return;
  const wanted = assetPlatform(architecture).platform;
  if (pinned.split('/').slice(0, 2).join('/') === wanted) return;
  throw new ConfigError([
    `config/${stage}.json: tasks.architecture: is ${architecture} (${wanted}) but ${dockerfile} pins --platform=${pinned} ` +
      'on its last FROM: the image would be built for that platform, and the tasks would stop at start ("exec format error")',
  ]);
}
