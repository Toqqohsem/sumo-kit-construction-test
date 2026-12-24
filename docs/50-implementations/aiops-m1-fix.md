# AIOps batch m1-fix: completion report (stage 50)

## 1. The batch

- **Branch and head:** `aiops/m1-fix`, at `5f04e120b5c7f760867571f461c0487e11393270` (verification 1 in `docs/60-evidence/aiops-m1-fix.md`).
- **The one commit,** read from git. `git log --oneline origin/main..HEAD` gives one line: `5f04e12 fix(m1): refuse a task architecture the simulation image is not built for (#40)`. `git show --stat --format=%s 5f04e12` gives that subject and five files: the five of verification 3a, below.
- **The ticket** is #40. Its title is `fix(m1): refuse a task architecture the simulation image is not built for`, and the commit's subject, above, is that title followed by ` (#40)`. The title is the job's brief's statement: it was not read on GitHub. The scripts of verifications 4, 5 and 6 use the network: `infra/scripts/ci-local.sh` pulls its image (line 23) and calls `npm ci` in a container that has the network (lines 26 to 30), and `sim/tools/host_checks.sh` (lines 13 and 14) and `lambdas/checks.sh` (lines 12 to 18) call `pip install` in a container that is started without `--network none`. The heading of M1's report names the ticket too: "Ticket #40: synthesis refuses a task architecture the simulation image is not built for".
- **The files changed against `origin/main`** (verification 3a):
  - `docs/50-implementations/m1-infra-baseline.md`;
  - `docs/60-evidence/m1-infra-baseline.md`;
  - `infra/lib/compute-stack.ts`;
  - `infra/lib/constructs/platform.ts`;
  - `infra/test/platform.test.ts`.
- **Where the detail is:**
  - M1's report, `docs/50-implementations/m1-infra-baseline.md`, lines 322 to 402, and line 225, which gained one sentence;
  - M1's docs/60, `docs/60-evidence/m1-infra-baseline.md`, from line 2171.

  This report does not repeat that detail.
- **This report and `docs/60-evidence/aiops-m1-fix.md`** were written after the verification, so verification 3a does not list them.

## 2. What the ticket changed

Before the change, synthesis accepted `tasks.architecture: ARM64` together with a `sim/Dockerfile` whose `FROM` pins `--platform=linux/amd64`, and the first sign would have been at task start (M1's report, lines 326 to 328). Now `ComputeStack` calls `checkImagePlatform` (`infra/lib/compute-stack.ts`, line 169) before it builds the session and world task definitions. The guard (`infra/lib/constructs/platform.ts`, lines 21 to 41) takes the `--platform=` value of the Dockerfile's last `FROM`. It refuses, with a `ConfigError`, a literal value whose first two parts differ from the platform the task architecture needs. It accepts a last `FROM` with no flag, and a value that starts with `$` (line 34). A folder with no `Dockerfile` gives no error, as before: the call is inside the existing `fs.existsSync` check (`compute-stack.ts`, line 168). `infra/config/dev.json` and `sim/Dockerfile` are unchanged: verification 3a lists neither. The tests are one new suite, `infra/test/platform.test.ts`, with 26 tests, 14 that expect a refusal and 12 that expect none (M1's report, line 367; the file holds 26 `test(` calls). The change adds no ARM64 support (M1's report, line 388).

## 3. Verification

`kiro-verifier` ran the 12 commands of job `verify-m1-fix` on commit `5f04e120b5c7f760867571f461c0487e11393270`, in the batch's worktree on the agent host. The `date -u` before the first command printed `Fri Dec 11 14:38:12 UTC 2026`, and the `date -u` after the last printed `Fri Dec 11 14:43:35 UTC 2026`. Every one of the 12 exited 0. One read followed verification 6: a `grep -n` of that verification's captured file for the new suite's line and the two totals. It exited 0 and is not a verification. The real output is in `docs/60-evidence/aiops-m1-fix.md`. No command was run again for this report.

| Verification | Command | Exit code | Result |
| --- | --- | --- | --- |
| 1 | `git rev-parse HEAD` | 0 | `5f04e120b5c7f760867571f461c0487e11393270` |
| 2 | `git status --short --untracked-files=all` | 0 | no output |
| 3a | `git diff --name-only origin/main...HEAD` | 0 | five paths: `docs/50-implementations/m1-infra-baseline.md`, `docs/60-evidence/m1-infra-baseline.md`, `infra/lib/compute-stack.ts`, `infra/lib/constructs/platform.ts`, `infra/test/platform.test.ts` |
| 3b | `git diff --check origin/main...HEAD` | 0 | no output |
| 4 | `bash sim/tools/host_checks.sh` | 0 | ruff: `All checks passed!`; pytest: `822 passed, 49 deselected in 49.70s` |
| 5 | `bash lambdas/checks.sh lambdas/expand lambdas/summary cli` | 0 | `== lambdas/expand` with `30 passed in 0.18s`; `== lambdas/summary` with `50 passed in 0.20s`; `== cli` with `45 passed in 0.78s` |
| 6 | `bash infra/scripts/ci-local.sh` | 0 | `Test Suites: 15 passed, 15 total`; `Tests:       268 passed, 268 total`; `Successfully synthesized to /w/infra/cdk.out`; the read after it gives the new suite's line, with its line number in the captured file: `346:PASS test/platform.test.ts` |
| 7 | `docker build -q -t simkit:dev sim` | 0 | one image id: `sha256:5acf6b9e69b075ff4196b1d93a43aac5193203426e4cacc73101e32f0edc3ec8` |
| 8 | `docker run --rm --network none simkit:dev pytest -m golden -v` | 0 | `===================== 49 passed, 822 deselected in 53.48s ======================` |
| 9 | `docker run --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden` | 0 | last line: `w2-storm: begin 79200.0 end 80100.0; loaded 103 inserted 103 running 9 waiting 0; teleports 0; collisions 0; warnings 0` |
| 10 | `bash sim/tools/check_golden_m4.sh` | 0 | last line: `ALL PASS` |
| 11 | `git status --short --untracked-files=all` | 0 | no output |

The numbers of verifications 4 and 8 cross: 822 passed and 49 deselected in verification 4, 49 passed and 822 deselected in verification 8.

## 4. Corrections and additions to M1's report

**What the review was.**
- Ticket #40 was reviewed by Claude Code and by `kiro-reviewer` in one round. Neither found a bug. `kiro-reviewer` found three gaps and ten nits. [the commit's message]
- The reviewer's job was `40-reviewer-20261211T121846Z-5448`, on 11 Dec 2026, after M1's section was written. Each of its gaps and nits is marked "may be carried". M1's section was not edited after the review, so the points that concern its text are corrected here. Ticket #40's comment of 2026-12-11, the one that begins "Round 1's two reviews are in", holds the whole list. [the job's brief]

This job read neither the reviewer's report nor the ticket. The review's points were handed to kiro-doc-writer as data. Each was checked against the lines it cites, and it stands below only as far as that check bears it out. A list of cases below holds the cases the review found; it is not a complete list. [this job]

**Key.** Every statement below ends with one of these marks, in brackets:
- `read, not run`: what the guard does, by kiro-doc-writer's own reading of `infra/lib/constructs/platform.ts`, lines 25 to 36. Nothing was run. The line of the guard that decides is given.
- `cited line`: what M1's report, M1's docs/60 or a code file says, read at the line given.
- `M1's docs/60, lines X to Y`: what a block of M1's docs/60 shows.
- `` `kiro-reviewer`'s reading of Docker, not measured ``: what Docker does.
- `` `kiro-reviewer`'s report ``: the reviewer's own runs and judgements. They are in its job's report and not in the repository. They are not this job's.
- `not known`.
- `the commit's message`: `git show -s --format=%b 5f04e12`.
- `the job's brief`: a statement of the job's brief that this job could not check. The mark also covers the text of ticket #73, its title and its body, as the job's brief quotes it.
- `this job`: what this job did or did not do.

**The guard, line by line** (`infra/lib/constructs/platform.ts`). The points below lean on this reading.
- Line 25 splits the file on LF or CRLF. [read, not run]
- Line 26 drops a line whose first character after any white space is `#`, and a line that holds only white space. Such a line does not end a continuation. [read, not run]
- Line 27 removes one backslash at the line's end, with any spaces or tabs after it. Lines 28 to 30 join a line to the one before when that one lost a backslash. [read, not run]
- Line 32 takes the last instruction whose first word is `FROM`, in any letter case, after any white space. White space on lines 26, 32 and 33 is JavaScript's `\s`. [read, not run]
- Line 33 takes the text after `--platform=`, where that word follows white space, up to the next white space. [read, not run]
- Line 34 accepts in two cases. The first is that `pinned` is `undefined`: line 32 found no `FROM`, or line 33 found no `--platform=` in it. The second is that the text line 33 took starts with `$`. An empty text is neither case, and the guard goes on to lines 35 and 36 with it. [read, not run]
- Lines 35 and 36 compare the text's first two parts, split on `/`, with the platform the task architecture needs, and accept when they are equal. Otherwise lines 37 to 40 throw the `ConfigError`. [read, not run]

### A1. Line 327, "One build was tried"

- Line 327 of M1's report says "One build was tried", and describes it: the `FROM` of `sim/Dockerfile`, built with `--platform linux/arm64`, with an image that is `linux/amd64`. [cited line]
- Under ticket #40, M1's docs/60 holds two builds: "Extra: how Docker reads a continued `FROM`" (from line 3355) and "Extra: a build with a pinned `FROM`" (from line 3399). Line 327 describes the second: its build command is on line 3413 and its image's platform on line 3434. [cited line]
- In the first build the `FROM` pins `linux/arm64` on `scratch` (line 3387), the build asks for `linux/amd64` (line 3370), and the image is `linux/amd64` (line 3393). The image is against its pin. [M1's docs/60, lines 3370 to 3393]
- M1's docs/60 says so itself, on lines 3397 and 3442. Line 327 of M1's report does not. [cited line]

### A2. Lines 334 and 402, a value that starts with `$`

- Line 334 says that such a value is accepted "because it cannot be compared". [cited line]
- The guard accepts every value that starts with `$`, with either architecture: line 34 returns before the comparison. [read, not run]
- The Docker asset passes `platform` and no build argument (`infra/lib/constructs/sim-task-definition.ts`, line 50). [cited line]
- Not said on line 334: such a value can itself be the mismatch. `$BUILDPLATFORM` stands for the platform of the machine that builds. An `ARG` with a literal default behaves as that literal when no build argument is passed. [`kiro-reviewer`'s reading of Docker, not measured]
- Line 17 of `platform.ts`, in the guard's comment, says that a build variable (`$BUILDPLATFORM`) "is accepted: nothing to compare". Like line 334, it does not say that such a value can itself be the mismatch. [cited line]
- The reviewer's scenario starts with the pin as `--platform=$BUILDPLATFORM` and the config as `ARM64`. The guard accepts that pair (line 34). [read, not run]
- The scenario goes on: the deploy builds on an x86-64 runner, and the tasks stop at start. [`kiro-reviewer`'s reading of Docker, not measured]
- Line 402 lists "a single-platform base digest, an earlier stage" as where a platform can come from that the guard does not read. It does not list a `$` value. [cited line]

### A3. Lines 355 to 359, "Cases the rule does not settle"

- Read against the guard, what lines 355 to 359 say the code does is right (guard lines 26 to 36). [read, not run]
- Line 359 names three forms, and its words "the three" match them. [cited line]
- The review found more cases that the list does not hold. They follow. [the job's brief]
- **Three or more backslashes at a line's end.** Line 27 removes one backslash, so line 30 takes the line as continued, as it does for a line that ends in two. [read, not run]
- **`# escape=` with backtick continuations.** Line 26 drops the directive as a comment, and line 27 knows only the backslash. A line that starts with `FROM` and ends in a blank and a backtick is not joined with the line after it (lines 27 to 30). When line 32 takes that line as the last `FROM` and line 33 finds no `--platform=` in it, the guard accepts the pair (line 34), whatever the line after it holds. [read, not run]
- With that directive, Docker takes the backtick for the continuation and reads the line after it as part of the same `FROM`. A platform on that line is then the `FROM`'s: the guard has kept the `FROM` that Docker reads and missed its platform. [`kiro-reviewer`'s reading of Docker, not measured]
- **A heredoc body.** The guard reads no heredoc. For it, a body line is an instruction of its own when line 26 keeps it (it is not blank, and its first character after any white space is not `#`) and the kept line before it does not end in a backslash, with or without spaces or tabs after it (lines 27 to 30). Line 32 takes such a body line for a `FROM` when its first word is `from`, in any letter case, as in `from pathlib import Path` inside `RUN python - <<EOF`. It is the `FROM` the guard reads when line 32 takes no instruction after it for a `FROM`, body line or not. If line 33 then finds no `--platform=` in it, the pair is accepted with either architecture (line 34). If it reads `FROM --platform=<value>`, its value is taken as the pin (lines 33 to 36). [read, not run]
- Docker reads a heredoc's body as text of the instruction that opens it, so for Docker no body line is a `FROM`. Where the guard reads a body line as the last `FROM`, it reads another `FROM` than Docker does. [`kiro-reviewer`'s reading of Docker, not measured]
- **A flag on a `FROM` whose base is an earlier stage.** The guard compares the flag: lines 33 to 36 look at the flag only, never at the base. [read, not run]
- What Docker does with such a flag. [not known]
- **A flag on `FROM scratch`.** The guard compares the flag, for the same reason (lines 33 to 36). [read, not run]
- On the agent host's legacy builder, a `FROM` that pins `linux/arm64` on `scratch`, built with `--platform linux/amd64`, gave a `linux/amd64` image: the image took the build's platform and not the pin. [M1's docs/60, lines 3370 to 3393]
- With `X86_64`, the guard refuses that Dockerfile (lines 35 to 37), although that build gave a `linux/amd64` image. [read, not run]
- What BuildKit does with a flag on `FROM scratch`. [not known]
- **`linux` alone as the value.** Its first two parts are `linux`, which equals neither platform, so it is refused with either architecture (line 36). [read, not run]
- **A quote or a backslash inside the flag's name** (`--pl"at"form=…`). Line 33 wants the text `--platform=` as written. It finds no flag, and the guard accepts (line 34). [read, not run]
- Whether Docker reads such a word as the flag. [not known]
- **A next-line character (U+0085) before `FROM`.** JavaScript's `\s` does not hold U+0085, so line 32 does not take the line for a `FROM`. When the file has no other `FROM`, the guard finds none and accepts (line 34). When line 32 does take other instructions for a `FROM`, the guard reads the last of them, whether it stands before or after that line. [read, not run]
- **CR CR LF after the backslash of a continued `FROM`.** Line 25 takes one CR with the LF, and the other CR stays at the line's end, after the backslash. Line 27 allows only spaces and tabs after the backslash, so nothing is removed and the line is not continued. The `FROM` is kept without the platform of its next line. When it is the file's last `FROM`, the guard accepts (line 34). [read, not run]
- What Docker does with CR CR LF after that backslash. [not known]
- **`sim/Dockerfile` as it is.** It has one `FROM`, on line 4, on one line, with the literal pin `linux/amd64`. It holds no `<<`, no `escape=` or `syntax=`, no carriage return, and no line that ends in two or more backslashes. Lines 6 to 11, 17 to 19 and 32 end in one backslash, so its continued instructions are lines 6 to 12 (`ENV`), 17 to 20 (`RUN`) and 32 to 33 (`RUN`). None of their lines starts with `from`. Its only characters outside ASCII are three section signs, in the comments on lines 1, 15 and 26. [cited line]
- So none of the cases above applies to `sim/Dockerfile` as it is. The guard keeps its line 4 as an instruction of its own (lines 25 to 30), takes it as the only and so the last `FROM` (line 32), takes `linux/amd64` from it (line 33) and compares that literal (lines 35 and 36). [read, not run]

### A4. Line 385, "Each reading rule broken in turn"

- Line 385 says that each reading rule was broken in turn, in eleven changes, and that every change makes at least one of the 26 tests fail. [cited line]
- That is true of the eleven changes that M1's docs/60 lists on lines 3251 to 3261: line 3350, in the output of that run, counts 0 changes with no failing test. [M1's docs/60, lines 3251 to 3350]
- Parts of the reading rules of lines 346 to 351 of M1's report are in none of the eleven: the white space before `FROM` (guard line 32); the white space before `#` or on an otherwise empty line (guard line 26); and which characters may follow the backslash (guard line 27; change 5, on line 3255, removes them all, and no change alters which they are). [cited line]
- The reviewer made fifteen other changes to the guard, one at a time, and the 26 tests stayed green each time. [`kiro-reviewer`'s report]
- #73's body says that the reviewer "changed the guard in fifteen ways", and it lists changes in four groups: "inside the rule as #40's report states it", "inside the reading rules the report states", "in the refusal's text" and "in cases the report lists as not settled by the rule and without a test". Its first criterion asks for seven new tests and lists them. Its third criterion begins "No test pins what the guard does with a case that #40's report lists under "Cases the rule does not settle"", so #73 asks for no test for the changes of the fourth group. [the job's brief]

### A5. Statements about Docker that the section does not mark

- Six lines of M1's section state what Docker does, and none marks its statement "not measured": line 350 ("the last stage is the image that is built"), line 356 ("other spellings Docker accepts"), line 357 ("inherits that stage's platform"), line 358 ("The build itself fails"), line 359 (in each of its three forms "the guard can take another line for the last `FROM` than Docker does") and line 389 (the two ways a mismatch can reach an image). [cited line]
- No block of M1's docs/60 shows them. The file holds `docker build` commands on four lines. Lines 541 and 602 build the smoke image. Each output has one `FROM` step, `[1/5]` (lines 555 and 616), and `infra/smoke/Dockerfile` has one `FROM`, on line 4, with no `--platform`. Lines 3370 and 3413 are the two builds under ticket #40 (the headings on lines 3355 and 3399; line 3444 says "the two Docker builds"). Each sets a `--platform` on `FROM` against the platform the build asks for, which is the first of the two ways of line 389 of M1's report, and M1's docs/60 says that neither settles it (lines 3440 and 3442). None of the four is one of the other cases. [cited line]
- The one reading of Docker that the section did measure is the continued `FROM` of line 353: `Step 1/2`, on line 3387, shows the joined instruction. [M1's docs/60, lines 3355 to 3397]

### A6. The refusal's reason

- The reason says "the image would be built for that platform, and the tasks would stop at start" and ends `("exec format error")`. Those words are on line 39 of `platform.ts`. The message is put together on lines 38 and 39 and is printed on line 341 of M1's report. [cited line]
- Line 356 of M1's report lists "other spellings Docker accepts" (`linux/x86_64`, `linux/aarch64`, upper case, a bare `amd64`) as refused. [cited line]
- The guard refuses each of them with either architecture: none has `linux/amd64` or `linux/arm64` as its first two parts (line 36). [read, not run]
- If Docker reads such a spelling as the platform the tasks need, the pair would work, and the reason would be untrue for it. [`kiro-reviewer`'s reading of Docker, not measured]
- #73 carries this point. [the job's brief]

### B. M1's docs/60, form only

- The block under "Extra: a build with a pinned `FROM`" has no exit codes. Line 3417 reads "The exit codes were not kept." [cited line]
- Line 2194 says that 4 ANSI colour codes are removed in the block under "Extra: how Docker reads a continued `FROM`". That block's header, on line 3376, names the trimmed line ends and the carriage returns, and no colour code. [cited line]
- The section under ticket #40 starts on line 2171 and goes to the file's end. In it the string `sha256sum` stands on two lines, 2205 and 2545, and the file holds it on no other line. Each of the two is a command: the first under "Before: the new tests against `main`'s `infra/lib/`" (from line 2199), the second under "After: the new tests with the guard" (from line 2539). Each names the two lib files and their saved copies, and the hash lines under them, 2216 to 2219 and 2558 to 2561, are those of the files it names. Neither command names `infra/test/platform.test.ts`, so no hash line of the section is that file's. `git status` lists the file as `??` on lines 2215 and 2557. Line 2190 says which blocks are from which of two runs, the "Before" and "After" blocks from the second, and that the two lib files are the same in both. It does not say so of the test file. [cited line]

### C. The tests and the code, carried by #73

- Every line named below was opened and holds what is named. The judgements on those lines are the review's, and the mark says so. [cited line]
- Fifteen changes to the guard that no test catches. Two of them are inside the stated rule: only the architecture part compared, and the last `FROM` that carries a flag taken. [`kiro-reviewer`'s report]
- What #73 lists of those changes, and for which group of them it asks for no test, is in point A4. [the job's brief]
- The `not.toContain('\r')` checks on lines 248 and 261 of `infra/test/platform.test.ts` cannot fail (#73). [`kiro-reviewer`'s report]
- The pair of tests on lines 177 to 185 of that file, named for a commented-out `FROM`, passes with comment lines kept (#73). [`kiro-reviewer`'s report]
- The comment on lines 14 to 19 of `platform.ts` and the one on lines 4 and 5 of the test file state #40's premise, and neither says that it was not measured (#73). In `platform.ts` the premise is on lines 14 and 15. [cited line]
- Line 19 of `platform.ts`, the last line of that comment, says that the guard reads no `# escape=` directive and no heredoc, and follows no `FROM <earlier stage>`. It does not name a line that ends in two or more backslashes (#73). [cited line]
- The `^` branch of `(?:^|\s)` on line 33 of `platform.ts` is dead (#73). [`kiro-reviewer`'s report]
- A `Dockerfile` that is a folder ends synthesis with `EISDIR` and no path; the file is read on line 25 of `platform.ts` (#73). [`kiro-reviewer`'s report]

## 5. Reported, not fixed, and where each now stands

**Carried by ticket #73,** `fix(m1): the platform guard's tests must pin its stated rules, and three statements must be true`. It is the follow-up to #40, and it is not started. Its number, its title and what it carries are the job's brief's statements: the ticket was not read on GitHub, and the job's brief quotes its title and its body. Its points, from section 4:
- tests for the reviewer's changes to the guard that no test catches, but not for all of them. Its body says that the reviewer "changed the guard in fifteen ways" and lists changes in four groups. Its first criterion asks for seven new tests and lists them. Its third criterion begins "No test pins what the guard does with a case that #40's report lists under "Cases the rule does not settle"", so it asks for no test for the fourth group, the changes "in cases the report lists as not settled by the rule and without a test" (A4, C);
- the refusal's reason, which would be untrue for a spelling that Docker accepts (A6);
- the two `not.toContain('\r')` checks (C);
- the pair of tests named for a commented-out `FROM` (C);
- the two code comments that state #40's premise without saying that it was not measured (C);
- the first of those comments, which does not name a line that ends in two or more backslashes among what the guard does not read (C);
- the `^` branch on line 33 of `platform.ts` (C);
- a `Dockerfile` that is a folder (C);
- the correction of M1's report. Its last criterion begins "M1's docs/50 section for #40 is corrected where the batch report `docs/50-implementations/aiops-m1-fix.md` lists a correction or an addition, and records this ticket's change". By that criterion #73 carries the correction of M1's section for what section 4 lists against its text: A1 and A5, and the text side of A2, A3, A4 and A6.

**Carried by no ticket:**
- the forms of Dockerfile that the guard does not read: a `$` value that is itself the mismatch (section 4, point A2), and the cases the review found (section 4, point A3), other than those of the next bullet. #73's body has a part "Not in this ticket", which begins "what the guard cannot read and so accepts". It names these forms: a heredoc body with a line that starts `from`, a `# escape=` directive, a `$` value, a last stage built on an earlier pinned stage, and a line that ends in two or more backslashes. Point A3 holds cases that are not among them. The body's last line, "Needs Ahmad?", says "Whether the guard should refuse what it cannot read is his to ask for";
- the cases of section 4, point A3, in which the guard reads the flag and compares it: "A flag on a `FROM` whose base is an earlier stage", "A flag on `FROM scratch`" and "`linux` alone as the value". The words of #73 that the bullet above quotes are about what the guard cannot read, and these cases are not among the forms that #73 names;
- the comment on line 17 of `platform.ts`, which does not say that a `$` value can itself be the mismatch (section 4, point A2). No criterion of #73 names that comment for this point;
- the smoke image and the two Lambda images, which the guard does not cover (M1's report, lines 389 to 398).

**Stated in this report only:** B. This job changes neither M1's report nor M1's docs/60. Of M1's docs/60, #73's last criterion asks only that it "holds the real output, with each new test's failing run on its changed copy", and the job's brief names no ticket for the points of B.

## 6. Not measured

Nothing here widens what M1's section says.

- **The premise of #40:** that a `--platform` on `FROM` decides the image's platform whatever the build asks for. The agent host has only Docker's legacy builder (M1's report, line 327). In the two builds under ticket #40 in M1's docs/60 the image is `linux/amd64`, once with the pin and once against it (M1's docs/60, line 3442).
- **Anything BuildKit does with a `--platform` on `FROM`, or with any case of section 4.** M1's docs/60 does hold two builds that another builder made: the smoke image, built on Ahmad's laptop with Docker Desktop (lines 3, 541 and 602; lines 542 and 603 read `#0 building with "desktop-linux" instance using docker driver`). Those two builds show none of this, by what `infra/smoke/Dockerfile` holds. It has one `FROM`, on line 4, which names a base pinned by digest and has no flag. It holds no `<<`, no `escape=` or `syntax=`, no carriage return and no line that ends in two or more backslashes. Lines 6 to 8 and 13 end in one backslash, so its continued instructions are lines 6 to 9 (`ENV`) and 13 to 14 (`RUN`), and none of their lines starts with `from`. Its only character outside ASCII is the section sign in the comment on line 1. The file has had one commit, `626c1a8` (`git log -- infra/smoke/Dockerfile`), and the `FROM` step of both builds names that base (M1's docs/60, lines 555 and 616).
- **An ARM64 build of any image** (M1's report, lines 327 and 393).
- **The base digests of the Lambda images** (M1's report, lines 394 to 398).
- **Every statement of section 4** that is marked "read, not run", "`kiro-reviewer`'s reading of Docker, not measured" or "not known". Nothing was run for section 4 in this job.
- **CI's runner on this commit.** The branch is not pushed yet (the job's brief). The 12 commands ran on the agent host; `docs/60-evidence/aiops-m1-fix.md`, under "Which commands", says how they relate to the steps of `.github/workflows/ci.yml`.

## 7. Decisions

None was taken in this batch. M1 OQ-11 stays answered `X86_64` (M1's report, line 388). Whether tasks ever run on ARM64 is Ahmad's decision. Whether any point that section 5 lists under "Carried by no ticket" or "Stated in this report only" becomes a ticket is not decided here.

## 8. SUMO options and other modules

- **SUMO options added, removed or changed:** none. Verification 3a lists no file under `sim/`.
- **Other modules:** no file of another module is changed (verification 3a). Three of the new tests read M2's `sim/Dockerfile` (`infra/test/platform.test.ts`, lines 100 to 111). The first and the third expect a refusal that names `linux/amd64`, and the second expects `X86_64` to be accepted. They will need an edit when that file's pin changes.

## 9. Proposed spec changes, not made

M1-P11, as M1's report words it on lines 400 to 402. It is not repeated here, and this batch proposes nothing more. Point A2 of section 4 says what line 402 leaves out.
