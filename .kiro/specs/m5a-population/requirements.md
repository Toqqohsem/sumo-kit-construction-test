# M5a Population generator: requirements

Stage 30 (scoped spec). Written from:
- the approved full spec (doc rev 113, 3 Dec 2026);
- `AGENTS.md` and `.kiro/steering/sumo.md`;
- the research doc the full spec cites (*Driver personas: research sources*, 3 Dec 2026);
- M2's and M4's merged code;
- a check of the live OpenDOSM, data.gov.my and DOSM pages on 7 Dec 2026 (§ Source facts).

Revised on 24 Dec 2026 (ticket #42): OQ-15 is answered with a new household-size source, and § Source facts, R5.2, D3, D8, OQ-1, OQ-3 and M5a-P2 follow it. The revision note in `design.md` lists every change.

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

## Source facts (checked 7 Dec 2026)

Licence of every OpenDOSM and data.gov.my table: CC BY 4.0.

| Table | Grain and years | What matters here |
| --- | --- | --- |
| `population_district` | district × sex × 5-year age band (0–4 … 85+) × ethnicity; 2020 (adjusted Census) and 2021–2026 (estimates) | Counts in thousands, one decimal (steps of 100 people). Has an `ethnicity` column; its `overall` rows include non-citizens. Kuala Lumpur and Putrajaya are `W.P. Kuala Lumpur` and `W.P. Putrajaya`. DOSM writes `Ulu Langat`. |
| `lfs_district` | district, totals only (no sex or age); 2018–2024 | No Kuala Lumpur or Putrajaya rows. Writes `Hulu Langat` up to 2020 and `Ulu Langat` from 2021. Its working-age base (labour force plus outside) is the survey's own, not `population_district`'s 15–64 count. |
| `lfs_state_sex` | state × sex; 1982–2025 (Putrajaya 2011–2025) | Has `W.P. Kuala Lumpur` and `W.P. Putrajaya` rows, and the sex split the district table lacks (Selangor 2024 participation: men 84.3%, women 70.3%). |
| `employment_sector` | national × sex; 3 sectors (agriculture, industry, services); 2001–2025 | National only, in percent (`proportion`); shares may not sum to 100 because of rounding. Applied to the Klang Valley, the national mix gives about 12% of men agricultural jobs. A state table, *Employed persons by industry and state* (archive.data.gov.my, CSV, 1982–2021), exists as an alternative (OQ-18). |
| `wages_occupation` | national × sex; 9 MASCO groups; employees aged 15–64, citizens; 2010–2025 | National only; citizen employees only, self-employed excluded. |
| `hh_income_district` | district mean and median monthly household income; 2019, 2022, 2024 | Citizen households only. 2024 has no Kuala Lumpur or Putrajaya rows; `hh_income_state` 2024 has them (mean stored as an integer, median as a float). |
| `hh_poverty_district` | district absolute and relative poverty (% of households); 2019, 2022, 2024 | Same 2024 gap; `hh_poverty_state` fills it. Its relative-poverty definition is stated two ways (OQ-4). A first calculation (review, 7 Dec) puts the log-normal's share below half the national median at 8.6% for Sepang against a published 1.1%, and 2.9% for Ulu Langat against 0.3%: the two-number fit misfits some districts' lower tail. |
| JPJ `registration_transactions_*` | new registrations by type, make, fuel and JPJ office state; 2000–2026 | Flows of new vehicles, by the registering office's state: not ownership. |
| DOSM *Basic Amenities Survey Report 2024*, Table 3.8 (PDF, Excel) | % of households owning a car, and a motorcycle, by district | Read by task 11 on 24 Dec 2026. Citizen households only: the report's notes say so. Percentages only, no counts per household. "Owning" is read here as owning at least one: no definition was found in the report. |
| Average household size, Census 2020 (read on 24 Dec 2026) | by district: (a) DOSM *Special Report: Living Quarters Malaysia*, Table 3: households and population by type of living quarters; (b) DOSM's Kawasanku dashboard, labelled MyCensus 2020; (c) *Key Findings: Administrative District*, only on DOSM's eStatistik portal, not obtained | No size distribution. (a) prints counts, so the average is population ÷ households. (b) equals (a)'s totals, which include collective living quarters such as hostels, in all 158 districts compared. (a)'s housing-unit rows leave those out. |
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
- **R3.2** If no trip model is given, or the one given is unapproved or holds any `TODO(calibration)`, then the build shall write households and persons, no trips table, and the reason in its report. If a trip-model file is named but does not exist, or is invalid (design §7: not YAML, a misspelt or extra key, or a model that meets every gate rule but does not fit the model's shape), then the build shall stop instead, as it does for any missing or invalid input. *AGENTS §8, §9; D5*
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

  The only published cross-tables are the ones generation copies, so both shares are 100% at a fraction of 1 by construction, and diversity can fall below it at smaller fractions, where rare combinations round to zero. The report says which, and lists the combinations no table covers (for example sector × occupation). *FS › Who (build test)*
- **R5.4 Bias tests.** The build shall fail if any table has an ethnicity, race, religion or name column. It shall report the association between driving style and each of income, job and age. *FS › Bias guard; FS › Pre-mortem (personas carry stereotypes); AGENTS §8; OQ-13*
- **R5.5** A failed check shall write `checks.json`, write no bundle, and exit 9 (D12). *AGENTS §9*

### R6 Running and tests

- **R6.1** The build shall run from local files, with no AWS credentials and no network access. *CLAUDE.md "No AWS from this machine"; AGENTS §10*
- **R6.2** Fetching and transcribing the source tables shall be a Kiro worker task: data collection (D3). *AGENTS §6*
- **R6.3** Unit tests shall run on the CI host, on small synthetic tables in the published tables' shapes, labelled synthetic. *AGENTS §7*
- **R6.4** An end-to-end host test shall build the synthetic region twice. It shall assert identical row hashes and manifests, the match test, the gate on trips, and that no forbidden column appears. *AGENTS §7; R3.2, R4.4, R5.4*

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
| D10 | **Sector and occupation** are drawn independently for each employed person, from the national mixes for their sex (`employment_sector`, `wages_occupation`). A labelled assumption. | Both tables are national only, and no published table crosses them, so the cost of independence cannot be measured. `wages_occupation` covers citizen employees only; applying it to every employed person is part of the assumption, and the lineage says so. |
| D11 | **Vehicles** are two flags per household, `owns_car` and `owns_motorcycle`, drawn to match the district shares in the *Basic Amenities Survey Report 2024*, Table 3.8. JPJ registrations are not used. | The report gives ownership by district. JPJ counts new registrations by office state, not what households own. FS's `vehicles` column becomes these two flags (M5a-P1). |
| D12 | **Exit 9** for failed population checks. | 7 is M4's deadline, and 8 is M3's network checks (proposed in M3's spec revision). |
| D13 | **Version names** are `<region code>-<data year>-v<N>`, for example `klv-2024-v1`, with the region code in the settings. | The form FS (How a study runs) and M2's examples already use. |
| D14 | **Kiro runs the real build; Ahmad rebuilds it to upload**, as M3 D9 does for networks. Kiro builds the Klang Valley population twice and reports `checks.json`, the manifest and its SHA-256. Ahmad rebuilds from the same commit, and the upload script refuses unless his manifest's SHA-256 matches. | AGENTS §6: runs on real data are Kiro's. The manifest carries row hashes and file hashes and no timestamps or paths (R4.4). An image built from the same commit has the same pinned base and hash-pinned packages (the same pyarrow and zstd), so equal inputs give equal files; arch and CPU flags are recorded to diagnose a mismatch. |
| D15 | **Independence assumptions**, each labelled in the lineage: income does not depend on household size, composition or members' labour status; vehicle ownership does not depend on income or size; car and motorcycle ownership are independent; labour status does not depend on the household or on age within 15–64 (so 15–19-year-olds get prime-age rates). | No published table crosses these. Each is a place where the population is less realistic than it looks, and the report says so. |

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
| OQ-9 | **The trip model.** Who makes trips: drivers and riders only, or every person? Who may drive (a licensing-age rule, with its citation)? How many trips per day by age and labour status? Which purposes, in what shares? Which mode or vehicle class: a share of car, motorcycle and other per household? Taxi and e-hailing trips: their own vehicles in the world, or left out (a no-vehicle trip is left out of demand)? No Klang Valley survey with these numbers was found online. JICA's reports are scanned images. | No trips. The build reports "trip model not approved". |
| OQ-10 | **Departure times.** A time profile for each purpose and day type, and the day's start (`day_start`): the time from which the population's day runs, so that a trip at 01:00 is late tonight or early tomorrow. | Part of OQ-9. |
| OQ-11 | **Destinations.** No place-of-work or origin–destination table exists. How are work and other destinations chosen (same district, a distance rule, employment weights)? | Part of OQ-9. |
| OQ-12 | **Non-citizens.** The `overall` rows include them, and the population has no citizenship attribute. But income, vehicle ownership and occupation come from citizen-only surveys, so citizen distributions are applied to non-citizen households and workers, who in Kuala Lumpur and Selangor are mostly in elementary, construction and manufacturing work. Accept that, or split non-citizens out (the population table has `other_noncitizen` rows; using them needs a rule, because the ethnicity column is dropped at import)? | Included, with no citizenship attribute; the lineage of income, vehicles and job says the source covers citizens only. |
| OQ-13 | **Bias-test thresholds.** At what association between style and income, job or age should the build fail, not just report? | Report only. Styles are drawn with no input from those attributes, so a strong association would show a bug. |
| OQ-14 | **Putrajaya's labour figures.** Closed: `lfs_state_sex` has `W.P. Putrajaya` rows, 2011–2025, by sex (2024: labour force 60.2k, employed 59.6k, outside 16.2k). | — |
| OQ-15 | **Household-size source.** First asked as DOSM's Kawasanku dashboard or the Census 2020 *Key Findings: Administrative District* release. The release is only on DOSM's eStatistik portal, and Ahmad could not get it (24 Dec 2026). Asked again as Kawasanku or DOSM's *Special Report: Living Quarters Malaysia*. | Answered: the Living Quarters report. Ahmad, 24 Dec 2026, in chat: "Yes, use them", to "Use the Living Quarters counts for household size?". Each district's average is its 2020 population in housing units ÷ its households in housing units, from Table 3. Why it was recommended: rounded to one decimal, it equals the average private household size DOSM published from the census for Selangor, Kuala Lumpur and Putrajaya; Kawasanku gives 3.5 for Kuala Lumpur against the published 3.3. It is not DOSM's own figure everywhere: it equals the published average in 9 of 16 states (Kawasanku: 4), and differs by at most 0.2. |
| OQ-16 | **Route familiarity.** FS lists it under who the people are, as a labelled assumption with no source. Build it in M5a (by what rule), or leave it to M5b? | `route_familiarity` is null. |
| OQ-17 | **Raw sources in the repository.** `population_district`, as published, has an `ethnicity` column. Committing it as is keeps its published SHA-256 provable, but FS's done-when says "no ethnicity field anywhere". Commit it as published (the done-when then covers the population tables and the bundle), keep it out of the repository (each build fetches and pins it), or commit a copy with the column removed (its hash then proves only our copy)? | Answered: commit it as published, with its `ethnicity` column. That is the first of the question's three options, which Ahmad's answer calls "A". Ahmad, 9 Dec 2026, 01:44 UTC, ticket #42. Why, in his words: "its published SHA-256 stays provable. It is DOSM's published table of district totals, not records about people." What the rule covers, in his words: "'no ethnicity field anywhere' applies to the population tables we generate and to the bundle, not to the raw sources. The reader keeps dropping the column on import, as it does on `main`." Task 11 runs as written; tasks 12 to 14 can follow. (Task 13 now also waits for task 15, added on 10 Dec 2026: `tasks.md`.) |
| OQ-18 | **Sector source.** The national 2024 mix (`employment_sector`) gives Klang Valley men about 12% agricultural jobs. The state table *Employed persons by industry and state* (archive.data.gov.my, to 2021, older and finer) would fit the region better. Which one? A published occupation × industry table, which would remove D10's independence, was not found; the Kiro task looks for one. | National 2024 (`employment_sector`). |
| OQ-19 | **Purpose and trip count by age, sex or labour status.** FS's bias guard lets income, job and age set vehicle, pay model and trip timing, with a cited source. A trip model keyed on age, sex or labour status also sets trip count and purpose, and purpose feeds M5b's urgency, which shifts SUMO parameters: an indirect path from job or age to driving behaviour. Allow it (with a citation), or forbid it? | Allowed only with a citation to a published source (R3.4); the question goes to M5b too. |

## Proposed changes to the full spec or rules

- **M5a-P1:** FS › Synthetic microdata, `households`: replace `vehicles` with `owns_car` and `owns_motorcycle`, from the *Basic Amenities Survey Report 2024*. No published table gives vehicles per household.
- **M5a-P2:** FS › Who, sources table:
  - vehicle row: the Amenities report replaces JPJ registrations, which count new vehicles by office state;
  - Kuala Lumpur and Putrajaya use state tables where the district tables lack them;
  - household size comes from the census's published household and population counts by district.
- **M5a-P3:** FS › Who, driving style: Karjanto et al. (2017) found four styles and Nasaruddin et al. (2024) five. FS lists five; name Nasaruddin et al. (2024) as the source of the five.
- **M5a-P4:** AGENTS §5, project structure: add `scenarios/population/`, which holds the settings, sources and trip model.
- **M5a-P5:** FS › Bias guard: say whether income, job and age may set trip count and purpose, as well as vehicle, pay model and timing (OQ-19). Purpose feeds M5b's urgency, so the answer binds M5b too.
