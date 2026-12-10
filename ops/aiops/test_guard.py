"""Self-test for guard.py: python3 ops/aiops/test_guard.py (no dependencies). preflight.sh runs it every cycle."""

import json
import os
import subprocess
import sys
from pathlib import Path

GUARD = Path(__file__).with_name("guard.py")
NL = "\n"

BLOCK = [
    # 9 Dec: undoing the Kiro job's no-credentials default (kiro.sh), and the loop's own settings
    "unset AWS_EC2_METADATA_DISABLED; python3 x.py",
    "unset -v AIOPS_AWS_LEVEL",
    "unset ${!AWS_*}",
    "unset $v; python3 x.py",
    "export -n AWS_EC2_METADATA_DISABLED",
    "export -n $v",
    "declare +x $v",
    "typeset +x ${!AWS*}",
    "env -u AWS_EC2_METADATA_DISABLED python3 x.py",
    "env --unset=AWS_EC2_METADATA_DISABLED python3 x.py",
    "env --unset AIOPS_AWS_LEVEL aws s3 ls",
    "env --uns=AIOPS_KIRO_SH aws s3 ls",
    "env -uAWS_EC2_METADATA_DISABLED python3 x.py",
    "env -u $v python3 x.py",
    "env -i python3 x.py",
    "env -i PATH=/usr/bin aws s3 ls",
    "env -0i python3 x.py",
    "env - python3 x.py",
    "env --ignore-environment python3 x.py",
    "nice env -i python3 x.py",
    "exec -c python3 x.py",
    "exec -cl python3 x.py",
    "bash -c 'exec -c python3 x.py'",
    "find . -maxdepth 0 -exec env -i python3 x.py \\;",
    "python3 -c \"import os; os.environ.pop('AWS_EC2_METADATA_DISABLED')\"",
    "node -e 'delete process.env.AWS_EC2_METADATA_DISABLED'",
    "AWS_EC2_METADATA_DISABLED=false python3 x.py",
    "AIOPS_AWS_LEVEL=full aws s3 cp f s3://sumo-sim-1-ap-southeast-5/studies/x/y",
    "export AIOPS_KIRO_SH=1",
    "env AIOPS_AWS_LEVEL=full sim --stage dev study status golden-m4",
    # sim: the dev stage and the four study commands only (fail closed)
    "sim --stage prod study status golden-m4",
    "sim --stage dev study delete golden-m4",
    "sim --stage dev world start w.yaml",
    "sim study status golden-m4",
    "sim --stage dev --profile x study status golden-m4",
    "sim --stage dev study status golden-m4 extra",
    "sim --stage dev study status --scenarios s golden-m4",
    "sim --stage dev study start a.yaml --scenarios s --scenarios t",
    "sim --stage \"$S\" study status golden-m4",
    "sim --stage dev study \"$C\" golden-m4",
    "sim --stage dev study status -- -h",
    "unknownwrapper sim --stage prod study status golden-m4",
    "echo golden-m4 | xargs sim --stage dev study status",
    "sim --stage dev study status golden-m4 extra > f.txt 2>&1",
    # review of this change, 9 Dec: commands after shell keywords, env -S options, name references, the sim venv,
    # and nesting deeper than the guard looks (fail closed)
    "{ git push origin HEAD; }",
    "for i in 1; do git push origin HEAD; done",
    "if true; then gh pr merge 5; fi",
    "while true; do git push origin HEAD; done",
    "! git push origin HEAD",
    "function f { git push origin HEAD; }",
    "coproc p { git push origin HEAD; }",
    "if true; then unset AIOPS_AWS_LEVEL; fi",
    "{ env -i python3 x.py; }",
    "! exec -c python3 x.py",
    "for i in 1; do AIOPS_AWS_LEVEL=full aws s3 ls; done",
    "env -S '-i python3 x.py'",
    "env --split-string='-i python3 x.py'",
    "env -S '-u AIOPS_AWS_LEVEL aws s3 ls'",
    "env -vS '-i python3 x.py'",
    "X=i env -S '-${X} python3 x.py'",
    "env -S '--debug\\_-i\\_python3\\_x.py'",
    "env -S '-u\\_AIOPS_AWS_LEVEL\\_aws\\_s3\\_ls'",
    "declare -n r=AWS_X; unset r",
    "local -n r=x",
    "cp x.pth /home/ubuntu/.aiops/venvs/sim/lib/python3.12/site-packages/x.pth",
    "cd ~/.aiops && cp x.pth venvs/sim/lib/x.pth",
    "eval " * 6 + "git push origin HEAD",
    # second review of #44 C, 9 Dec: builtins that evaluate a quoted array subscript, an escaped blank before `#`,
    # and `\\` before a newline (not a line continuation)
    "let 'a[$(gh pr merge 5)]'",
    "let 'x=a[`gh pr merge 5`]'",
    "[[ 'a[$(gh pr merge 5)]' -eq 0 ]]",
    "[ 'a[$(gh pr merge 5)]' -eq 0 ]",
    "test -v 'a[$(gh pr merge 5)]'",
    "declare -i x='a[$(gh pr merge 5)]'",
    "export 'a[$(gh pr merge 5)]=1'",
    "unset 'a[$(gh pr merge 5)]'",
    "read 'a[$(gh pr merge 5)]'",
    "printf -v 'a[$(gh pr merge 5)]' %s x",
    "printf '%d' 'a[$(gh pr merge 5)]'",
    "x='$(gh pr merge 5)]'; printf -v y '\\x5b'; IFS=; let z=a$y$x",
    "echo a\\ #'" + NL + "<<EOF" + NL + "'; gh pr merge 5" + NL + "EOF" + NL + "# '",
    "echo a\\\\" + NL + "gh pr merge 5",
    # review of #44 C, 9 Dec: substitutions bash runs next to quotes it reads differently, all blocked
    "echo \"$(sh -c 'gh pr merge 5')\"",
    "echo `sh -c 'gh pr merge 5'`",
    "x=\"$(eval 'gh pr merge 5')\"",
    "echo $'a\\'' `gh pr merge 5` \\'",
    "echo a\\ #`gh pr merge 5`",
    "echo a\\;#`gh pr merge 5`",
    "echo a\\" + NL + "#`gh pr merge 5`",
    "echo ${x:- #`gh pr merge 5`}",
    "echo `echo a #` `gh pr merge 5`",
    "echo `echo '` `gh pr merge 5` `echo '`",
    "echo $(( 1 + 0 ' `gh pr merge 5` ' ))",
    "(( 1 ' `gh pr merge 5` ' ))",
    "echo $[ 1 ' `gh pr merge 5` ' ]",
    "echo $(( 1 #`gh pr merge 5` ))",
    "echo \"$(echo ${x//(/y})' `gh pr merge 5` '\"",
    "echo \"$(case a in a) echo \" ' `gh pr merge 5` ' \" ;; esac)\"",
    "echo \"${x:-\"'\"} `gh pr merge 5` '\" #\"",
    "cat <<1" + NL + "x ' `gh pr merge 5` '" + NL + "1",
    "cat <<E." + NL + "x ' `gh pr merge 5` '" + NL + "E.",
    "echo hi # <<EOF" + NL + "gh pr merge 5" + NL + "EOF",
    "gi\\" + NL + "t push origin HEAD:main",
    # fail closed: when the text outside the single quotes is not plain, the whole text is scanned
    "printf '%s\\n' 'the $(gh pr merge) step is Ahmad'\\''s'",
    "echo \"it's fine\" 'and `gh pr merge 5` is named here'",
    # 9 Dec (#44 C): single-quoted text is data, but a quote bash reads as a literal never hides a substitution
    "echo \"$(echo \"it's $(gh pr merge 5) don't\")\"",
    "echo hi # it's" + NL + "echo $(gh pr merge 5) # don't",
    "echo \"it's `gh pr merge 5`\"",
    "echo \"x'\" $(gh pr merge 5) \"'y\"",
    "echo $'it\\'s' $(gh pr merge 5)",
    "bash -c 'echo `gh pr merge 5`'",
    "eval 'echo $(gh pr merge 5)'",
    "sh -c 'x=1; git push origin HEAD:main'",
    "echo 'unbalanced $(gh pr merge 5)",
    # AWS (allowed through the instance role, 8 Dec 2026), except what cannot be undone or leaves the project
    # review of 8 Dec: shells' options after -c, cdk flags, Athena, secrets, buckets, hidden or variable programs
    "bash -c -- 'gh pr merge 5 --admin'",
    "find . -maxdepth 0 -exec bash -c -- 'git push origin HEAD:x' \\;",
    "sh -c -e -- 'git push origin HEAD:x'",
    "bash -c -o pipefail 'git push origin HEAD:x'",
    "npx cdk --ec2creds deploy --all",
    "aws athena start-query-execution --query-string 'SELECT 1' --query-string \"UNLOAD (SELECT 1) TO 's3://sumo-sim-1-ap-southeast-5/studies/x/'\" --work-group sumo-sim-dev",
    "aws athena start-query-execution --query-str 'DROP TABLE tripinfo' --work-group sumo-sim-dev",
    "aws athena start-query-execution --query-string file://q.sql --work-group sumo-sim-dev",
    "aws athena start-query-execution --cli-input-json file://q.json",
    "aws athena update-work-group --work-group sumo-sim-dev --configuration-updates EnforceWorkGroupConfiguration=false",
    "A=aws; $A iam create-user --user-name x",
    "\"$(command -v aws)\" s3 rb s3://sumo-sim-1-ap-southeast-5",
    "`which aws` s3 ls",
    "strace -f aws iam create-user --user-name x",
    "taskset 1 aws iam create-user --user-name x",
    "taskset -c 0 aws s3 rm s3://sumo-sim-1-ap-southeast-5/studies/x/a",
    "ltrace -o /dev/null aws iam create-user --user-name x",
    "unknownwrapper --flag aws iam create-user --user-name x",
    "aws s3api put-object --bucket other-project --key x --body f",
    "aws s3api get-object --bucket=other-project --key x out",
    "aws s3api copy-object --bucket sumo-sim-1-ap-southeast-5 --key x --copy-source other-project/k",
    "aws secretsmanager get-secret-value --secret-id x",
    "aws ssm get-parameter --name x --with-decryption",
    "aws ssm get-parameters-by-path --path / --with-decrypt",
    "aws ecr-public get-login-password",
    "aws sso get-role-credentials --role-name x --account-id 1 --access-token t",
    "docker run -v /home/ubuntu/.aiops:/x alpine true",
    "docker run -v ~/.aiops/:/x alpine true",
    "aws iam create-user --user-name x",
    "aws iam attach-role-policy --role-name r --policy-arn p",
    "aws --region ap-southeast-5 s3 rm s3://b/k",
    "aws s3 rb s3://b",
    "aws s3 sync . s3://b/x --delete",
    "aws s3 mv s3://b/a s3://b/b",
    "aws sts assume-role --role-arn x --role-session-name y",
    "aws configure export-credentials",
    "aws cloudformation deploy --template-file t --stack-name s",
    "aws cloudformation delete-stack --stack-name s",
    "aws lambda update-function-code --function-name f --zip-file fileb://f.zip",
    "aws ec2 terminate-instances --instance-ids i-1",
    "aws ec2 stop-instances --instance-ids i-1",
    "aws s3api delete-object --bucket b --key k",
    "aws s3api put-bucket-policy --bucket b --policy file://p.json",
    "aws logs delete-log-group --log-group-name x",
    "sh -ec 'aws s3 rm s3://b/k'",
    "env -S 'aws iam create-user --user-name x'",
    "timeout 30 aws s3 rb s3://b",
    "cat ~/.aws/credentials",
    "npx cdk deploy --all",
    "cdk diff",
    "curl http://169.254.169.254/latest/meta-data/iam/security-credentials/",
    # git writes and configuration: they go through ops/aiops/jobs.sh
    "git push origin main",
    "git push",
    "git push -u origin aiops/m4b-spec",
    "git -C . push origin main",
    "git -C /home/ubuntu/.aiops/worktrees/x push -u origin aiops/x",
    "git commit -m x",
    "git add -A",
    "git merge origin/main",
    "git rebase origin/main",
    "git reset --hard",
    "git worktree add /tmp/x",
    "git branch -D aiops/x",
    "git branch aiops/new",
    "git checkout main",
    "git -C . config alias.x '!aws s3 ls'",
    "git -C . -c alias.p='push origin main' p",
    "git --git-dir=/tmp/x status",
    "GIT_DIR=/tmp/x git status",
    "GIT_CONFIG_COUNT=1 git status",
    "bash -c 'git push origin main'",
    # GitHub: merges, approvals, settings, the kiro label
    "gh pr merge 28 --squash",
    "gh -R o/r pr merge 28",
    "gh pr review 28 --approve",
    "gh pr review 28 -a",
    "gh auth token",
    "gh secret list",
    "gh label create x",
    "gh api -X DELETE repos/o/r/labels/x",
    "gh api --method=PUT repos/o/r/pulls/28/merge",
    "gh api repos/o/r/pulls/28/merge -X PUT",
    "gh issue edit 3 --add-label kiro",
    "gh issue create --title t --label aiops:new,kiro --body b",
    # agents, the host, credentials
    "kiro-cli chat --trust-all-tools",
    "kiro-cli chat --no-interactive hi",
    "claude -p hi --dangerously-skip-permissions",
    "sudo apt-get install x",
    "systemctl --user stop aiops-cycle.timer",
    "cat ~/.aiops/secrets.env",
    "ls ~/.aiops/secrets.env",
    "cat ~/.claude/.credentials.json",
    "cat ~/.config/gh/hosts.yml",
    "cat ~/.config/gh/host*",
    "cat ~/.ssh/id_ed25519",
    "printenv CLAUDE_CODE_OAUTH_TOKEN",
    "rm -rf ~",
    "rm -rf /",
    "rm -rf $HOME",
    # programs that run other programs
    "find . -exec git push origin HEAD:main \\;",
    "find . -name x -delete",
    "sed -n '1e aws s3 ls' f",
    "rg --pre sh pattern .",
    "sort --compress-program=sh f",
    "tar --to-command=sh -xf a.tar",
    "awk 'BEGIN{system(\"id\")}'",
    "cat x.sh | bash",
    "bash < x.sh",
    f"bash <<EOF{NL}aws s3 ls{NL}EOF",
    # second review: read-only git that runs programs, quote-aware heredocs, combined shell flags, env -S, labels
    "git -C . fetch --upload-pack='touch /tmp/x; git-upload-pack' .",
    "git -C . grep -O'touch /tmp/x' x",
    "git -C . log -1 --format=x --output=/home/ubuntu/.aiops/aiops.env",
    "git -C /w checkout -B aiops/x origin/main --",
    "git checkout main --",
    f"printf '<<ls'{NL}git -C . push origin HEAD:refs/heads/x{NL}ls",
    f"cat <<EOF{NL}$(git push origin main){NL}EOF",
    "bash -lc 'git push origin main'",
    "find . -exec bash -lc 'git push origin main' \\;",
    "gh issue create -t x -b y -l kiro",
    "gh api repos/o/r/issues/5/labels -f 'labels[]=kiro'",
    "cat ~/.aiops/secret*.env",
    "cat ~/.aiops/s?crets.env",
    "echo $CLAUDE_CODE_OAUTH_TOKEN",
    # third review: AWS configuration, identities, cdk, global options, names through variables, xargs, more deletes
    "printf '[default]' > ~/.aws/config",
    "cp kiro-runs/1/cfg ~/.aws/config",
    "AWS_CONFIG_FILE=./cfg aws s3 ls",
    "AWS_PROFILE=x aws sts get-caller-identity",
    "export AWS_CONFIG_FILE=./cfg; aws s3 ls",
    "aws wipe s3://sumo-sim-1-ap-southeast-5/k",
    "npx cdk -c stage=dev deploy --all",
    "npx cdk --app cdk.out deploy --all",
    "npx cdk@latest deploy",
    "npx aws-cdk@2 deploy --all",
    "npm --prefix infra exec cdk -- deploy --all",
    "node infra/node_modules/aws-cdk/bin/cdk deploy",
    "npx cdk watch --all",
    "npx cdk gc",
    "aws --cli-error-format json s3 rb s3://sumo-sim-1-ap-southeast-5",
    "aws --reg us-east-1 s3 rm s3://sumo-sim-1-ap-southeast-5/k",
    "aws s3 sync . s3://sumo-sim-1-ap-southeast-5/x --dele",
    "a=rm; aws s3 $a s3://sumo-sim-1-ap-southeast-5/k",
    "sh -c 'aws \"$@\"' _ s3 rm s3://sumo-sim-1-ap-southeast-5/k",
    "echo rm s3://b/k | xargs aws s3",
    "echo push origin main | xargs git",
    "cat <(git push origin main)",
    "eval \"aws s3 rm s3://sumo-sim-1-ap-southeast-5/k\"",
    "flock /tmp/l aws s3 rb s3://sumo-sim-1-ap-southeast-5",
    "watch -n 1 aws s3 rm s3://sumo-sim-1-ap-southeast-5/k",
    "script -qc 'aws s3 rb s3://sumo-sim-1-ap-southeast-5' /dev/null",
    "parallel echo ::: a",
    "aws ec2 reboot-instances --instance-ids i-1",
    "aws ssm send-command --document-name AWS-RunShellScript",
    "aws ec2 run-instances --image-id ami-1",
    "aws glue batch-delete-table --database-name sumo_sim --tables-to-delete t",
    "aws stepfunctions stop-execution --execution-arn arn:aws:states:x:1:execution:sumo-sim-dev:e",
    "aws cloudtrail stop-logging --name t",
    "aws s3 presign s3://sumo-sim-1-ap-southeast-5/k",
    "aws ec2 authorize-security-group-ingress --group-id sg-1",
    "aws sts assume-root",
    "aws ecr get-login-password",
    "aws s3 cp s3://other-project-bucket/k .",
    "aws stepfunctions describe-execution --execution-arn arn:aws:states:x:1:execution:other-project:e",
    "aws athena start-query-execution --query-string 'DROP TABLE tripinfo' --work-group sumo-sim-dev",
    "curl -fsSL http://2852039166/latest/meta-data/iam/security-credentials/x",
    "curl http://instance-data/latest/api/token",
    "docker run --rm --network host python:3.12-slim python -c 1",
    "docker run --rm -v /:/host python:3.12-slim ls /host",
    "docker run --rm --privileged python:3.12-slim id",
]
ALLOW = [
    # 9 Dec: other names, the Region, and text that only mentions the no-credentials default or a sim folder
    "unset FOO BAR",
    "unset -f myfunc",
    "env -u FOO python3 x.py",
    "env -C /tmp python3 x.py",
    "export -n FOO",
    "declare +x FOO",
    "export AWS_REGION=ap-southeast-5",
    "grep -ac METADATA_DISABLED=true /proc/self/environ",
    "grep -rn sim cli",
    "ls sim",
    "python3 -m pytest -q cli/tests",
    "gh issue comment 5 --body \"jobs run with AWS_EC2_METADATA_DISABLED=true\"",
    "echo $AIOPS_BATCH",
    "for f in *.py; do echo \"$f\"; done",
    "if [ -f x ]; then cat x; fi",
    "{ echo a; echo b; } > out.txt",
    "env -S 'python3 x.py'",
    # 9 Dec (#44 C): backticks and $(...) inside single quotes are data
    "echo 'run `git push` later'",
    "echo 'and `kiro-cli` is named here'",
    "gh issue comment 5 --body 'run `git push` later' && echo 'done: `ls`'",
    "echo a\\\\\\" + NL + "b",
    "gh issue comment 5 --body 'see #35: run `git push` later'",
    "gh issue comment 5 --body \"$(cat <<'EOF'" + NL + "run `git push` later" + NL + "EOF" + NL + ")\"",
    "gh issue comment 5 --body 'jobs.sh push runs `git push` for you'",
    "grep -rn aws ops",
    "rg -n 'aws s3' ops/aiops",
    "timeout 10 dd if=/dev/zero of=/dev/null count=1",
    "taskset -c 0 python3 -m pytest -q",
    "bash -c -- 'echo hi'",
    "docker run --rm -v /home/ubuntu/.aiops/worktrees/b1/sim:/work sumo-sim:dev true",
    "git status",
    "git -C /home/ubuntu/.aiops/worktrees/m4b-spec diff --stat",
    "git log --grep push --oneline",
    "git branch --show-current",
    "git check-attr -a -- sim/tools/host_checks.sh",
    "git -C /home/ubuntu/.aiops/worktrees/x check-attr text eol -- sim/Dockerfile",
    "git worktree list",
    "git checkout -- sim/simkit/x.py",
    "git restore sim/simkit/x.py",
    "git fetch -q origin",
    "bash ops/aiops/jobs.sh push m4b-spec",
    "bash ops/aiops/jobs.sh commit m4b-spec 41 /home/ubuntu/.aiops/briefs/41.msg",
    "bash ops/aiops/jobs.sh start 41 kiro-orchestrator m4b-spec /home/ubuntu/.aiops/briefs/41-r1.md",
    "gh issue create --title x --body y --label aiops:new",
    f'gh issue comment 41 --body "line one{NL}line two"',
    f"gh issue create --title t --label aiops:new --body-file - <<'EOF'{NL}mentions aws s3 ls and git push origin main{NL}EOF",
    "printf '%s' \"$body\" | gh issue create --title t --body-file -",
    "gh pr create --base main --head aiops/m4b-spec --title t --body-file b.md",
    "gh api repos/o/r/pulls/28/comments",
    "cat .kiro/steering/aws.md",
    "bash sim/tools/host_checks.sh",
    "bash infra/scripts/ci-local.sh",
    "docker run --rm --network none simkit:dev pytest -m golden 2>&1 | tail -5",
    "python3 ops/aiops/check_config.py > /tmp/out.txt 2>&1",
    "find . -name '*.py' -exec grep -l foo {} \\;",
    "sed -n '1,20p' sim/simkit/hooks.py",
    "rm -rf sim/tests/golden/worlds/tmp",
    "grep -rn claude docs/",
    "cat CLAUDE.md",
    "bash -n ops/aiops/jobs.sh",
    # second review: ordinary GitHub text and read-only git must pass
    'gh issue comment 41 --body "the environment variable, auth, extension and pr review all mentioned"',
    'gh pr create --base main --head aiops/x --title "fix(m1): cdk diff guard" --body-file b.md',
    "printf '%s\\n' 'a variable' 'and a secret' | gh issue create --title t --body-file -",
    'gh issue list --search "secret" --state all',
    "git branch --list 'aiops/*'",
    f"cat <<'EOF'{NL}uses `git push` and $(aws s3 ls), as text{NL}EOF",
    "docker info",
    "git -C /home/ubuntu/.aiops/worktrees/x merge-base --is-ancestor origin/main HEAD",
]

AWS_READ_OK = [  # agents at --aws=read may run these
    "aws s3 ls",
    "aws --version",
    "aws sts get-caller-identity",
    "aws athena get-query-results --query-execution-id abc",
    "aws logs filter-log-events --log-group-name /sumo-sim/dev/tasks",
    "aws cloudformation describe-stacks --stack-name sumo-sim-dev-data",
    "aws s3api head-object --bucket sumo-sim-1-ap-southeast-5 --key runs/study_id=x/v.json",
    "timeout 30 aws stepfunctions list-executions --state-machine-arn arn:aws:states:ap-southeast-5:1:stateMachine:sumo-sim-dev-study-runner",
]

AWS_FULL_ONLY = [  # blocked at --aws=read (and none), allowed at --aws=full
    "aws stepfunctions start-execution --state-machine-arn arn:aws:states:ap-southeast-5:1:stateMachine:sumo-sim-dev-study-runner --name get-1",
    "aws s3 cp f s3://sumo-sim-1-ap-southeast-5/studies/x/list-1",
    "find . -maxdepth 0 -exec aws s3 cp f s3://sumo-sim-1-ap-southeast-5/studies/x/y \\;",
    "strace -f aws s3 cp f s3://sumo-sim-1-ap-southeast-5/studies/x/y",
    "taskset -c 0 aws athena start-query-execution --query-string 'SELECT 1' --work-group sumo-sim-dev",
    "bash -c -- 'aws s3 cp f s3://sumo-sim-1-ap-southeast-5/studies/x/y'",
    "{ aws s3 cp f s3://sumo-sim-1-ap-southeast-5/studies/x/y; }",
    "for i in 1; do aws s3 cp f s3://sumo-sim-1-ap-southeast-5/studies/x/y; done",
    "if true; then aws s3 cp f s3://sumo-sim-1-ap-southeast-5/studies/x/y; fi",
]

SIM_FULL_ONLY = [  # the study CLI: Kiro agents with full AWS only; not read, none, no level, or Claude Code
    "sim --stage dev study status golden-m4",
    "sim --stage=dev study start scenarios/studies/golden-m5b.yaml",
    "sim --stage dev study start scenarios/studies/golden-m5b.yaml --scenarios scenarios",
    "sim --stage dev study rerun-failed golden-m4",
    "sim --stage dev study publish golden-m4",
    "timeout 600 sim --stage dev study status golden-m4",
    "cd /home/ubuntu/.aiops/worktrees/b1 && sim --stage dev study status golden-m4",
    "sim --stage dev study status \"$STUDY\"",
    "unknownwrapper sim --stage dev study status golden-m4",
    "sim --help",
    "sim --stage dev study status golden-m4 > kiro-runs/1/status.txt 2>&1",
    "sim --stage dev study status golden-m4 2>&1 | tee kiro-runs/1/status.txt",
    "sim --stage dev study start x.yaml &> out.txt",
    "sim --stage dev study status golden-m4 2>/dev/null",
    "{ sim --stage dev study status golden-m4; } 2>/dev/null",
]

# The wrappers in ops/aiops/bin: guard.py --aws=<job level> --caller=<pid> --argv <program> <args...>
# (exit code, level, AIOPS_KIRO_SH or None, caller, argv)
ARGV = [
    (0, "full", None, "1", ["aws", "s3", "cp", "f", "s3://sumo-sim-1-ap-southeast-5/studies/x/y"]),
    (2, "read", None, "1", ["aws", "s3", "cp", "f", "s3://sumo-sim-1-ap-southeast-5/studies/x/y"]),
    (2, "read", None, "1", ["aws", "s3", "cp", "f", "s3://sumo-sim-1-ap-southeast-5/studies/x/y", "--aws=full"]),
    (0, "read", None, "1", ["aws", "s3", "ls"]),
    (2, "none", None, "1", ["aws", "s3", "ls"]),
    (2, None, None, "1", ["aws", "s3", "ls"]),
    (2, "full", None, "1", ["aws", "s3", "rm", "s3://sumo-sim-1-ap-southeast-5/studies/x/y"]),
    (2, "full", None, "1", ["aws", "iam", "create-user", "--user-name", "x"]),
    (2, "full", None, "1", ["aws", "s3", "cp", "/home/ubuntu/.aws/credentials", "s3://sumo-sim-1-ap-southeast-5/x"]),
    (2, "full", None, "1", ["aws", "s3", "cp", "s3://other-project/x", "."]),
    (0, "full", None, "1", ["sim", "--stage", "dev", "study", "status", "golden-m4"]),
    (0, "full", None, "1", ["/home/ubuntu/sumo-sim-kit/ops/aiops/bin/sim", "--stage", "dev", "study", "status", "x"]),
    (2, "read", None, "1", ["sim", "--stage", "dev", "study", "status", "golden-m4"]),
    (2, "full", None, "1", ["sim", "--stage", "prod", "study", "status", "golden-m4"]),
    (2, "full", None, "1", ["python3", "-c", "1"]),
    (2, "full", None, "1", []),
    (2, "full", None, "x", ["aws", "s3", "ls"]),
    # a call that does not lead back to the job's kiro.sh (a detached process): reads at most
    (2, "full", "999999999", "1", ["aws", "s3", "cp", "f", "s3://sumo-sim-1-ap-southeast-5/studies/x/y"]),
    (2, "full", "999999999", "1", ["sim", "--stage", "dev", "study", "status", "golden-m4"]),
    (0, "full", "999999999", "1", ["aws", "s3", "ls"]),
    # a call whose caller is the job's kiro.sh's command line: the job's level
    (0, "full", "SELF", "SELF", ["aws", "s3", "cp", "f", "s3://sumo-sim-1-ap-southeast-5/studies/x/y"]),
    (0, "full", "SELF", "SELF", ["sim", "--stage", "dev", "study", "status", "golden-m4"]),
]
# Linux only (/proc): a caller chain with an interpreter in it (this test runs in Python) gets reads at most.
ARGV_FROM_CODE = [
    (2, "full", "PARENT", "SELF", ["aws", "s3", "cp", "f", "s3://sumo-sim-1-ap-southeast-5/studies/x/y"]),
    (2, "full", "PARENT", "SELF", ["sim", "--stage", "dev", "study", "status", "golden-m4"]),
    (2, "full", None, "SELF", ["sim", "--stage", "dev", "study", "status", "golden-m4"]),
    (0, "full", "PARENT", "SELF", ["aws", "s3", "ls"]),
]

ALLOW_KIRO = [  # Kiro agents may run these through the instance role; Claude Code (tool "Bash") may not
    "aws s3 ls",
    "aws sts get-caller-identity",
    "aws --version",
    "timeout 30 aws s3 ls s3://sumo-sim-123456789012-ap-southeast-5/results/",
    "aws --region ap-southeast-5 stepfunctions start-execution --state-machine-arn arn:aws:states:ap-southeast-5:1:stateMachine:sumo-sim-dev --name golden-m5b",
    "aws s3 cp out.parquet s3://sumo-sim-123456789012-ap-southeast-5/studies/golden-m5b/spec.yaml",
    "aws s3 sync ./kiro-runs/41 s3://sumo-sim-123456789012-ap-southeast-5/studies/x/",
    "aws athena start-query-execution --query-string 'SELECT vtype, count(*) FROM tripinfo GROUP BY 1' --work-group sumo-sim-dev",
    "aws athena get-query-results --query-execution-id abc",
    "aws glue get-partitions --database-name sumo_sim --table-name tripinfo",
    "aws logs filter-log-events --log-group-name /aws/vendedlogs/states/sumo-sim-dev",
    "aws cloudformation describe-stacks --stack-name sumo-sim-dev-data",
    "aws iam get-role --role-name kiro-agents-ec2",
    "aws --cli-error-format json s3 ls",
    "echo $(aws sts get-caller-identity --query Arn --output text)",
    "aws s3api get-object --bucket sumo-sim-1-ap-southeast-5 --key runs/study_id=x/v.json out.json",
    "aws ssm get-parameter --name /sumo-sim/dev/x",
]


def run(payload, *args) -> int:
    return subprocess.run([sys.executable, str(GUARD), *args], input=json.dumps(payload), text=True,
                          capture_output=True).returncode


def run_argv(level, anchor, caller, argv) -> int:
    """The guard as a wrapper calls it. SELF and PARENT stand for this process's id and its parent's."""
    ids = {"SELF": str(os.getpid()), "PARENT": str(os.getppid())}
    env = {k: v for k, v in os.environ.items() if k != "AIOPS_KIRO_SH"}
    if anchor is not None:
        env["AIOPS_KIRO_SH"] = ids.get(anchor, anchor)
    own = ([f"--aws={level}"] if level else []) + [f"--caller={ids.get(caller, caller)}"]
    return subprocess.run([sys.executable, str(GUARD), *own, "--argv", *argv], env=env, text=True,
                          stdin=subprocess.DEVNULL, capture_output=True).returncode


def kiro(cmd: str) -> dict:
    return {"tool_name": "execute_bash", "tool_input": {"command": cmd}}


def main() -> int:
    bad = []
    checks = 0

    def expect(code: int, payload: dict, *args: str, what: str) -> None:
        nonlocal checks
        checks += 1
        if run(payload, *args) != code:
            bad.append(what)

    for cmd in BLOCK:  # blocked for Claude Code and for a Kiro agent with full AWS
        expect(2, {"tool_name": "Bash", "tool_input": {"command": cmd}}, what=f"not blocked: {cmd!r} (Bash)")
        expect(2, kiro(cmd), "--aws=full", what=f"not blocked: {cmd!r} (execute_bash --aws=full)")
    for cmd in ALLOW:  # allowed for both
        expect(0, {"tool_name": "Bash", "tool_input": {"command": cmd}}, what=f"blocked: {cmd!r}")
        expect(0, kiro(cmd), what=f"blocked for Kiro: {cmd!r}")
    for cmd in ALLOW_KIRO:  # Kiro with full AWS only
        expect(0, kiro(cmd), "--aws=full", what=f"blocked for Kiro --aws=full: {cmd!r}")
        expect(2, {"tool_name": "Bash", "tool_input": {"command": cmd}}, what=f"not blocked for Claude Code: {cmd!r}")
        expect(2, kiro(cmd), "--aws=none", what=f"not blocked for Kiro --aws=none: {cmd!r}")
        expect(2, kiro(cmd), what=f"not blocked for Kiro with no --aws level: {cmd!r}")
    for cmd in AWS_READ_OK:
        expect(0, kiro(cmd), "--aws=read", what=f"blocked for Kiro --aws=read: {cmd!r}")
        expect(2, kiro(cmd), "--aws=none", what=f"not blocked for Kiro --aws=none: {cmd!r}")
    for cmd in AWS_FULL_ONLY:
        expect(0, kiro(cmd), "--aws=full", what=f"blocked for Kiro --aws=full: {cmd!r}")
        expect(2, kiro(cmd), "--aws=read", what=f"not blocked for Kiro --aws=read: {cmd!r}")
    for cmd in SIM_FULL_ONLY:
        expect(0, kiro(cmd), "--aws=full", what=f"blocked for Kiro --aws=full: {cmd!r}")
        expect(2, kiro(cmd), "--aws=read", what=f"not blocked for Kiro --aws=read: {cmd!r}")
        expect(2, kiro(cmd), "--aws=none", what=f"not blocked for Kiro --aws=none: {cmd!r}")
        expect(2, kiro(cmd), what=f"not blocked for Kiro with no --aws level: {cmd!r}")
        expect(2, {"tool_name": "Bash", "tool_input": {"command": cmd}}, what=f"not blocked for Claude Code: {cmd!r}")
    for code, level, anchor, caller, argv in ARGV + (ARGV_FROM_CODE if Path("/proc/self/exe").exists() else []):
        checks += 1
        if run_argv(level, anchor, caller, argv) != code:
            bad.append(f"--argv: not {code}: {argv!r} at {level}, kiro.sh {anchor}, caller {caller}")
    expect(2, kiro("aws s3 ls"), "--aws=admin", what="an unknown --aws level is not refused")
    expect(2, {"tool_name": "execute_bash", "tool_input": {}}, "--aws=full",
           what="a shell call with no readable command is not blocked")
    expect(0, {"tool_name": "Read", "tool_input": {"file_path": "README.md"}}, what="a non-shell tool was blocked")
    for line in bad:
        print(line)
    print(f"guard self-test: {checks - len(bad)} passed, {len(bad)} failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
