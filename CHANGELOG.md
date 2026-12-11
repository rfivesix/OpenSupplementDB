# Changelog

## Unreleased

## 0.1.0 - 2026-12-11

### Changed

- Extended `substance.schema.json` (backward-compatible with schema version 2) and catalog validation with optional `tracking.basis` (distinguishing active ingredient, elemental, compound-with-ratio, and product-mass tracking) and optional recommendation `basis`, `schedule`, and `applicability` constraints; updated `creatine-monohydrate` draft recommendation metadata.

### Added

- Evidence entries, verified source records, and research documentation (`ai_generated_source` status, unreviewed) for **Vitamin B12** (`vitamin-b12`), **Vitamin C** (`vitamin-c`), **Vitamin K**, **Vitamin K1**, and **Vitamin K2** (`vitamin-k`, `vitamin-k1`, `vitamin-k2`), **Iron** (`iron`), **Calcium** (`calcium`), **L-Glutamine** (`l-glutamine`), **L-Carnitine** (`l-carnitine`), **L-Arginine** (`l-arginine`), **Collagen** (`collagen`), **Coenzyme Q10** (`coenzyme-q10`), **Melatonin** (`melatonin`), and **Probiotics** (`probiotics`); all fourteen keep automatic dosage recommendations inactive.
- Evidence entries, verified source records, and research documentation (`ai_generated_source` status, unreviewed) for **Ashwagandha** (`ashwagandha`), **BCAA** (`bcaa`), **EAA** (`eaa`), **Dietary Nitrate** (`dietary-nitrate`), **Sodium Bicarbonate** (`sodium-bicarbonate`), **Zinc** (`zinc`), and **Taurine** (`taurine`); all seven keep automatic dosage recommendations inactive.
- Evidence entries, verified source records, and research documentation (`ai_generated_source` status, unreviewed) for **Beta-Alanine** (`beta-alanine`), **L-Citrulline** and **Citrulline Malate** (`l-citrulline`, `citrulline-malate`), **Omega-3 Fatty Acids (EPA & DHA)** and **Fish Oil** (`omega-3-fatty-acids`, `fish-oil`), **Magnesium** and key salt forms (`magnesium`, `magnesium-citrate`, `magnesium-bisglycinate`, `magnesium-oxide`), and **Vitamin D** and vitamers (`vitamin-d`, `vitamin-d3`, `vitamin-d2`).

## 0.0.1 - 2026-12-05

### Changed

- Clarified testosterone TUE guidance and fertility-recovery evidence, and added separately dated WADA 2027 statuses.

- Schema version 2 adds an honest unreviewed AI source status and nullable unknown publication years and review dates; version 1 clients must not import it.

### Added

- Testosterone evidence entry and four pharmaceutical ester child records (`testosterone-enanthate`, `testosterone-cypionate`, `testosterone-propionate`, `testosterone-undecanoate`), verified source records (including TRAVERSE, TTrials, AAS observational cohorts, WADA/GNBF/FDA/EMA/AntiDopG-DmMV statuses, Vigen 2014 corrections, Borst 2014 open peer review, and Glaser 2026 retraction), and research documentation (`ai_generated_source` status).
- Caffeine evidence entry, structured source records (including WADA Monitoring Program, GNBF rules, EFSA/EU/FDA records, open peer review, correction, and retraction links), Train Libre identity/unit alignment without ambiguous nutrient mappings, and research documentation (`ai_generated_source` status).
- Creatine monohydrate evidence entry, source records and research documentation; explicit unreviewed AI-generated English source status.
- Initial empty catalog, machine-readable schemas, validation, SQLite build and GitHub release pipeline.
- Structured substance classifications, scoped regulatory and sports-rule statuses, source citations, editorial comments, tracking metadata and translation status.
