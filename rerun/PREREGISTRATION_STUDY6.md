# Preregistration, study 6: do era prompts shift the model the way age groups differ?

Written 2026-11-23, **before any age crosstab beyond one item was read and before any study-6 scoring.** (While
checking feasibility, the parent session read one item's age breakdown: "Looney Toons" 45/53/64/61% across
18–29/30–44/45–64/65+. That item is included by rule like every other.)

## Hypothesis (Bryan, 2026-11-23)
False memories are bound to the period in which they formed ("what was going on in the world at the same time").
If a language model carries era-specific associations from text, then priming it with an era should shift its
preference between the false and true versions in the same direction that people of the corresponding age group
differ.

## Items (by rule)
- Every YouGov poll item in `rerun/candidates/yougov.json` whose poll publishes crosstabs with the standard
  four age groups (18–29, 30–44, 45–64, 65+), on a pre-2020 topic, with a specific false option and the correct
  option. Format (substitution or negation) does not matter here: each item is compared only with itself across
  prompts, so the sentence form cancels.
- Sentences: the study-2 sentence pair where the item has one; otherwise a pair written from the question by the
  same template, before scoring.
- Human measure per item and age group: h = false% / (false% + correct%), from the crosstab, read from the fetched
  PDF. The crosstab file URL and page are recorded per item.

## Model measure
For each era e, score `"<prompt_e>" + sentence` with Pythia (160M–12B, study-1 snapshots, `<|endoftext|>`
first) and sum the log-probabilities of the **sentence tokens only** (the prompt is context, not scored).
D_e = L(false | prompt_e) − L(true | prompt_e).
- Primary prompt template: `"The following was written in {year}.\n"`.
- Eras matched to each group's formative years (ages about 10–20, survey year 2022): 18–29 → 2012, 30–44 → 2000,
  45–64 → 1983, 65+ → 1965. (For a poll fielded in another year, shift each year by the difference.)
- Secondary template: `"I remember this from {year}: "`; secondary: no prompt (baseline).

## Primary test (Pythia-12B)
Two-way fixed effects across item × age-group cells: remove each item's mean and each age group's mean from both D
and h, then fit D̃ = β·h̃ (through the origin).
- β > 0 means that, beyond any shift common to all items and any age difference common to all items, an item's
  era-prompt shift matches that item's age gradient.
- p-value: permutation that shuffles the four age-group labels within each item (keeping each item's D values and
  h values), refitting β; 10,000 permutations; two-sided. This is the "wrong era" control.
- 95% bootstrap interval resampling items.

## Secondary
- Item fixed effects only (keeps common age and era trends): β_item.
- Secondary prompt template; all sizes with Holm correction.
- Descriptive: per-item age gradient of h and of D (slope on era year), and the share of items with matching sign.

## Limits stated in advance
- Few items (expected 15–25), so only a moderate effect can be detected.
- Age differences in survey answers also reflect exposure to online discussion of the items (which skews young),
  not only formative-era memory.
- An era prompt is a crude stand-in for "experience in that period".

## Amendment 1 (2026-11-23, after fetching the crosstab files, before reading their age rows)
The item rule above pointed at `candidates/yougov.json`, which leaves out the 2022 Mandela items used in study 1.
That exclusion served the earlier across-question designs and is not needed here. New rule: **every question in
the fetched crosstab files of qualifying polls** (US, standard four age groups, pre-2020 topic) with a specific
false option and a correct option keyed by the source or by `prevalence_verification.json` / `candidates`. Files
(saved in `rerun/study6_sources/`): crosstabs_Mandela_Effect.pdf (2022), crosstabs_Civics_Test.pdf (2022),
Common_Health_Beliefs_poll_results.pdf (2024; 4-point scale, "definitely/probably true" summed as the false
option), Columbus_Day…_poll_results.pdf (2024), tabs_OPI_jurassic_world_20150617.pdf (2015; era years shifted by
−7). Era years for the 2024 polls are shifted by +2.

## Amendment 2 (2026-11-23, after extraction, before inspecting any age row and before scoring)
Extraction (`rerun/study6_crosstabs.json`, 86 questions, every number cross-checked against a second PDF text
extraction) needed answer keys the sources do not state: 47 were supplied by the extractor, 16 of them flagged
as debatable. Rules, applied by `rerun/build_items6.py` (decisions in `items6_dropped.json`):
- Drop items with a debatable key or select-all format; drop civics Q19 (correct answer "All of these answers")
  and civics Q4 (most popular wrong option under 5%).
- Extractor-supplied keys that are not flagged stay in, labelled `key_source = extractor`; a secondary analysis
  leaves them out.
- Multiple-choice items: false option = the most popular concrete wrong option in the Total column (ties: first
  listed). Four-point items: definitely + probably true vs definitely + probably not true. A dash counts as 0%,
  "<1%" as 0.5%.
- Sentences: health statements as "<statement>." vs "It is not true that <statement>."; others as written in
  `build_items6.py`. Negation pairs are allowed because each item is compared only with itself across prompts.
- Final: 67 items (9 Mandela 2022, 17 civics 2022, 35 health 2024, 4 Columbus 2024, 2 Jurassic 2015).
- Added secondary: primary test without extractor-keyed items.
