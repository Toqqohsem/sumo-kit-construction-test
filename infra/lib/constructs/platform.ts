/** The Docker build platform that matches a task's CPU architecture (R5.8, design §13 "exec format error"). */
import { Platform } from 'aws-cdk-lib/aws-ecr-assets';
import { Architecture } from '../config';

export function assetPlatform(architecture: Architecture): Platform {
  return architecture === 'ARM64' ? Platform.LINUX_ARM64 : Platform.LINUX_AMD64;
}
