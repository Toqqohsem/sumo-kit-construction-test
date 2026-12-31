# M5a Population generator: requirements

Stage 30 (scoped spec). Written from:
- the approved full spec (doc rev 113, 3 Dec 2026);
- `AGENTS.md` and `.kiro/steering/sumo.md`;
- the research doc the full spec cites (*Driver personas: research sources*, 3 Dec 2026);
- M2's and M4's merged code;
- a check of the live OpenDOSM, data.gov.my and DOSM pages on 7 Dec 2026 (§ Source facts).

Revised on 24 Dec 2026 (ticket #42): OQ-15 is answered with a new household-size source, and § Source facts, R5.2, D3, D8, OQ-1, OQ-3 and M5a-P2 follow it. The revision note in `design.md` lists every change.

Revised on 31 Dec 2026 (ticket #76), in two parts. Nothing in how the population is generated changes, and no source and no setting.
- **Part 1 records how the search for DOSM's own labour tables ended.** § Source facts gains a row for the four state tables that were found, and its `employment_sector` and `wages_occupation` rows point to it. OQ-20 asks whether M5a uses any of the four. R5.3, D10, D15 and OQ-18 are corrected where the tables, or the end of the search, made a sentence untrue or incomplete.
- **Part 2 specifies a report-only cross-check** of a built population against the public dataset Nemotron-Personas-Malaysia: R7, D16 to D23 and M5a-P6, with one line each under "Depends on" and "Not in this module".
- **Two small corrections come with it:** R3.2 points to design §7 for the gate's rules, and OQ-9 quotes the reasons the build gives.

The revision note in `design.md` lists every change of this revision too.

"FS › X" cites a full-spec section by name.

**Delivers** (FS › Building it with Kiro agents, M5a row): a synthetic population from DOSM tables, versioned, with the match test and the bias tests.

**Done when** (same row): district totals match DOSM within tolerance; no ethnicity field anywhere. In Ahmad's words, that rule "applies to the population tables we generate and to the bundle, not to the raw sources" (OQ-17, answered on 9 Dec 2026, ticket #42).

**What can be built now, and what cannot.** Households and persons can be built from published tables. Some of their attributes cannot, and neither can trips:
- No published source gives the trip mix (FS › Open questions, row 6, and § Source facts).
- None gives place of work, a household-size distribution, cars per household, or Malaysian driving-style shares.

AGENTS §8 forbids inventing those numbers. So M5a builds the machinery and the checks for all of them, leaves each unsourced attribute empty, and generates trips only from a trip model you approve (D5, OQ-9 to OQ-11). The done-when needs households and persons only.

EARS forms: ubiquitous ("The population build shall…"), event ("When…"), unwanted behaviour ("If…, then…"), optional feature ("Where…").

## Depends on

- **M2's code** (merged, PRs #6–#8, #10):
  - `simkit.rng.for_purpose` for every random draw (M2 R3.2);
  - `simkit.timewin`'s time base for `depart_time`: seconds since 00:00 Malaysia time, past 86,400 after midnight (M2 OQ-15, "binds M5a's `depart_time`");
  - `RunInput.scenario.population` and `WorldManifest.population_version`, the version name every run and world carries;
  - pyarrow, already in simkit.
- **M3's spec revision and Klang Valley run** (not merged yet; branch `spec/m3-before-build`). It provides the districts (`scenarios/regions/klang-valley.yaml`) and their polygons. The revision's R1.4 puts the polygons in each network bundle's `region.geojson`, and its task 14 commits the Klang Valley copy as `scenarios/regions/klang-valley.geojson`. M5a is built and proven on a synthetic region (D7), and needs M3 only for the real Klang Valley build.
- **Published tables**, fetched by a Kiro worker task and pinned by SHA-256 (D3).
- **For the cross-check of R7 only:** a built Klang Valley population version in a local store (task 13), and the three files of the dataset Nemotron-Personas-Malaysia, which stay outside the repository (D23). The population build depends on neither.

## Used by

| Module | Uses from M5a |
| --- | --- |
| M4b World layer | `trips`: each trip's departure time, vehicle class, origin and destination, for the world's demand; `population_version` in `world_id` |
| M5b Personas and deliveries | `persons.driving_style` and the attributes the mapping table reads; `trips.purpose` for urgency |
| M4b sessions, M6 viewer | Each world vehicle's id leads back to its person and household, so KPIs can be grouped by persona (FS › What is recorded per vehicle) |
| M8 Phase 2 | Calibration replaces the trip model's assumptions with values fitted to RTVM volumes |
| You | The build report: the match test, the comparisons with published figures, feasibility and diversity, the bias tests, and every attribute's lineage |

## Not in this module

- **The mapping table** from style and urgency to SUMO parameters, the delivery scheduler and the conditions library (M5b).
- **Routing trips on the network and running worlds** (M4b). M5a writes trip ends as places, not edges (D6).
- **Calibration against RTVM 2024** (M8). Every population is uncalibrated, and its trips are an assumption until then.
- **LLM-written bios.** FS makes them optional and off by default; M5a does not build them.
- **Choosing data sources, shares or trip-model values.** This spec lists what exists; you decide (open questions).
- **Uploading.** Ahmad runs the upload script (R4.5); agents never do.
- **Using Nemotron-Personas-Malaysia as a source.** It is a cross-check only (Ahmad, 24 Dec 2026, ticket #76). No figure from it enters the settings, the sources or the trip model (R7.10).

## Source facts (checked 7 Dec 2026)

Licence of every OpenDOSM and data.gov.my table: CC BY 4.0.

| Table | Grain and years | What matters here |
| --- | --- | --- |
| `population_district` | district × sex × 5-year age band (0–4 … 85+) × ethnicity; 2020 (adjusted Census) and 2021–2026 (estimates) | Counts in thousands, one decimal (steps of 100 people). Has an `ethnicity` column; its `overall` rows include non-citizens. Kuala Lumpur and Putrajaya are `W.P. Kuala Lumpur` and `W.P. Putrajaya`. DOSM writes `Ulu Langat`. |
| `lfs_district` | district, totals only (no sex or age); 2018–2024 | No Kuala Lumpur or Putrajaya rows. Writes `Hulu Langat` up to 2020 and `Ulu Langat` from 2021. Its working-age base (labour force plus outside) is the survey's own, not `population_district`'s 15–64 count. |
| `lfs_state_sex` | state × sex; 1982–2025 (Putrajaya 2011–2025) | Has `W.P. Kuala Lumpur` and `W.P. Putrajaya` rows, and the sex split the district table lacks (Selangor 2024 participation: men 84.3%, women 70.3%). |
| `employment_sector` | national × sex; 3 sectors (agriculture, industry, services); 2001–2025 | National only, in percent (`proportion`); shares may not sum to 100 because of rounding. Applied to the Klang Valley, the national mix gives about 12% of men agricultural jobs. A state table, *Employed persons by industry and state* (archive.data.gov.my, CSV, 1982–2021), exists as an alternative (OQ-18). DOSM's time-series page also has a state table of employed persons by industry (Table 12 in the Labour Force Survey time-series row below; OQ-20). |
| `wages_occupation` | national × sex; 9 MASCO groups; employees aged 15–64, citizens; 2010–2025 | National only; citizen employees only, self-employed excluded. DOSM's time-series page has a state table of employed persons by occupation (Table 11 in the Labour Force Survey time-series row below; OQ-20). |
| `hh_income_district` | district mean and median monthly household income; 2019, 2022, 2024 | Citizen households only. 2024 has no Kuala Lumpur or Putrajaya rows; `hh_income_state` 2024 has them (mean stored as an integer, median as a float). |
| `hh_poverty_district` | district absolute and relative poverty (% of households); 2019, 2022, 2024 | Same 2024 gap; `hh_poverty_state` fills it. Its relative-poverty definition is stated two ways (OQ-4). A first calculation (review, 7 Dec) puts the log-normal's share below half the national median at 8.6% for Sepang against a published 1.1%, and 2.9% for Ulu Langat against 0.3%: the two-number fit misfits some districts' lower tail. |
| JPJ `registration_transactions_*` | new registrations by type, make, fuel and JPJ office state; 2000–2026 | Flows of new vehicles, by the registering office's state: not ownership. |
| DOSM *Basic Amenities Survey Report 2024*, Table 3.8 (PDF, Excel) | % of households owning a car, and a motorcycle, by district | Read by task 11 on 24 Dec 2026. Citizen households only: the report's notes say so. Percentages only, no counts per household. "Owning" is read here as owning at least one: no definition was found in the report. |
| Average household size, Census 2020 (read on 24 Dec 2026) | by district: (a) DOSM *Special Report: Living Quarters Malaysia*, Table 3: households and population by type of living quarters; (b) DOSM's Kawasanku dashboard, labelled MyCensus 2020; (c) *Key Findings: Administrative District*, only on DOSM's eStatistik portal, not obtained | No size distribution. (a) prints counts, so the average is population ÷ households. (b) equals (a)'s totals, which include collective living quarters such as hostels, in all 158 districts compared. (a)'s housing-unit rows leave those out. |
| DOSM *Labour Force Survey (LFS) Time Series Statistics by State, 1982 - 2025*, four tables: Table 4, Labour force by age group; Table 9, Employed persons by age group; Table 11, Employed persons by occupation; Table 12, Employed persons by industry (seen on 24 Dec 2026, ticket #42; not sources) | by state: Malaysia and each state, both sexes together; years as the heading gives them, 1982 - 2025, with some series starting later (Putrajaya's in 2011) | They stand on DOSM's time-series page, https://www.dosm.gov.my/portal-main/time-series, under that heading, each as Excel and PDF. None is fetched into the repository, committed or used: whether M5a uses any of them is OQ-20. Seen on that page: no occupation by industry table and no district table. The record names no table by sex: each of the four is for both sexes together. Reuse terms: the files opened state no terms of their own, and whether DOSM's site terms cover them is open for Ahmad (OQ-20). This spec states nothing else about them: no column, no age group, no licence. The annual Labour Force Survey report was not read; Ahmad closed the search on 31 Dec 2026 (ticket #42). The record: `docs/60-evidence/kiro-42.md`, sections "Found while looking, not committed", "Reuse terms, for Ahmad" and "What is left of #42". |
| Trip rates, purposes, departure times; place of work; driving-style shares | none found | JICA Klang Valley reports exist only as scanned images. Nasaruddin et al. (2024) may give style shares in its paywalled full text. |

## Requirements

### R1 Sources and import

- **R1.1** The population build shall read only tables listed in a committed sources file, giving for each:
  - its URL, SHA-256 and licence;
  - for a table transcribed from a PDF or dashboard, the document, the page and the table number.

  The settings name the data year each attribute uses.

  *FS › Who (sources table); FS › Synthetic microdata (lineage); AGENTS §8*
- **R1.2** If a source file's SHA-256 differs from the sources file, then the build shall stop before generating anything. *AGENTS §8 (inputs immutable once versioned), §9*
- **R1.3** The import shall keep only the `overall` ethnicity rows, then drop the ethnicity column and every other column whose name is about ethnicity, race, religion or a person's name, in English or Malay. No column is exempt. Both happen before any other step reads the table. *FS › Bias guard; AGENTS §8*
- **R1.4** If a source table lacks a column, district, year or category the build needs, then the build shall stop and name the table and what is missing. *AGENTS §9*
- **R1.5** The build shall match each region district to each table's spelling through a committed name map (for example `Hulu Langat` → `Ulu Langat`, `Kuala Lumpur` → `W.P. Kuala Lumpur`), never by fuzzy matching. *FS › Sources (the DOSM line writes "Ulu Langat"; FS › Scale writes "Hulu Langat"); AGENTS §11 rule 6*
- **R1.6** For each attribute the settings list under a district's `state_tables`, the build shall read the state table's row for that district's state instead of the district table (D4), and record the substitution in the lineage. *§ Source facts; AGENTS §8 (lineage)*

### R2 Households and persons

- **R2.1** For every district, the population build shall generate persons whose counts by age band and sex equal the published counts, times 1,000, times the sample fraction, rounded per cell (OQ-2). *FS › Who (residents by age and sex, `population_district`; build test)*
- **R2.2** The build shall group every person into exactly one household, with at least one adult per household, following the household-size method the settings name. *FS › Synthetic microdata; D8 (the adult); OQ-3*
- **R2.3** The build shall draw each household's monthly income from a log-normal fitted per district to the published mean and median. Where the settings name the bands and the poverty line (OQ-4), it shall record the household's income band and whether it falls below the line; otherwise those two columns are null. *FS › Who (household income: "fit a log-normal curve per district from the mean and median")*
- **R2.4** The build shall give each person aged 15–64 a labour-force status, so that each district's status shares match the published ones and the state's published sex × status association (its odds ratios) is kept (D9). The labour survey and the population estimates count different totals, so counts cannot match both; the report shows the gap. It shall give each employed person a sector and an occupation drawn from the published national mixes for their sex (D9, D10). *FS › Who (jobs and labour force)*
- **R2.5** The build shall record whether each household owns a car and whether it owns a motorcycle, so that each district's shares match the source the settings name. *FS › Who (vehicle: JPJ registrations, replaced by M5a-P1 and M5a-P2); § Source facts; D11; OQ-5*
- **R2.6** Where the settings name driving-style shares with a citation (OQ-6), the build shall draw each person's style from those shares alone. Otherwise `driving_style` is null. *FS › Who (driving style); FS › Bias guard; research doc § C*
- **R2.7** The build shall give each household a home place (longitude and latitude) inside its district, by the method the settings name (OQ-7). *FS › Synthetic microdata (trips have an origin)*
- **R2.8** The build shall leave `route_familiarity` null until OQ-16 names a method. *FS › Who (route familiarity: "a labelled assumption")*
- **R2.9** `household_id` and `person_id` shall be stable strings, unique within a population version and usable in SUMO ids. The SUMO vehicle id is `person_id` + `-` + `trip_no`. *FS › Synthetic microdata; AGENTS §8*

### R3 Trips (gated)

- **R3.1** The build shall generate trips only from a trip model file that you have approved. In it, every number carries a citation or the label `assumption` with your approval date. *FS › Synthetic microdata (trip mix "a labelled assumption"); FS › Why; AGENTS §8*
- **R3.2** If no trip model is given, or the one given is unapproved or holds any `TODO(calibration)`, then the build shall write households and persons, no trips table, and the reason in its report. If a trip-model file is named but does not exist, or is invalid (design §7: not YAML, a misspelt or extra key, or a model that meets every gate rule but does not fit the model's shape), then the build shall stop instead, as it does for any missing or invalid input. The gate's rules are in design §7, the two that Ahmad decided on ticket #66 (28 Dec 2026) among them. *AGENTS §8, §9; D5*
- **R3.3** Each trip shall carry:
  - `trip_id`, `person_id`, `trip_no` and `purpose`;
  - `origin` and `destination`, as places (D6);
  - `depart_time`, in seconds since 00:00 Malaysia time on the population's day, which starts at the trip model's `day_start`: a time before `day_start` belongs to the next morning and maps past 86,400 (OQ-10);
  - `mode`, and `vehicle_class` (`passenger` or `motorcycle` from sumo.md's classes), null for a trip that uses no road vehicle of its own; such trips are kept, and M4b leaves them out of the world's demand.

  *FS › Synthetic microdata (`trips`); M2 OQ-15; sumo.md › Vehicles and personas*
- **R3.4** Income, job (labour status, sector, occupation) and age may shape trips only through a trip-model block that cites a published source; the label `assumption` is not enough for such a block. They shall never set driving style. *FS › Bias guard ("each such link needs a cited source"); AGENTS §8*

### R4 Lineage and versions

- **R4.1** Every attribute column shall carry its lineage: source table, data year and draw method (for example `hh_income_district 2024, log-normal fit`). The lineage goes in the Parquet field metadata and in the bundle's `lineage.json`, and an empty column says why it is empty. *FS › Synthetic microdata; AGENTS §8*
- **R4.2** The build shall write the bundle `inputs/population/<region>/<version>/`:
  - `households.parquet`, `persons.parquet`, and `trips.parquet` (when R3 allows);
  - `manifest.json`, with a SHA-256 for every file;
  - `lineage.json` and `checks.json`;
  - the sources, settings and trip model it used, and the polygons file's SHA-256 with the network version and extract it came from;
  - an `ATTRIBUTION.txt` naming every source and its licence, OpenStreetMap's (ODbL 1.0) for the polygons included.

  *FS › Architecture › Storage layout; AGENTS §8*
- **R4.3** If the target version already exists, then the build shall refuse to write it. *AGENTS §8 ("a change is a new version")*
- **R4.4** When the same sources, settings, seed, polygons and trip model are built twice, from the same commit, the tables shall have identical row hashes and the manifests identical bytes. *AGENTS §4 (no other randomness); D14*
- **R4.5** The repository shall carry an upload script for Ahmad that agents never run. It shall refuse a bundle whose `manifest.json` SHA-256 differs from the one given (the one in Kiro's evidence, D14), refuse an existing version, go on only after a 404, and upload the manifest last. *AGENTS §8; CLAUDE.md; M3 R8.3's pattern*

### R5 Checks (the build test)

- **R5.1 Match test.** The build shall fail when any age-by-sex cell differs from the published count (scaled and rounded) by more than the configured cell tolerance, or a district's total differs from the published total by more than the rounding bound (design §11). *FS › Who (build test); FS module table ("within tolerance"); OQ-8*
- **R5.2** The build shall compare these with the published figures and report each difference in `checks.json`:
  - the mean household size per district (against OQ-15's average, worked out from published counts);
  - income mean and median;
  - the share in relative poverty, under both of the poverty table's definitions; and in absolute poverty, where OQ-4 names the poverty line;
  - labour-force shares;
  - vehicle ownership shares.

  *FS › Who ("check it against `hh_poverty_district`")*
- **R5.3 Feasibility and diversity.** The build shall report two shares, measured on the cross-tables that are published:
  - feasibility: generated attribute combinations that the tables allow;
  - diversity: non-empty published combinations that the population contains.

  The cross-tables the build measures on are the ones generation copies, so both shares are 100% at a fraction of 1 by construction, and diversity can fall below it at smaller fractions, where rare combinations round to zero. The report says which, and lists the combinations that no table the build reads covers (for example sector × occupation). The build measures only on tables that its settings name. DOSM's four state tables of the Labour Force Survey time series (§ Source facts) are published too, and are not among them (OQ-20). *FS › Who (build test)*
- **R5.4 Bias tests.** The build shall fail if any table has an ethnicity, race, religion or name column. It shall report the association between driving style and each of income, job and age. *FS › Bias guard; FS › Pre-mortem (personas carry stereotypes); AGENTS §8; OQ-13*
- **R5.5** A failed check shall write `checks.json`, write no bundle, and exit 9 (D12). *AGENTS §9*

### R6 Running and tests

- **R6.1** The build shall run from local files, with no AWS credentials and no network access. *CLAUDE.md "No AWS from this machine"; AGENTS §10*
- **R6.2** Fetching and transcribing the source tables shall be a Kiro worker task: data collection (D3). *AGENTS §6*
- **R6.3** Unit tests shall run on the CI host, on small synthetic tables in the published tables' shapes, labelled synthetic. *AGENTS §7*
- **R6.4** An end-to-end host test shall build the synthetic region twice. It shall assert identical row hashes and manifests, the match test, the gate on trips, and that no forbidden column appears. *AGENTS §7; R3.2, R4.4, R5.4*

### R7 Cross-check against Nemotron-Personas-Malaysia (report only)

The full spec does not ask for a cross-check. This group comes from Ahmad's decision of 24 Dec 2026 (ticket #76): he found the dataset and chose to use it as a cross-check only. It is a group of its own and not part of R5: every requirement of R5 binds the build and feeds `checks.json` (R5.5), while the cross-check is no step of the build and adds nothing to `checks.json`. It must respect FS › Bias guard, and it leaves the build test of FS › Who as it is.

**The dataset**, as ticket #76 gives it. This is the one place in this spec that states its identity; `design.md` and `tasks.md` point here.
- Name: Nemotron-Personas-Malaysia, version 1.0, by YTL AI Labs and NVIDIA. Licence: CC BY 4.0.
- Address: `https://huggingface.co/datasets/nvidia/Nemotron-Personas-Malaysia`, commit `79a50e90c576493ad8fd406636a85b6696ef1979`.
- Three Parquet files:

  | File | Bytes | SHA-256 |
  | --- | --- | --- |
  | `data/train-00000-of-00003.parquet` | 99607143 | `02cdd3b66dbd5579404e80059084cb1b0eb28e352ecd11992aa5ed893a68e116` |
  | `data/train-00001-of-00003.parquet` | 99880476 | `46b975ab3d47f379be992f3754253b58e9e42de2ace64bdc4ac1cf45d08ab432` |
  | `data/train-00002-of-00003.parquet` | 99785851 | `23aa044ce7ed602a84fb4c9a4767a31966c411fb4d9061d91f691210c99cc6a6` |

- What else ticket #76 says of it, and this group relies on:
  - it holds 150,000 synthetic adults aged 20 to 95, and it is "built from DOSM statistics by a proprietary model";
  - it has the columns `sex`, `age`, `state`, `district`, `occupation` and `labour_status`;
  - its spellings differ from ours: `W. P. Kuala Lumpur`, `Ulu Langat`, and job groups in Malay;
  - it has ten MASCO groups, the armed forces included, where `wages_occupation` has nine;
  - its text columns hold ethnic groups, religion words and what look like persons' names: the ticket found them with a word search, and its figures stand there. FS › Bias guard bars all three.
- **How far this is checked.** Every statement about the dataset in this spec is ticket #76's. The ticket dates its measurements 24 Dec 2026, on Ahmad's laptop. No job of the AIOps loop has opened the dataset. This spec states no other value, spelling or address of it: the first run on the files lists what the name maps need (design §15).
- **The ticket's figures are leads.** The shares and counts that ticket #76 measured in the dataset are not repeated in this spec. They stand in ticket #76 (R7.10).

The requirements:

- **R7.1** The repository shall carry a cross-check, apart from the population build, that compares one built population version (the Klang Valley's, after task 13) with the dataset on two figures and no other:
  - the job mix: of the employed persons, the share in each job group;
  - employment by age: of the persons in each age group, the share who are employed.

  *Ahmad, 24 Dec 2026 (ticket #76); D16–D18*
- **R7.2 Hashes first.** If one of the three files is missing, or its size in bytes or its SHA-256 differs from the values above, then the cross-check shall stop before a Parquet reader opens any of the three, exit non-zero and write no report. *Ticket #76 (acceptance criteria: the SHA-256 values "are checked before any row is read"); R1.2's form; AGENTS §9*
- **R7.3 Columns.** The cross-check shall read the six columns `sex`, `age`, `state`, `district`, `occupation` and `labour_status` of the dataset, by name, and shall read or load no other column of it: the dataset's text columns are never read. If a file lacks one of the six, then the cross-check shall stop and name the file and the column. One thing cannot be avoided: opening a Parquet file reads its footer, which names every column and may hold a smallest and a largest value for each column chunk, the text columns included. The cross-check shall take from the footer only the six columns' names and types and the row counts, and shall print and keep nothing else of it (design §15). *Ticket #76 (limit "Columns"); FS › Bias guard; AGENTS §8*
- **R7.4 Not in the repository.** No file of the dataset shall be committed. The dataset shall not be an entry in `scenarios/population/sources.yaml`, and `simkit pop build` shall never read it. *Ticket #76 (limit "Not in the repository"); R1.1*
- **R7.5 Report only.** The cross-check shall set no threshold and give no pass or fail, and its exit code shall not depend on a difference between the two sides. It shall write or change no file of a population version (R4.3), and `checks.json` shall gain nothing from it. *Ticket #76 (limit "Report only"); R4.3; R5.5*
- **R7.6 Comparable rows only.** Both figures shall count only persons aged 20 to 64 in the districts of the population's region (the Klang Valley's eight), on both sides: on ours, `age_band` from `20-24` to `60-64`; on the dataset's, `age` from 20 to 64. The reason is the ticket's: the dataset has nobody under 20, and M5a gives everyone outside 15 to 64 `not_working_age`. *Ticket #76 (limit "Comparable rows only"); design §6, "Tables"*
- **R7.7 Names.** The cross-check shall match the dataset's spellings to ours through committed name maps, never by fuzzy matching. If a value that a map must cover (design §15) has no entry in it, then the cross-check shall stop and name the value. The maps shall say what happens to the armed forces, a group that our nine job groups lack (D19). *Ticket #76 (limit "Names"); R1.4's and R1.5's form; AGENTS §11 rule 6; D20*
- **R7.8 The report's text.** The report shall say that the dataset is derived from DOSM statistics. It shall credit the dataset "as CC BY 4.0 asks" (ticket #76's words): with its name, YTL AI Labs and NVIDIA, its URL and commit, and the licence by name (D21). It shall say in plain words that agreement with the dataset is not independent proof that our population is right, and that a difference is a reason to look at DOSM's own table, not a fault in our population. It shall print each side's row counts beside every share. *Ticket #76 ("Why", and its acceptance criteria); D21*
- **R7.9 Running and tests.** The comparison shall run from local files, with no network access and no AWS credentials. Its unit tests shall run on the CI host, on small tables in both sides' shapes that are invented and labelled so, and shall need no file of the dataset. Downloading the dataset and running the cross-check on it shall be Kiro worker tasks (D23). *R6.1's, R6.2's and R6.3's form; AGENTS §6, §7*
- **R7.10 Leads, not sources.** No figure that the cross-check prints, and none that ticket #76 gives, shall enter M5a's settings, sources or trip model. In the ticket's words: "These figures are leads, not sources. None of them may enter M5a's settings, sources or trip model." *Ticket #76; AGENTS §8*

## Decisions (please confirm)

| # | Decision | Why |
| --- | --- | --- |
| D1 | **The generator lives in simkit** (`sim/simkit/pop/`), as `simkit pop …`, in pure Python and pyarrow, with no new dependency. | The project's one Python package, CI coverage, M2's RNG and time base. It needs no SUMO, so it also runs on the host. |
| D2 | **Persons are counted from the published cells**: `population_district`'s `overall` ethnicity rows for male and female, each 5-year age band, × 1,000 × the sample fraction, rounded half up per cell. | The table is in thousands with one decimal. Counting from the cells makes the match test exact up to rounding, with no fitting. |
| D3 | **Sources are fetched by Kiro and committed.** One worker task downloads the OpenDOSM and data.gov.my files. It transcribes the report tables to CSV with page references, and commits the figures only, not the reports' pages (Ahmad, 24 Dec 2026: design §4). Claude Code reviews the transcription against the source, then commits the files under `scenarios/population/sources/`, pinned by SHA-256, with LF endings kept by `scenarios/population/.gitattributes`. The raw population table, `population_district.parquet`, is committed as published, with its `ethnicity` column, and the reader keeps dropping that column on import (OQ-17, answered by Ahmad on 9 Dec 2026, ticket #42). | AGENTS §6: data collection is Kiro's. The files are small, the Parquet tables are CC BY 4.0, and committing them makes every build reproducible offline. |
| D4 | **Federal territories use state tables** where the district table lacks them: `lfs_state_sex` for labour, and `hh_income_state` and `hh_poverty_state` for 2024. The substitution is in the lineage. | § Source facts: the district tables have no Kuala Lumpur or Putrajaya rows for these. For a federal territory, the state is the district. |
| D5 | **Trips are gated** on a trip model you approve (R3). | No published source gives trip rates, purposes, timing or destinations. |
| D6 | **Trip ends are places** (longitude, latitude, district), not network edges. M4b places them on the network it runs. | The population then belongs to no network version. A new network version (M3 OQ-17) does not force a new population. |
| D7 | **A synthetic region proves the build**: two districts and small tables in the published shapes, all invented and labelled, with its own polygons. | M5a can be built and tested before M3 merges and before Kiro fetches anything. |
| D8 | **Household sizes**: each district's households are sized by a zero-truncated Poisson whose mean is the district's average household size (OQ-15). Each household is seeded with one person aged 20 or over, then filled at random from the district's remaining persons. A labelled assumption. | No published table gives the size distribution, only averages. The Poisson needs only the mean. The age-20 floor comes from the 5-year bands: the 15–19 band mixes minors and adults. |
| D9 | **Labour-force status by sex.** For each district, a sex × status table is fitted by iterative proportional fitting: its seed is the state's published sex × status split (`lfs_state_sex`), and its margins are the district's status shares (`lfs_district`) and the generated persons aged 15–64 by sex. Statuses are then assigned at random within each sex, with no age dependence. A labelled assumption. | `lfs_district` has no sex or age split; the state table has the sex split. Treating the sexes alike would skew the sex mix of the employed, and with it the sector and occupation draws, which are by sex. |
| D10 | **Sector and occupation** are drawn independently for each employed person, from the national mixes for their sex (`employment_sector`, `wages_occupation`). A labelled assumption. | Both tables are national only. No published table that crosses them was found: none was seen on DOSM's time-series page on 24 Dec 2026, the annual Labour Force Survey report was not read, and Ahmad closed the search on 31 Dec 2026 (ticket #42). So the cost of independence cannot be measured. That page has state tables of employed persons by occupation and by industry (Tables 11 and 12, § Source facts); they are not used here (OQ-20). `wages_occupation` covers citizen employees only; applying it to every employed person is part of the assumption, and the lineage says so. |
| D11 | **Vehicles** are two flags per household, `owns_car` and `owns_motorcycle`, drawn to match the district shares in the *Basic Amenities Survey Report 2024*, Table 3.8. JPJ registrations are not used. | The report gives ownership by district. JPJ counts new registrations by office state, not what households own. FS's `vehicles` column becomes these two flags (M5a-P1). |
| D12 | **Exit 9** for failed population checks. | 7 is M4's deadline, and 8 is M3's network checks (proposed in M3's spec revision). |
| D13 | **Version names** are `<region code>-<data year>-v<N>`, for example `klv-2024-v1`, with the region code in the settings. | The form FS (How a study runs) and M2's examples already use. |
| D14 | **Kiro runs the real build; Ahmad rebuilds it to upload**, as M3 D9 does for networks. Kiro builds the Klang Valley population twice and reports `checks.json`, the manifest and its SHA-256. Ahmad rebuilds from the same commit, and the upload script refuses unless his manifest's SHA-256 matches. | AGENTS §6: runs on real data are Kiro's. The manifest carries row hashes and file hashes and no timestamps or paths (R4.4). An image built from the same commit has the same pinned base and hash-pinned packages (the same pyarrow and zstd), so equal inputs give equal files; arch and CPU flags are recorded to diagnose a mismatch. |
| D15 | **Independence assumptions**, each labelled in the lineage: income does not depend on household size, composition or members' labour status; vehicle ownership does not depend on income or size; car and motorcycle ownership are independent; labour status does not depend on the household or on age within 15–64 (so 15–19-year-olds get prime-age rates). | No published table crosses these, with one exception found since: for labour status and age, DOSM's time-series page has state tables of the labour force and of employed persons by age group (Tables 4 and 9, § Source facts; seen on 24 Dec 2026). They are not used here, and whether they should be is OQ-20. Each assumption is a place where the population is less realistic than it looks, and the report says so. |
| D16 | **The cross-check is a tool beside the generator, not part of it** (R7): `sim/tools/pop_crosscheck.py`, with a settings file of its own, `sim/tools/pop_crosscheck.yaml`, which holds the dataset's identity and pins and the name maps. It runs with the image's Python on the mounted repository. It is no `simkit` command, and no file of it lies under `sim/simkit/`. | Outside the `simkit` package the build cannot import it (R7.4). `code_sha256` hashes every `*.py` file of `simkit/pop` (design §9), so a file there would change every later manifest though it shapes nothing in a bundle (R7.5). `sim/tools/` already holds scripts that check what simkit wrote, such as `check_bundles.py`. The other way: a `simkit pop cross-check` command in `sim/simkit/pop/`, D1's home. |
| D17 | **Age groups compared**: our nine five-year bands from `20-24` to `60-64`, and one line for all nine together. | The bands are our table's own grain (design §6, "Tables"). Nothing is merged on our side, and every line prints its counts, so a reader can add bands. The other way: unions of bands, as the table in ticket #76 has them. |
| D18 | **Each figure is printed for both sexes together, for women and for men.** | The ticket lists `sex` among the six columns, and both assumptions the cross-check points at work by sex: D10 draws a job from the mix for the person's sex, and D9 assigns status within each sex. It adds no third figure. The other way: both sexes together only; `sex` would then not be read. |
| D19 | **The armed forces are left out of the job mix on the dataset's side, and counted.** The `occupation` map sends that group to `armed_forces`. Those rows are in neither the numerator nor the denominator of the job mix, and the report prints how many they are. In employment by age they count like any other row, by their `labour_status`. | Our `job` has nine groups and no armed forces, because `wages_occupation` has none. Left in the denominator, a group that cannot occur on our side would lower each of the dataset's nine shares. The other way: keep it as a tenth line, with our side empty. |
| D20 | **Name maps: one committed file, filled from a listing of the dataset's own values.** `sim/tools/pop_crosscheck.yaml` holds four maps: `sex` (to `female` or `male`); `places` (each pair of `state` and `district` to one of our district names as the settings write them, or to `outside`); `labour_status` (to `employed` or `not_employed`); `occupation` (to one of our nine job groups, to `armed_forces`, or to `no_group` for a value that names no job group). Rows that map to `no_group` leave the job mix as the armed forces do (D19), and are counted. Values are compared exactly: no case folding, no trimming, no fuzzy matching. A value that a map must cover (design §15) and does not hold stops `check-maps` and `compare`, and is named with its row count (R1.4's form). Task 17 lists every value. Whoever builds task 18 fills the maps, copying each value from that listing and from nowhere else. A reviewer who did not fill them checks each entry against the listing before the pull request opens (AGENTS §6 item 6). A value whose place its own words do not settle is put to Ahmad (AGENTS §11 rule 6). | R1.5's form. The ticket gives three spellings only, and nobody in the AIOps loop has seen the others. Labour status has two targets because the figure asks only whether a person is employed, so nobody has to decide which of the dataset's values means unemployed and which outside the labour force. The other way: the worker fills the maps in the task that lists the values. But a worker task decides nothing (AGENTS §6), and placing a status or a job group named in Malay is a reading. |
| D21 | **The report is two files with the same numbers**, `crosscheck.json` and `crosscheck.md`. Every share stands with its numerator and denominator, on both sides. A share is a percentage with one decimal, rounded half up from the two counts in `Decimal`, as D2 rounds; with a denominator of 0 no share is printed. There is no column of differences and no verdict. There is no timestamp and no path of the host, so two runs on the same inputs write the same bytes. The credit holds the dataset's name, YTL AI Labs and NVIDIA, its URL and commit, and the licence by name. | Ahmad reads the Markdown in the pull request; the JSON lets two runs be compared. The other ways: one file; or a column of differences in percentage points, which would read as a verdict, and a reader can subtract. Please confirm the credit's content too: it is this spec's reading of the ticket's "as CC BY 4.0 asks", and no job of the AIOps loop can open the licence's text. |
| D22 | **Exit codes are the ones design §13 has**: 0 when the step did its work, whatever the two sides show; 2 for invalid input; 3 for a missing file; 6 when the report cannot be written. There is no new code, and 9 (D12) is not used, because no check can fail. | One meaning per code across simkit and its tools. The other way: a code of its own for a dataset file that is not the pinned one. |
| D23 | **Kiro downloads the dataset and runs the cross-check; the files stay outside the repository.** Two worker tasks do it (17 and 19). The three files are kept in `$HOME/nemotron-personas-malaysia/` on the host that runs the tasks, under the paths ticket #76 gives (`data/train-0000N-of-00003.parquet`). The worker issue names each file's address: ticket #76 gives the dataset's page and commit, not an address for each file, and this spec states none. If the issue's author cannot take the addresses from that page at that commit, the question goes to Ahmad. Whatever the address, the sizes and hashes of R7 decide whether a file is the dataset's. The listing and the report are committed; a file of the dataset never is. | AGENTS §6: data collection and runs are Kiro's. The other way: Ahmad runs it on his laptop, where ticket #76 says the dataset was read. |

## Open questions

| # | Question | Until answered |
| --- | --- | --- |
| OQ-1 | **Data year.** Which year should the population represent? Population estimates run to 2026; income, poverty and vehicle ownership are 2024; district labour runs to 2024; household size is Census 2020 (OQ-15). | 2024 for every table that has it; household size from Census 2020 (OQ-15). Each table's year is in the lineage. |
| OQ-2 | **Sample fraction.** The full Klang Valley is about 9 million persons. Build all of them, or a fraction (for example to measure a world's run time first)? | 1.0, the full population. The fraction is a setting, recorded in the manifest. |
| OQ-3 | **Households.** Accept D8's zero-truncated Poisson on the census average, or supply a published size distribution (Census 2020 tables may have one that was not found online)? Accept its other parts: the head-age floor of 20 (unsourced; set by the 5-year bands), random composition, and dividing all persons, though the average covers housing units only and the population counts people in institutions and workers' quarters too (so households come out slightly too many: on the census's own counts of all households, 1.1% over the eight districts together, and at most 4.1%, in Kuala Lumpur; against households in housing units alone, 3.9%, and at most 8.4%, in Sepang)? | D8, labelled an assumption. |
| OQ-4 | **Income bands and the poverty line.** Which bands (DOSM's B40/M40/T20, with which thresholds)? DOSM sets the poverty line income per household (by size, composition and location); which published line, or which average per state, from which report? The poverty table defines relative poverty two ways: half the national median, or half the district median. | `income_band` and `below_poverty_line` are null. Income itself is generated. The poverty comparison in R5.2 reports "not evaluated". |
| OQ-5 | **Vehicles.** Accept D11: Amenities 2024 shares, with no counts per household? Use JPJ registrations for anything, such as the fuel or body-type mix? | D11; JPJ not used. |
| OQ-6 | **Driving-style shares.** Karjanto et al. (2017) found four styles and Nasaruddin et al. (2024) five; neither abstract gives shares. Can you check Nasaruddin's full text through APU? Or should another source set the shares? | `driving_style` is null. M5b must handle a null style. |
| OQ-7 | **Home places.** Where in a district do households live? (a) uniformly inside the district polygon; (b) along residential roads of a network version, by length; (c) weighted by OSM buildings or land use. | (a), labelled. It needs only the polygon, but it puts homes in forests and lakes. Choose before the trip model, since homes are trip origins. |
| OQ-8 | **Match tolerance.** Counting from cells makes each cell exact up to rounding. Is 0 persons per cell right? DOSM rounds every value, its district total included, to 100 people, so the sum of a district's cells can drift from its published total. Is the rounding bound of design §11 the right tolerance for the total? | 0 per cell; the rounding bound for the total. |
| OQ-9 | **The trip model.** Who makes trips: drivers and riders only, or every person? Who may drive (a licensing-age rule, with its citation)? How many trips per day by age and labour status? Which purposes, in what shares? Which mode or vehicle class: a share of car, motorcycle and other per household? Taxi and e-hailing trips: their own vehicles in the world, or left out (a no-vehicle trip is left out of demand)? No Klang Valley survey with these numbers was found online. JICA's reports are scanned images. | No trips. The build's report gives the reasons: `no trip model given` when none is named; for the template, among them, `approval missing: approval.by and approval.date must be set` and a `TODO(calibration) at …` reason for each value still to be set. |
| OQ-10 | **Departure times.** A time profile for each purpose and day type, and the day's start (`day_start`): the time from which the population's day runs, so that a trip at 01:00 is late tonight or early tomorrow. | Part of OQ-9. |
| OQ-11 | **Destinations.** No place-of-work or origin–destination table exists. How are work and other destinations chosen (same district, a distance rule, employment weights)? | Part of OQ-9. |
| OQ-12 | **Non-citizens.** The `overall` rows include them, and the population has no citizenship attribute. But income, vehicle ownership and occupation come from citizen-only surveys, so citizen distributions are applied to non-citizen households and workers, who in Kuala Lumpur and Selangor are mostly in elementary, construction and manufacturing work. Accept that, or split non-citizens out (the population table has `other_noncitizen` rows; using them needs a rule, because the ethnicity column is dropped at import)? | Included, with no citizenship attribute; the lineage of income, vehicles and job says the source covers citizens only. |
| OQ-13 | **Bias-test thresholds.** At what association between style and income, job or age should the build fail, not just report? | Report only. Styles are drawn with no input from those attributes, so a strong association would show a bug. |
| OQ-14 | **Putrajaya's labour figures.** Closed: `lfs_state_sex` has `W.P. Putrajaya` rows, 2011–2025, by sex (2024: labour force 60.2k, employed 59.6k, outside 16.2k). | — |
| OQ-15 | **Household-size source.** First asked as DOSM's Kawasanku dashboard or the Census 2020 *Key Findings: Administrative District* release. The release is only on DOSM's eStatistik portal, and Ahmad could not get it (24 Dec 2026). Asked again as Kawasanku or DOSM's *Special Report: Living Quarters Malaysia*. | Answered: the Living Quarters report. Ahmad, 24 Dec 2026, in chat: "Yes, use them", to "Use the Living Quarters counts for household size?". Each district's average is its 2020 population in housing units ÷ its households in housing units, from Table 3. Why it was recommended: rounded to one decimal, it equals the average private household size DOSM published from the census for Selangor, Kuala Lumpur and Putrajaya; Kawasanku gives 3.5 for Kuala Lumpur against the published 3.3. It is not DOSM's own figure everywhere: it equals the published average in 9 of 16 states (Kawasanku: 4), and differs by at most 0.2. |
| OQ-16 | **Route familiarity.** FS lists it under who the people are, as a labelled assumption with no source. Build it in M5a (by what rule), or leave it to M5b? | `route_familiarity` is null. |
| OQ-17 | **Raw sources in the repository.** `population_district`, as published, has an `ethnicity` column. Committing it as is keeps its published SHA-256 provable, but FS's done-when says "no ethnicity field anywhere". Commit it as published (the done-when then covers the population tables and the bundle), keep it out of the repository (each build fetches and pins it), or commit a copy with the column removed (its hash then proves only our copy)? | Answered: commit it as published, with its `ethnicity` column. That is the first of the question's three options, which Ahmad's answer calls "A". Ahmad, 9 Dec 2026, 01:44 UTC, ticket #42. Why, in his words: "its published SHA-256 stays provable. It is DOSM's published table of district totals, not records about people." What the rule covers, in his words: "'no ethnicity field anywhere' applies to the population tables we generate and to the bundle, not to the raw sources. The reader keeps dropping the column on import, as it does on `main`." Task 11 runs as written; tasks 12 to 14 can follow. (Task 13 now also waits for task 15, added on 10 Dec 2026: `tasks.md`.) |
| OQ-18 | **Sector source.** The national 2024 mix (`employment_sector`) gives Klang Valley men about 12% agricultural jobs. The state table *Employed persons by industry and state* (archive.data.gov.my, to 2021, older and finer) would fit the region better. Which one? A published occupation × industry table, which would remove D10's independence, was not found: none was seen on DOSM's time-series page on 24 Dec 2026, the annual Labour Force Survey report was not read, and Ahmad closed the search on 31 Dec 2026 (ticket #42). That page has a state table of employed persons by industry (Table 12, § Source facts); whether M5a uses it is OQ-20. | National 2024 (`employment_sector`). |
| OQ-19 | **Purpose and trip count by age, sex or labour status.** FS's bias guard lets income, job and age set vehicle, pay model and trip timing, with a cited source. A trip model keyed on age, sex or labour status also sets trip count and purpose, and purpose feeds M5b's urgency, which shifts SUMO parameters: an indirect path from job or age to driving behaviour. Allow it (with a citation), or forbid it? | Allowed only with a citation to a published source (R3.4); the question goes to M5b too. |
| OQ-20 | **DOSM's state labour tables.** The search of 24 Dec 2026 found four tables on DOSM's time-series page (§ Source facts), and Ahmad closed the search with them on 31 Dec 2026 (ticket #42). His decision names no use of them. Does M5a use one or more of them, and in place of what? (a) Table 4, Labour force by age group, and Table 9, Employed persons by age group: in place of the assumption that labour status does not depend on age within 15–64 (D9, D15). (b) Table 11, Employed persons by occupation: in place of the national occupation mix (D10). (c) Table 12, Employed persons by industry: in place of the national sector mix (OQ-18's default). One point is open with all four: the files opened state no reuse terms of their own; do DOSM's site terms cover them (`docs/60-evidence/kiro-42.md`, "Reuse terms, for Ahmad")? | None is used and none is committed. Generation stays as D9, D10, D15 and OQ-18's default have it. |

## Proposed changes to the full spec or rules

- **M5a-P1:** FS › Synthetic microdata, `households`: replace `vehicles` with `owns_car` and `owns_motorcycle`, from the *Basic Amenities Survey Report 2024*. No published table gives vehicles per household.
- **M5a-P2:** FS › Who, sources table:
  - vehicle row: the Amenities report replaces JPJ registrations, which count new vehicles by office state;
  - Kuala Lumpur and Putrajaya use state tables where the district tables lack them;
  - household size comes from the census's published household and population counts by district.
- **M5a-P3:** FS › Who, driving style: Karjanto et al. (2017) found four styles and Nasaruddin et al. (2024) five. FS lists five; name Nasaruddin et al. (2024) as the source of the five.
- **M5a-P4:** AGENTS §5, project structure: add `scenarios/population/`, which holds the settings, sources and trip model.
- **M5a-P5:** FS › Bias guard: say whether income, job and age may set trip count and purpose, as well as vehicle, pay model and timing (OQ-19). Purpose feeds M5b's urgency, so the answer binds M5b too.
- **M5a-P6:** the full spec does not know the cross-check of R7. FS › Who names only the build test. Proposed:
  - in FS › Who, after the build test: "A public synthetic dataset may be used to cross-check a finished population. Such a cross-check is report only, and the dataset is never a source (Ahmad, 24 Dec 2026, ticket #76)."
  - in FS › Bias guard: "A cross-check against an outside dataset reads only the columns it names, never the dataset's text columns."
