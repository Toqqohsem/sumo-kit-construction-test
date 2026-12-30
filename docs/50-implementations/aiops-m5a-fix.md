# AIOps batch m5a-fix: completion report (stage 50)

## The batch

- **Branch and commit.** The branch is `aiops/m5a-fix` (verification 6, entry E73; every `E<n>` here is an entry of `docs/60-evidence/aiops-m5a-fix.md`, "the evidence file"). The checks ran on `b52bc715a47a54059a2eb78c2ff825e6a843cb6e` (verification 1, entry E68), which was the branch's head when they ran. This report and the entries of those checks are not in that commit: they are committed after it.
- **The five commits when the checks ran** (verification 5, entry E72, `origin/main..HEAD`), four tickets' commits and one merge of `origin/main`: `b52bc71` `fix(m5a): the trip-model gate tells the author to quote YAML's own value forms, and refuses a key value that names nothing (#97)`; `39e8f7c` `fix(m5a): the trip-model gate refuses the synthetic fixture's approver written as !!binary (#67)`; `57f1eae` `fix(m5a): simkit pop refuses an unreadable YAML file, a NaN share and a repeated key (#65)`; `1635e80` `Merge remote-tracking branch 'origin/main' into aiops/m5a-fix`; `170e61b` `fix(m5a): upload_population.sh checks and uploads one resolved folder (#51)`.
- **The ten files** that the branch changed against `origin/main` when the checks ran (verification 3, entry E70): `docs/50-implementations/m5a-population.md` ("M5a's report"), `docs/60-evidence/aiops-m5a-fix.md`, `docs/60-evidence/m5a-population.md` ("M5a's older evidence file"), `sim/simkit/pop/config.py`, `sim/tests/unit/pop/test_pop_gate_approver.py`, `sim/tests/unit/pop/test_pop_gate_numbers.py`, `sim/tests/unit/pop/test_pop_gate_quote_and_keys.py`, `sim/tests/unit/pop/test_pop_upload.py`, `sim/tests/unit/pop/test_pop_yaml_loader.py` and `sim/tools/upload_population.sh`.
- **#51**, `fix(m5a): upload_population.sh must check and upload one resolved folder`. Detail: M5a's report, "## Ticket #51: the upload script checks and uploads one resolved folder (29 Dec 2026)", line 148. Runs: M5a's older evidence file, the section with the same heading, from line 1397 to the file's end.
  - Before (line 154): the script hashed the bundle's files as `"$dir/..."`, then ran its own `cd "$dir"` and uploaded relative names from the folder that bash's `cd` reached. Where `cd` reaches another folder than the kernel does (routes R1 to R3, lines 157 to 159), it uploaded bytes it had never hashed and exited 0.
  - Now (lines 165 to 171): one `CDPATH= cd -P "$dir"`, line 49 of `sim/tools/upload_population.sh`, is the first access to the bundle folder and the only `cd`, and every later read names its file relative to the current folder. The test file, `sim/tests/unit/pop/test_pop_upload.py` (line 150), has 6 new cases (line 307).
- **#65**, `fix(m5a): simkit pop must refuse an unreadable YAML file, a NaN share and a repeated key, and test three trip-model outcomes`. Detail: M5a's report, "## Ticket #65: the YAML loaders and the trip-model gate refuse five inputs they let through (30 Dec 2026)", line 332. Runs: entries E1 to E33.
  - One file of code, `sim/simkit/pop/config.py`, and two new test files, `sim/tests/unit/pop/test_pop_yaml_loader.py` (41 cases) and `sim/tests/unit/pop/test_pop_gate_numbers.py` (23 cases) (line 337).
  - `_load_yaml`, which reads the settings file, the sources file and the trip model, sorts a failed read into four refusals, refuses a node that is reachable from itself, and constructs the document through a `yaml.SafeLoader` that refuses a key written twice (line 338). `numbers`, inside `gate`, gives a NaN and an integer that `float()` cannot hold a reason each (line 339).
- **#67**, `fix(m5a): the trip-model gate must refuse the synthetic fixture's approver when it is written as !!binary`. Detail: M5a's report, "## Ticket #67: the gate refuses the synthetic fixture's approver written as `!!binary` (30 Dec 2026)", line 438. Runs: entries E34 to E48.
  - Before (line 442): `gate` compared `approval.by` with the text `synthetic fixture` by `==`, and a value written as YAML `!!binary` loads as bytes, which never equal text, so the gate gave no reason.
  - Now (lines 444 and 446): a new helper, `_is_synthetic_approver`, compares a bytes value with the approver's text encoded as UTF-8, and any other value with the text as before. One file of code, `config.py`, and one new test file, `sim/tests/unit/pop/test_pop_gate_approver.py` (three cases).
- **#97**, `fix(m5a): the trip-model gate must refuse YAML value forms that need quotes, and a row whose key holds a value that names nothing`. Detail: M5a's report, "## Ticket #97: the gate says "quote it" for YAML's own value forms, and refuses a key value that names nothing (30 Dec 2026)", line 498. Runs: entries E49 to E67.
  - Rule 2, "quote it" (lines 504 to 507): an unquoted date in `approval.date`, whole-number keys of a `distribution` (trip counts), and a whole number as `day_start` or as a bin's start or end each get a gate reason that says to quote the value.
  - Rule 4 (line 510): a row of `trips_per_day`, `purposes` or `modes` whose `key` gives one of the five key fields a value that equals none of the field's values in `KEY_VALUES` gets a reason that says the value names nothing. One file of code, `sim/simkit/pop/config.py`, and one new test file, `sim/tests/unit/pop/test_pop_gate_quote_and_keys.py` (30 cases) (line 502).
- **Two sets of runs.** Each ticket's own runs were made before its change was committed, on the commit they name: ticket #51's on `77dffde`, "with the ticket's changes uncommitted" (M5a's older evidence file, line 1399); E1 to E33 on `1635e80dd384`, E34 to E48 on `57f1eaef0c89` and E49 to E67 on `39e8f7cbfc7a`, where the `git status` entries E28, E43 and E62 list the ticket's files as modified or untracked. Entries E68 to E82 ran on the verified commit.

## Verification

`kiro-verifier` ran the fifteen commands of the table on `b52bc715a47a54059a2eb78c2ff825e6a843cb6e` (each of the entries E68 to E82 names commit `b52bc715a47a`), in the table's order, between 2026-12-30 09:23:41 UTC and 2026-12-30 09:29:50 UTC, the times that entries E68 and E82 give. Every entry shows exit 0.

| N | Command | Entry | Exit | Result line |
| --- | --- | --- | --- | --- |
| 1 | `git rev-parse HEAD` | E68 | 0 | `b52bc715a47a54059a2eb78c2ff825e6a843cb6e` |
| 2 | `git status --short --untracked-files=all` | E69 | 0 | one line: ` M docs/60-evidence/aiops-m5a-fix.md` |
| 3 | `git diff --name-only origin/main...HEAD` | E70 | 0 | ten lines: the ten files named under "The batch" |
| 4 | `git diff --check origin/main...HEAD` | E71 | 0 | no output |
| 5 | `git log --format="%H %P %s" origin/main..HEAD` | E72 | 0 | five lines: the five commits named under "The batch", each with its full hash, its parent (the merge: its two parents) and its subject |
| 6 | `git rev-parse --abbrev-ref HEAD` | E73 | 0 | `aiops/m5a-fix` |
| 7 | `sha256sum sim/tools/upload_population.sh ... docs/60-evidence/m5a-population.md` (nine paths) | E74 | 0 | nine lines, one hash each: the ten files named under "The batch" less `docs/60-evidence/aiops-m5a-fix.md` |
| 8 | `bash sim/tools/host_checks.sh` | E75 | 0 | `All checks passed!`, `1143 passed, 125 deselected in 59.18s` |
| 9 | `bash lambdas/checks.sh lambdas/expand lambdas/summary cli` | E76 | 0 | `== lambdas/expand`, `30 passed in 0.19s`, `== lambdas/summary`, `60 passed in 0.26s`, `== cli`, `45 passed in 0.80s` |
| 10 | `bash infra/scripts/ci-local.sh` | E77 | 0 | `Successfully synthesized to /w/infra/cdk.out`, and the summary's six stacks with 17, 10, 6, 1, 15 and 2 resources. E77 shows the last 20 of its 420 lines, from `+ npx cdk synth --quiet -c stage=dev` on, so it does not show the result line of `npm test`, which the script starts before the synth |
| 11 | `docker build -q -t simkit:dev sim && docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v` | E78 | 0 | `125 passed, 1143 deselected in 139.15s (0:02:19)`; the entry names the image `simkit:dev 20c2adcfb3cf` as built (the last 20 of 153 lines shown) |
| 12 | `docker run --memory 8g --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden` | E79 | 0 | `net: 2 file hashes match`, `w1: 1 file hashes match`, `w1-overload: 1 file hashes match`, `w2-dry: 1 file hashes match`, `w2-storm: 1 file hashes match` |
| 13 | `bash sim/tools/check_golden_m4.sh` | E80 | 0 | `ALL PASS` (the last 20 of 123 lines shown) |
| 14 | `git status --short --untracked-files=all` | E81 | 0 | one line: ` M docs/60-evidence/aiops-m5a-fix.md` |
| 15 | `git diff --numstat` | E82 | 0 | one line: 251 added and 0 taken out in `docs/60-evidence/aiops-m5a-fix.md` |

## Not in this batch

- **Ticket #51:** M5a's report, the paragraphs that start "**Reported, not fixed.**" (line 274), "**Proposed spec or rule changes**" (line 316) and "**Left open.**" (line 328).
- **Ticket #65:** M5a's report, the paragraphs that start "**Proposed spec or rule changes**" (line 420) and "**For Ahmad to confirm**" (line 429).
- **Ticket #67:** M5a's report, the paragraph that starts "**The limit of the fix**" (line 476).
- **Ticket #97:** M5a's report, the paragraphs that start "**For ticket #66**" (line 553) and "**For Ahmad to confirm.**" (line 561).
- **#102**, `fix(m5a): simkit pop must end as a refusal, not a traceback, for a YAML value PyYAML cannot build and for a source or polygons file that is not UTF-8`: open; it came out of the reviews of #65 and belongs to M5a's next fix batch.
- **#66**, `spec(m5a): design section 7 gains two gate rules: quote YAML's own value forms, and no key value that names nothing`: open; it is the spec ticket for the design wording that ticket #97's section proposes.

## SUMO options, decisions, proposals

- **SUMO options added, removed or changed:** none. Each ticket's section of M5a's report says so of its own change (lines 330, 340, 496 and 502).
- **Decisions taken by this job:** none. The choices the tickets made and list for Ahmad to confirm are in M5a's report, in the paragraphs at lines 429 and 561, and are not repeated here.
- **Proposed spec or rule changes by this job:** none. The spec wording the tickets propose is in M5a's report, in the paragraphs at lines 316, 420 and 553, and is not repeated here.
