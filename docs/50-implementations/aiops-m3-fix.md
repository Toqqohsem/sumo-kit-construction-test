# AIOps batch m3-fix: completion report (stage 50)

Batch `aiops/m3-fix` holds two fix tickets of M3 (network build), #36 and #37, both done on 9 Dec 2026 in the AIOps loop on the agent host. Each ticket's detail is already in M3's two reports. This report points to them, records the verification of the batch's head commit, and corrects what the last reviews found in M3's sections. The real output of every verification is in `docs/60-evidence/aiops-m3-fix.md`. Below, "M3's report" is `docs/50-implementations/m3-network-build.md` and "M3's docs/60" is `docs/60-evidence/m3-network-build.md`.

## The batch

- **Branch and head:** `aiops/m3-fix`, head commit `848a3bc8f1f6f0fe1424ce9b48d8147cd8dd5570`.
- **Commits:**
  - `13a2c29`, `fix(m3): upload_network.sh refuses symlinks, special files and a wrong file count (#36)`: `sim/tools/upload_network.sh`, `sim/tests/unit/net/test_upload_network.py`, and a section in each of M3's two reports.
  - `91dbae6`, a merge of `origin/main` at `acbd8bd`.
  - `11ce13f`, `fix(m3): test the https length check of simkit net fetch (#37)`: `sim/tests/unit/net/test_fetch.py`, and a section in each of M3's two reports. `sim/simkit/net/osm.py` is unchanged.
  - `848a3bc`, a merge of `origin/main` at `7fa22b3`. Against `11ce13f` it changes seven paths (verification 3b): `README.md`, `docs/50-implementations/m1-infra-baseline.md`, `docs/50-implementations/m4-study-runner.md`, `docs/60-evidence/m1-infra-baseline.md`, `docs/60-evidence/m4-study-runner.md`, `infra/config/dev.json` and `infra/test/config.test.ts`. None of them is a file of the batch or a file this report cites by line.
- **Tickets:** #36, `fix(m3): upload_network.sh must refuse a symlink in the bundle`, and #37, `fix(m3): test the https length check of simkit net fetch`.
- **Files changed against `origin/main`** (verification 3a, taken at `848a3bc` with the command that CI's evidence rule runs; the two new docs are not in it yet): `docs/50-implementations/m3-network-build.md`, `docs/60-evidence/m3-network-build.md`, `sim/tests/unit/net/test_fetch.py`, `sim/tests/unit/net/test_upload_network.py` and `sim/tools/upload_network.sh`.
- **Where the detail is.** This report does not repeat it.
  - M3's report: "Follow-up after M5a: the upload script refuses symlinks, special files and a wrong file count (ticket #36)", from line 100, and "Follow-up: host tests for the https length check of `simkit net fetch` (ticket #37)", from line 217.
  - M3's docs/60: "Ticket #36: the upload script refuses a symlink, a special file and a wrong file count", from line 719, and "Ticket #37: host tests for the https length check of `simkit net fetch`", from line 3054.

## What each ticket changed

- **#36.** The script hashed a bundle's files through symlinks and then built its upload list with `find . -type f`, so a listed file that was a symlink passed every check and was never uploaded, while `manifest.json` still went up. It now refuses, before its first AWS CLI call (line 79) and with exit 1, a bundle folder that holds anything other than regular files and folders (lines 39 to 45) and a folder whose number of files differs from the number of expected names (lines 67, 72 and 74 to 77). `sim/tests/unit/net/test_upload_network.py` went from 11 cases to 26, every run of the script was a pytest case under the test module's stub `aws`, and the limits of the count are under "Reported, not fixed" below.
- **#37.** No behaviour changed. `sim/tests/unit/net/test_fetch.py` went from 5 cases to 12: the seven new cases drive the https branch of `osm.fetch` (`sim/simkit/net/osm.py`, lines 61 to 99) with Python's own `http.client.HTTPResponse` on canned bytes and a replaced `urlopen`, under a guard that fails a test which reaches for the network. They pin that a download shorter than its `Content-Length` and a reply without one are refused with exit code 3 and leave only the empty output folder, and that a complete download is written with its record. `osm.py` has the SHA-256 that M3's report gives for it before and after, `9ad764f4f1da13f7520ee640267293741fa8ad26e7e704c4f7d12ef8c3746c85`.

## Verification

kiro-verifier ran the 12 verifications of job `verify-m3-fix` on commit `848a3bc8f1f6f0fe1424ce9b48d8147cd8dd5570`, between `Thu Dec 10 04:30:14 UTC 2026` and `Thu Dec 10 04:36:48 UTC 2026`. Verifications 3 and 11 are two commands each: 3a and 3b, 11a and 11b. Every command exited 0. The output of each is in `docs/60-evidence/aiops-m3-fix.md`, under "Verification N". Verifications 6 to 10 are the local commands for the four test steps of `.github/workflows/ci.yml`: simkit lint and unit tests, Lambda and CLI tests, CDK assertion tests and synth, and the golden step in the image. CI's viewer step does not apply, because the repository has no `viewer/package.json`.

| N | Command | Exit | Result line |
| --- | --- | --- | --- |
| 1 | `git rev-parse HEAD` | 0 | `848a3bc8f1f6f0fe1424ce9b48d8147cd8dd5570` |
| 2 | `git status --short --untracked-files=all` | 0 | no output |
| 3a | `git diff --name-only origin/main...HEAD` | 0 | the five paths listed under "The batch" |
| 3b | `git diff --name-only 11ce13f9861c27057b7f8efcf2a5c47ac9baa2ff HEAD` | 0 | the seven paths listed under "The batch", at commit `848a3bc` |
| 4 | `bash -n sim/tools/upload_network.sh` | 0 | no output |
| 5 | `bash sim/tools/host_checks.sh sim/tests/unit/net/test_upload_network.py sim/tests/unit/net/test_fetch.py -v` | 0 | `All checks passed!`, then `============================== 38 passed in 0.99s ==============================` (26 cases and 12) |
| 6 | `bash sim/tools/host_checks.sh` | 0 | `All checks passed!`, then `844 passed, 49 deselected in 49.41s` |
| 7 | `bash lambdas/checks.sh lambdas/expand lambdas/summary cli` | 0 | `30 passed in 0.17s` (`lambdas/expand`), `50 passed in 0.16s` (`lambdas/summary`), `45 passed in 0.79s` (`cli`) |
| 8 | `bash infra/scripts/ci-local.sh` | 0 | `Test Suites: 14 passed, 14 total`, `Tests:       241 passed, 241 total`, then `Successfully synthesized to /w/infra/cdk.out` |
| 9 | `docker build -q -t simkit:dev sim` | 0 | `sha256:d8985e8d788aee97bb4aed7a4d9dca640ca3b9edf199469e6ec1b84e133671dd` |
| 10 | `docker run --rm --network none simkit:dev pytest -m golden -v` | 0 | `===================== 49 passed, 844 deselected in 54.16s ======================` |
| 11a | `docker run --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden` | 0 | `net: 2 file hashes match`, and `1 file hashes match` for `w1`, `w1-overload`, `w2-dry` and `w2-storm`; last line `w2-storm: begin 79200.0 end 80100.0; loaded 103 inserted 103 running 9 waiting 0; teleports 0; collisions 0; warnings 0` |
| 11b | `bash sim/tools/check_golden_m4.sh` | 0 | `ALL PASS` |
| 12 | `git status --short --untracked-files=all` | 0 | no output |

## Corrections to M3's report

Both tickets were reviewed once more, by kiro-reviewer and by Claude Code, after their sections were written. The comment of 2026-12-09 17:17:03 UTC on #36 and the comment of 2026-12-09 23:33:58 UTC on #37 hold the summaries. The reviews found no bug and no gap. They found the statements below, which the sections get slightly wrong or leave out. The sections were not edited after the review, so they are corrected here. Line numbers are those of the files at `848a3bc`, and of M3's report where no file is named; they are the same as at `11ce13f`, because the merge changed none of these files (verification 3b). No test, script or probe was run for this section, only reading commands: "read, not run" means that a correction rests on reading the lines it names.

From the review of #36:

- **Line 183, with lines 185 and 199.** It says that the script's `cd "$dir"` (script line 65) can land in another folder "in two cases", CD1 and CD2. There is a third, with no `CDPATH` and no symlinked current folder: a `..` after a symlinked part of the `<store>` path itself. kiro-reviewer showed it with a bash probe on the host's bash (5.2.21, as #36's comment of 2026-12-09 17:17:03 UTC gives it), on the construct (`find -H "$dir"` against `cd "$dir" && pwd -P`) and not on the script. #50's comment of 2026-12-09 17:19:47 UTC adds that the same route runs through the `<region>` argument, with a hand-made manifest that names such a region, where line 199 says "no way found" (read, not run).
- **Line 187.** It names M2's hash check as what would catch other bytes in the listed files. That does not hold when the folder reached is a whole other bundle: the script uploads that folder's own `manifest.json` (script line 111), and M2 checks the files against the manifest it finds (`sim/simkit/bundles.py`, lines 202 and 208), so files and manifest agree. Read, not run.
- **Line 177, and M3's docs/60 line 1301.** Both say "one of them once more as root". Two probe cases ran as root, `test_00_the_user_and_the_script` and `test_ff_find_itself_fails` (M3's docs/60, lines 2278 and 2334: `collected 2 items`, `2 passed in 0.09s`).
- **Line 171.** It closes finding F5 with "round 2's four test functions, six cases". F5's three behaviours take three of the functions, one case each (lines 148 to 150). The fourth function, with three cases, gives the count for no site and for several sites, which is F6's (lines 151 and 172).
- **Line 175.** It says that "one sentence" of M3's docs/60 round 1 text changed. In that line (M3's docs/60, line 724) the label changed too, from "Run twice." to "kiro-verifier's report.", the sentence was reworded, and a sentence was added: "That is its report: no output of that run is recorded in this file." Read from the `diff` of round 1's kept copy, `/tmp/m3-36-r1/docs60-m3-network-build.md`, whose SHA-256 is the one M3's docs/60 gives at line 1313.
- **M3's docs/60 line 1555.** "In a run that was refused nothing was put, so its last three lines name every file": the third of those lines is `put more than once: []`, which names none. The same line says that each case builds a bundle and "changes it"; cases CD1 (i) and CD2 (i) do not change the bundle (lines 1562 and 1565).
- **Lines 126 and 195.** Line 126 says that script lines 53 and 57 carry every manifest entry over as written for what the network build writes, and line 195 that `NetworkManifest` has no other field of the form `"<key>": "<64 hex>"`. A region id of exactly 64 lowercase hex characters is allowed (`sim/simkit/net/region.py`, line 21) and gives a manifest line that script line 57 takes as a file entry named `region`; line 54 then refuses the build's own bundle. Nothing wrong is uploaded. Read, not run.
- **Lines 190 and 198.** "`build.json` is put twice" is the stub's record. On a bucket, script lines 99 to 106 would find the object of the first pass with the same bytes and skip the second put. Read, not run.
- **Lines 202 to 203.** "So no tracked entry is a symlink" rests on `git ls-files -s`, which reads the index, while `cp -r` copies the working tree. A tracked file replaced by a symlink in the working tree is not covered by that check.
- **Line 159.** The words on macOS, "commonly bash 3.2 and a BSD `find`", are unmeasured and name no source. The section itself marks them "neither was looked at here".
- **Script comments.** Lines 5 to 9, 30, 40, 41 to 42 and 75 of `sim/tools/upload_network.sh` say more than the code shows. They are known, and #50 carries them (its comments of 2026-12-09 15:13:25 UTC and 17:19:47 UTC list them). The script is not edited here.
- **Criterion 3 of #36,** "Each new case fails on the script as it is on `main` and passes on the fixed script. Each asserts that the stub recorded no call.", holds for 10 of the 15 new cases: round 1's nine (M3's docs/60, line 1114, `9 failed, 11 passed`) and the FIFO case on copy B, which is `origin/main`'s script (line 2557, `1 failed in 60.11s`). The other five are uploads of valid bundles, and each was shown failing on a broken copy, A, C or D (M3's report, lines 148, 150 and 151). #36's comment of 2026-12-09 17:17:03 UTC says that they pass on `main`'s script. M3's two reports hold no output for it: M3's report says of the three `write_bundle` cases that this is read from the script and was not run (line 151), and of round 2's six cases M3's docs/60 runs only the FIFO case on `main`'s script (lines 2380 and 2485).

From the review of #37:

- **Line 223.** "So lines 86 to 87 never ran in a test." Line 86 of `osm.py` is reached by each successful `file://` download, where its first operand is false. Line 87 and the comparison with the `Content-Length` are what never ran.
- **Line 231.** "A guard that raised `OSError` could be swallowed into a pass." No run shows it. On these tests it would be a failure with a misleading message: `osm.py` line 91 would turn the `OSError` into its "failed" `MissingInput`, and the three refusal cases assert the "is incomplete" text (test lines 129, 159 and 174), which that message cannot give. Read, not run.
- **Lines 240 and 298.** "so the loop of lines 81 to 84 runs more than once" and "`host_checks.sh` itself needs the network for its `pip install`" are both true on reading. A read with an amount asks for at most that amount (`http/client.py`, lines 490 to 494, printed in M3's docs/60 at lines 5028 to 5032), and the body has 1,190,000 bytes against a read of 1,048,576; `sim/tools/host_checks.sh` line 14 runs `pip install`. The section marks neither "read, not run", and the review found no output behind either.
- **Lines 291 to 299 and 335 to 343.** Neither states the limit of the `no_network` guard. It replaces three names (test lines 110 to 112): `socket.getaddrinfo`, `socket.create_connection` and `socket.socket.connect`. Not covered: `connect_ex`, `sendto`, `sendmsg`, `socket.gethostbyname`, `gethostbyname_ex`, `gethostbyaddr`, `getnameinfo`, a name bound before the patch, a child process, and anything below Python's `socket` module. The stronger proof is the measurement of line 298: the 12 cases pass in a container started with `--network none`.
- **Lines 272 to 278.** The list "Not shown to fail on any copy" leaves out test lines 215 and 224. They fail on no copy of `osm.py`, only on two copies of the test file, g4 and g2 (M3's docs/60, "The guard's parts, removed one at a time", where the copies' own line numbers are 214 and 223).
- **Test line 136.** `assert len(body) > 1 << 20` compares two literals of the test file, so it cannot fail whatever `fetch` does. That the complete-download test takes "more than one read" depends on `osm.py` line 81 keeping its read size. #58 carries it.
- **The short download** is tested in one shape: 10 of 17 bytes in one read (test lines 123 to 125 and 165 to 167). #58 carries it.
- **M3's docs/60 line 4261.** "on the final files" holds for the test file and `osm.py`; the two reports were reworded after kiro-verifier's run, as the paragraph's fourth sentence says. "the five blocks below": six follow.
- **M3's docs/60 line 4366.** The hash `bf3eb624...22f2` is in prose only.
- **M3's docs/60 line 4552.** The import list holds for the first probe file. The second imports `no_network` only (line 4896).
- **Line 358.** The wording proposed for design line 328 says "leave nothing behind". The tests assert that the output folder itself stays: `tree(tmp_path) == ["osm"]` (test lines 131, 161 and 176).
- **Missing from "Reported, not fixed"** (lines 344 to 355). The record is written after the rename and outside the `try` (`sim/simkit/net/osm.py`, lines 95 to 98). If that write fails, the extract stays without a record, a second fetch into the folder is refused (lines 71 to 72), and the `OSError` leaves `main`, which catches `SimkitError` only (`sim/simkit/cli.py`, lines 289 to 297). Read, not run. #58 carries it.

## Reported, not fixed, and where each now stands

These are the items of M3's two "Reported, not fixed" lists (lines 182 to 210 for #36, lines 344 to 355 for #37), with what the corrections above add. No follow-up ticket is started.

- **#50,** `fix(m3): upload_network.sh must upload exactly the files it checked`, not started:
  - the script's own `cd "$dir"` (line 65): the folder checked may not be the folder uploaded (CD1, CD2, and the third route above);
  - the unquoted loop `for rel in $files` (lines 68 and 95), which splits names on whitespace and expands glob characters (S3);
  - the manifest parsing of lines 53 and 57 (S4, S5, and the 64-character region id above);
  - no refusal of a listed path that is absolute or contains `..` (S2, together with the loop; alone, no way found);
  - the `<region>` argument, which is not validated (M3's report: no way found; see the correction to line 199);
  - the script's comments.
- **#51,** `fix(m5a): upload_population.sh must check and upload one resolved folder`, not started: `sim/tools/upload_population.sh` runs the same `cd "$dir"` at its line 61. It is M5a's script, unchanged here and not run here.
- **#58,** `fix(m3): simkit net fetch must refuse a bad Content-Length and an empty download, and never leave an extract without its record`, not started:
  - a `Content-Length` that is not a number: a `ValueError` leaves `fetch` and `main` (measured, P1);
  - the record write outside the `try` (read, not run);
  - an empty download is accepted with a record (measured, P10);
  - test line 136 and the single shape of the short download;
  - the measurement of what osmium does with a truncated extract, which nobody has taken.
- **#59,** `decision(m3): what simkit net fetch does with a reply it cannot check by length, a redirect, and an osmium failure`, parked for Ahmad:
  - a complete reply without `Content-Length` is refused (measured);
  - a reply whose `Content-Length` understates its body is cut at the declared length and accepted with a record (measured, P2);
  - `urlopen` follows redirects, and the record keeps the URL asked for (read, not run);
  - `cmd_fetch` leaves the extract and its record when osmium fails afterwards (read, not run).
- **No ticket:**
  - `infra/scripts/upload-golden-inputs.sh` line 23 builds its upload list with `find inputs worlds -type f`, on a store that `sim/tools/golden_store.sh` copies from the committed fixtures with `cp -r`. M3's report says "no way found for the tracked fixtures" (line 200), within the limit given above for lines 202 to 203.
  - Other scripts capture `cd`'s output in `$(cd ... && pwd)` to find their own folder (M3's report, line 204): no way found, and none of them uploads.

**Until #50 merges,** a run of `upload_network.sh` can still end with exit 0 and a bucket that differs from the bundle it checked, in two kinds of way.
- **Through the names.** A hand-made bundle with a blank or a glob character in a file name (S2, S3), or with a manifest key that holds a leading blank or a quote (S4, S5), can still pass the script. A bundle that the network build wrote, that is what `write_bundle` writes for the build's site ids, cannot go this way: its names hold none of these characters (M3's report, lines 126, 191 and 195: the names are read from the code; that the script uploads such bundles whole is measured for no site, one site and three sites). `write_bundle` itself does not check the keys of `gates`.
- **Through the run.** With `CDPATH` exported and a relative store (CD1), or with a `..` in the store path after a symlink, which is the current folder in CD2 and a part of the path itself in the third route, the script can check one folder and upload another, when a second folder at the path that `cd` reaches holds exactly the expected file names as plain files (M3's report, line 187). For CD1 and CD2, that the script exits 0 with its eight puts, and that it lists the folder that `cd` reached (it refuses a file that only that folder holds), is measured on the bundle of the suite's `store` fixture (M3's report, lines 184 and 185; M3's docs/60, lines 1555, 1562, 1563, 1565 and 1566); that the bytes put come from that folder is read from the script (M3's report, line 186). The third route is shown on the construct only. Nothing in these routes depends on the names, so by reading they hold for a bundle that the build wrote too; that was not run. #50's body says that none of its weaknesses can come from a bundle that `write_bundle` wrote; the reason it gives covers the names only.

One bundle of the build is refused outright: one whose region id has exactly 64 lowercase hex characters (read, not run).

## Not measured

Taken from M3's two sections (lines 153 to 159 and 335 to 343). Nothing here widens them.

- **#36.** Not run: the `shasum` and `openssl` halves of script lines 28 and 29; any `find` other than GNU find 4.10.0; any bash other than 5.2.37; macOS; Git Bash on Windows; Ahmad's machine, where the script is run. A `find` that itself fails at line 44 was run for one cause only (FF).
- **#37.** A real https download: no server and no TLS took part. `urllib.request.urlopen` and its handlers (redirects, proxies, error statuses). Any Python other than 3.12.16. What the `simkit` process prints and returns when `Content-Length` is not a number. Whether osmium notices a truncated extract. The assertions listed as not shown to fail on any copy. The `timeout` and the `User-Agent` header. `simkit net fetch` against a real URL (ticket #43).
- **CI's runner has not run this commit.** The branch is not pushed yet. M3's two sections say the same of their own changes (lines 159 and 308): `.github/workflows/ci.yml` runs on `ubuntu-latest`.

## Decisions

None was taken in this batch. Four questions wait for Ahmad on #59: a reply without `Content-Length`, a reply that understates its length, redirects, and the extract left when osmium fails. The proposed spec changes below wait for his approval too.

## SUMO options and other modules

- **SUMO options added, removed or changed:** none.
- **Changes to other modules:** none. The five files of verification 3a are M3's script, M3's two test files and M3's two reports.

## Proposed spec changes, not made

The wording proposed is in M3's report, in its two points "Proposed spec changes, not made" (lines 211 to 214 and 356 to 358):

- `.kiro/specs/m3-network-build/design.md` line 34 (section 1, what `fetch` refuses): wording at line 357.
- `design.md` line 278 (§9 item 1, what the upload script refuses): wording at line 212.
- `design.md` line 328 (§12's unit-test row): wording at line 213 for the upload script's cases and at line 358 for `fetch`.
- `.kiro/specs/m3-network-build/requirements.md`, R8.3's first point: wording at line 214.

One correction, from the section above: the wording at line 358 says that the refused downloads "leave nothing behind". The tests assert that the output folder itself stays, so the wording should say that nothing is left but the empty output folder.
