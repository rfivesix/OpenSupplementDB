# Catalog schema, version 1

The JSON schemas in `schema/` are the authoritative source formats. Each record is a JSON object in an individually named file whose filename matches its ID. IDs use lowercase letters, digits and hyphens. `data/substances`, `data/sources`, `data/comments`, and `translations/<language>` may be empty. Test fixtures use synthetic data in temporary directories and are not catalog entries.

## Substance

A substance has a stable ID, lifecycle status (`draft`, `published`, `retired`), one or more types, zero or more classification tags, revision and dates. Types and tags are independent: for example a peptide could also be classified as a drug and have a PED tag. Fields also cover tracking units, related substance IDs, external IDs, sourced nutrient mappings and regulatory records. IDs must not be reused for a different substance. Draft records are excluded from SQLite; published and retired records are included so clients can retain stable identities.

A substance ID identifies a defined form; related IDs and parent IDs model separate forms or ingredients. Validate mappings before treating a salt, formulation or mixture as an amount of another nutrient. `basis` describes the equivalence; the repository does not guess conversion factors or provide automatic nutrient conversion.

If an old ID must be replaced, include it in `legacy_ids` on the replacement. Legacy IDs cannot collide with active record IDs or other legacy IDs. Clients can resolve them via `substance_id_aliases`; publication history must still be reviewed to avoid losing IDs or silently redirecting a substance to a different meaning.

## Regulatory and sporting rules

Each regulatory record has its own ID, `domain` (`sport`, `law`, `medical_approval`), authority, jurisdiction, status, conditions, effective date, last checked date, optional expiry and supporting source IDs. Status values are `prohibited`, `permitted`, `restricted`, `conditional`, `not_listed`, and `unknown`. A `not_listed` value does not imply permitted, legal or natural. The consuming app must display scope, conditions and dates with a status. WADA, GNBF and legal statuses are separate records and can differ. The database initially makes no claims about any organization or substance.

## Source

A source records a stable ID, type, title, author list, year, HTTPS URL and publication status. DOI, PMID, journal, license, funding, conflicts, checked date and related source IDs are optional. `related_source_ids` can link corrections, critical commentaries or responses; the linked record's type describes its role. Record source terms independently. Source metadata does not grant rights to copy the underlying publication.

## Translation and citation references

`translations/en/<substance-id>.json` is the canonical English text. Each translation has a content revision, language, status, name, short description and a list of sections. Section IDs and kinds are stable; text supports `{ref:source-id}`. Each English section of a published entry requires at least one valid reference. Reference occurrences are exposed in order in `section_sources`, permitting clients to render numbered links. Multiple references and repeated citations are supported. Names and short descriptions are discovery summaries; substantive claims belong in sourced sections.

Other translations must use matching section IDs, section kinds and source-reference occurrences. When a translation refers to an older content revision, it is considered stale and excluded from the compiled database. Consumers should fall back to English. Draft and explicitly outdated translations are also excluded. A translation cannot refer to a future revision. Current translations may be marked `machine_translated` or `human_reviewed`; this records a claim about the process, not proof of quality.

The schema provides fields for evidence certainty, population and last review. The schema does not establish whether a claim is scientifically valid. Use [RESEARCH.md](RESEARCH.md) to record the research process and limits.

## Editorial comments

Repository comments have stable IDs, a substance ID, optional English section ID, type, text, author, date, status and source IDs. They are public catalog data when the substance is published, and have the catalog license. Do not include private health data. GitHub issues are separate discussions. Personal app notes must be stored outside the catalog.

## SQLite artifact

The build generates normalized tables for substances, types, tags, relationships, translations, sections, ordered section references, sources, source relationships, scoped regulatory records and their sources, nutrient mappings, editorial comments and catalog metadata. `record_json` columns preserve full structured records. Source IDs inside comments and nutrient mappings are preserved in `record_json`. The build enforces foreign keys and checks SQLite integrity. Text reference IDs are source IDs rather than fixed display numbers.

`manifest.json` provides `catalog_version` (the release commit SHA in CI), `schema_version`, `min_app_schema_version`, generation time, counts, commit-specific download URLs and SHA-256 digests. Empty catalogs are valid. A breaking database or manifest format change requires incrementing the schema version and documenting migration and client compatibility.
