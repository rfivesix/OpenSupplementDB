# Research Documentation: Vitamin C (`vitamin-c`)

- **Search & verification date:** `2026-12-11`
- **Authorship & review status:** AI-assisted evidence synthesis (`ai_generated_source`). Not a PRISMA systematic review and not human clinically or legally peer-reviewed.

## 1. Search Strategy & Selection Decisions
- **Databases queried (`2026-12-11`):** NCBI PubMed & PMC E-utilities, CrossRef REST API, PubChem PUG REST API (`CID 54670067`, `23667548`, `54740489`), EFSA (`2013.3418`, `2014.3514`), US IOM (`10.17226/9810`), EU Reg. 432/2012 & 1169/2011, NIH ODS, WADA 2026, and GNBF 2026.
- **Included evidence:** Buffered ascorbates & liposomal PK (`calder-2025-esterc-review`, `carr-2025-liposomal-vitc`), Cochrane cold prophylaxis vs heavy physical stress (`hemila-2013-cochrane-cold`, `hemila-2023-cold-severity`, `hemila-2025-cold-pneumonia`), iron absorption vs clinical IDA RCT (`cook-monsen-1977-iron`, `li-2020-ida-vitc-rct`), endurance/strength signaling blunting vs conflicting trials (`gomez-cabrera-2008`, `paulsen-2014`, `morrison-2015`, `bjornsen-2016`, `yfanti-2010`, `theodorou-2011`, `clifford-2020`, `margaritelis-2023`), and nephrolithiasis/G6PD/hemochromatosis (`thomas-2013`, `ferraro-2016`, `rees-1993`, `lo-mok-2020`, `ahorlu-2026`, `mclaran-1982`).

## 2. Modeling & Quantity-Basis Decisions
- Modeled with `tracking.basis.kind: "substance"` (`units: ["mg"]`), explicitly distinguishing active L-ascorbic acid mass from sodium/calcium ascorbate compound mass (~88.9%/89.7%) and noting SVCT1 saturation above ~200–400 mg.
- Automatic `recommendations` **omitted**: risk-benefit diverges by sex (male nephrolithiasis above ~1,000 mg/day), training-adaptation blocks, and contraindications (G6PD deficiency, hemochromatosis).

## 3. Sponsorship, Peer Review & Inaccessible Texts
- **COI:** `calder-2025-esterc-review` was funded by Nestlé Health Science; `paulsen-2014-endurance` received funding from Smartfish AS and Sana Pharma AS (Vitamail/VitaeLab).
- **Inaccessible full texts:** `hemila-2013-cochrane-cold` (`PMC8078152`), `paulsen-2014-endurance` (`PMC4001759`), and `efsa-2014-vitc-iron` (`PMC13159843`) had `body_chars=0` in PMC XML; paywalled VoRs (`gomez-cabrera-2008`, `morrison-2015`, `bjornsen-2016`, `yfanti-2010`, `theodorou-2011`, `clifford-2020`, `thomas-2013`, `lo-mok-2020`, `mclaran-1982`) were verified via PubMed abstracts and CrossRef.
