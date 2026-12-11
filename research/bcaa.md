# Research Documentation: BCAA (`bcaa`)

- **Search & verification date:** `2026-12-11`
- **Authorship & review status:** AI-assisted evidence synthesis (`ai_generated_source`). Not a systematic review and not human clinically/legally peer-reviewed.

## 1. Search Strategy & Protein-Intake Scope
- **Databases queried (`2026-12-11`):** NCBI PubMed & PMC, CrossRef REST API, OpenAlex Works API, EuropePMC, PubChem PUG REST API (`CID 6106`, `6306`, `6287`), EFSA Journal (`10.2903/j.efsa.2010.1790`), EUR-Lex (`1924/2006`), WADA 2026, and GNBF 2026.
- **Exclusion rule enforced:** Protein powders (whey, casein, soy/pea/vegan protein powders, and protein blends) were strictly excluded; total daily protein intake (`morton-2018-protein-meta` ~1.62 g/kg/day breakpoint) was used strictly as nutritional context for evaluating free-form BCAAs.
- **Exact PubMed queries:** Searched mechanistic MPS trials (`wolfe-2017`, `jackman-2017`, `moberg-2016`), DOMS/EIMD meta-analyses 2017–2026 (`foure-2017`, `fedewa-2019`, `khemtong-2021`, `weber-2021`, `doma-2021`, `martinho-2022`, `salem-2024`, `del-guerra-2026`, `li-2026`), statistical critiques (`dieter-2016`), and MSUD/UL/T2D-MR safety studies (`amaral-2022`, `xu-2020`, `elango-2012`, `aamann-2026`, `newgard-2009`, `wang-2011`, `ramzan-2022`, `mosley-2024`, `zhou-2026`).

## 2. Modeling & Quantity-Basis Decisions
- Modeled independently with `related_ids: ["eaa"]` rather than as a child inheriting an EAA blend.
- `tracking.basis`: `kind: "compound_with_ratio"` targeting **active BCAAs (L-leucine + L-isoleucine + L-valine)** in `g`/`mg`, avoiding scoop-weight conflation with flavorings/acidulants/electrolytes and highlighting `2:1:1` vs. `4:1:1`/`8:1:1` stoichiometry (and excess leucine antagonism in `knezek-2026-leucine-eaa-older`).
- Automatic `recommendations` **omitted**: no demonstrated hypertrophy/strength advantage above adequate dietary protein (`~1.62 g/kg/day`), stoichiometric variability, MSUD strict contraindication, and non-authorised EU health claims.

## 3. Corrections, Conflicts of Interest, Peer Review & Inaccessible Texts
- **Corrections/Errata tracked:** `morton-2020-protein-correction` (`10.1136/bjsports-2017-097608corr1`) adding Dymatize Nutrition advisory disclosure to `morton-2018-protein-meta`; `newgard-2009-bcaa-insulin-resistance` indexes a published 2009 *Cell Metabolism* erratum.
- **COI:** `wolfe-2017-bcaa-mps` discloses Essential Blends equity and food/nutrition industry grants; `jackman-2017-bcaa-mps` received GSK Healthcare grant support.
- **Open peer review & paywalls:** Verified open MDPI reviewer reports for `ramzan-2022-bcaa-t2d-meta` (`review_report` HTTP 200) and indexed CrossRef `has-review` records for `zhou-2026-bcaa-catabolism-mr` (Web of Science login-gated) and `wang-2011-metabolites-diabetes` (F1000). Paywalled publisher texts (`plotkin-2021`, `fedewa-2019`, `weber-2021`, `del-guerra-2026`, `li-2026`) were verified via PubMed abstracts and CrossRef; `doma-2021` (publisher 403) had a green OA accepted manuscript at JCU ResearchOnline (`200 OK`); EFSA `10.2903/j.efsa.2010.1790` automated Wiley fetch returned 403/429 (verified via CrossRef, OpenAlex, and EC EU Register).
