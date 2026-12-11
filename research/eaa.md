# Research Documentation: EAA (`eaa`)

- **Search & verification date:** `2026-12-11`
- **Authorship & review status:** AI-assisted evidence synthesis (`ai_generated_source`). Not a systematic review and not human clinically/legally peer-reviewed.

## 1. Search Strategy & Selection Decisions
- **Databases queried (`2026-12-11`):** NCBI PubMed & PMC, CrossRef REST API, OpenAlex, PubChem PUG REST API (all 9 L-EAAs: `CID 6274, 6306, 6106, 5962, 6137, 6140, 6288, 6305, 6287`), EUR-Lex (`1924/2006`, `432/2012`), WADA 2026, and GNBF 2026.
- **Protein-powder exclusion:** Whey, casein, soy/pea/vegan protein powders, and protein blends are strictly excluded. Free-form EAA supplementation was evaluated against total daily protein adequacy (`morton-2018-protein-meta` ~1.62 g/kg/day), acute tracer regressions (`church-2020-eaa-mps-compendium`), caloric-deficit trials (`gwin-2021-high-vs-standard-eaa`, `gwin-2025-whey-eaa-underfed`), and older-adult anabolic resistance (`szwiega-2021-leucine-req-older`, `jeong-2026-re-eaa-older-women`, `knezek-2026-leucine-eaa-older`).

## 2. Modeling & Quantity-Basis Decisions
- `tracking.basis`: `kind: "compound_with_ratio"` targeting the **summed active mass of all 9 free-form essential amino acids** (`g`/`mg`), distinguishing active 9-EAA weight from commercial blends spiked with glutamine/taurine/citrulline/electrolytes or amino-acid salts (e.g., L-lysine HCl).
- Automatic `recommendations` **omitted**: formula ratios vary across products with no single clinical standard, longitudinal outcome trials in young athletes meeting adequate protein intake are acknowledged as scarce in `ferrando-2023-issn-eaa`, leucine over-enrichment perturbs Ile/Val catabolism (`knezek-2026`), and MSUD/PKU contraindications plus human review status require fail-closed behavior.

## 3. Sponsorship, Corrections, Peer Review & Inaccessible Texts
- **COI/Patents:** Lead authors of `ferrando-2023-issn-eaa`, `church-2020-eaa-mps-compendium`, `gwin-2021-high-vs-standard-eaa`, and `gwin-2025-whey-eaa-underfed` hold U.S. patents on EAA mixtures (`US 9,364,463 B2`, `US 11,273,138 B2`, etc.) and/or equity in The Amino Company / Essential Blends LLC. Co-authors of `knezek-2026-leucine-eaa-older` hold a pending Texas A&M patent (`US20250258179A1`).
- **Inaccessible reports / open peer review:** No public open peer-review reports were exposed on MDPI (`/review_report` 404 for `church-2020`) or JISSN; `morton-2018-protein-meta` carries linked COI correction `morton-2020-protein-correction`.
