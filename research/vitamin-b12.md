# Research Documentation: Vitamin B12 (`vitamin-b12`)

- **Search & verification date:** `2026-12-11`
- **Authorship & review status:** AI-assisted evidence synthesis (`ai_generated_source`). Not a PRISMA systematic review and not human clinically or legally peer-reviewed.

## 1. Search Strategy & Selection Decisions
- **Databases queried (`2026-12-11`):** NCBI PubMed & PMC E-utilities, CrossRef REST API, PubChem PUG REST API (`CID 166596686`, `10898559`, `6474320`, `44475014`), EFSA Journal (`2008.815`, `2015.4150`), US IOM (`10.17226/6015`), EU Reg. 432/2012 & 1169/2011, NIH ODS, WADA 2026, and GNBF 2026.
- **Included evidence:** Vitamer comparison & stability (`temova-rakusa-2022-b12`, `obeid-2015-b12-forms`, `paul-brady-2017-b12`), diabetic nephropathy CNCbl post-hoc IPD meta-analysis (`spence-2017-b12-renal`), oral vs IM routes (`wang-2018-cochrane-b12`, `abdelwahab-2024-b12-nma`, `wolffenbuttel-2024-b12`), athletic null reviews (`lukaski-2004-vitamins`, `woolf-manore-2006-bvit`), metformin HOME RCT (`de-jager-2010-metformin-b12`), PPI/H2RA risks (`lam-2013-ppi-h2ra-b12`, `choudhury-2023-ppi-b12`), nitrous oxide neurotoxicity (`paulus-2021-n2o-b12`), and acneiform eruptions (`kang-2015-b12-acne`, `bahbouhi-2023-b12-acne`).

## 2. Modeling & Quantity-Basis Decisions
- Modeled with `tracking.basis.kind: "substance"` (`units: ["mcg"]`) storing PubChem CIDs for cyanocobalamin, methylcobalamin, adenosylcobalamin, and hydroxocobalamin, explaining intracellular MMACHC ligand removal and avoidance of high-dose cyanocobalamin in diabetic nephropathy.
- Automatic `recommendations` **omitted**: optimal intake depends on diet, intrinsic factor/malabsorption etiology, and interacting medications (metformin, PPIs).

## 3. Peer Review, COI & Inaccessible Texts
- **COI / Comments:** `de-jager-2010-metformin-b12` received a Merck Sharp & Dohme grant; `miller-2024-folate-b12` co-author holds a labeled-B12 patent; CrossRef lists open peer review links on `10.1111/dom.14734` (`Bell 2022`).
- **Inaccessible full texts / blocked URLs:** `wang-2018-cochrane-b12` (`PMC6494183`) and `efsa-2015-b12-drv` (`PMC13151598`) returned empty PMC XML bodies; `spence-2017-b12-renal`, `wolffenbuttel-2024-b12`, `lam-2013-ppi-h2ra-b12`, `choudhury-2023-ppi-b12`, `lukaski-2004-vitamins`, and `woolf-manore-2006-bvit` were behind paywalls (verified via PubMed abstracts/CrossRef); automated `ods.od.nih.gov` and `eur-lex` requests returned 403/202 (verified via search grounding).
