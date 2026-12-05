# Changelog

## Unreleased

### Changed

- Schema version 2 adds an honest unreviewed AI source status and nullable unknown publication years and review dates; version 1 clients must not import it.

### Added

- Caffeine evidence entry, structured source records (including WADA Monitoring Program, GNBF rules, EFSA/EU/FDA records, open peer review, correction, and retraction links), Train Libre identity/unit alignment without ambiguous nutrient mappings, and research documentation (`ai_generated_source` status).
- Creatine monohydrate evidence entry, source records and research documentation; explicit unreviewed AI-generated English source status.
- Initial empty catalog, machine-readable schemas, validation, SQLite build and GitHub release pipeline.
- Structured substance classifications, scoped regulatory and sports-rule statuses, source citations, editorial comments, tracking metadata and translation status.
