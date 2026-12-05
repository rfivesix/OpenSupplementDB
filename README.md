# OpenSupplementDB

OpenSupplementDB is a structured, versioned catalog for evidence-based information on supplements, nutrients, medicines, performance-enhancing drugs, peptides, and other substances. English is the source language.

Source records are maintained as reviewable JSON files. The build validates the data and produces a SQLite catalog, machine-readable schemas and a manifest for applications such as Train Libre. Catalog data can be downloaded and used offline. Personal tracking data and user notes belong in the consuming app, not this repository.

## What the catalog can represent

- Stable substance IDs, multiple substance types and classification tags.
- Evidence summaries, individual source references and research limitations.
- Independent, dated sport-rule, legal and medical-approval records with authority, jurisdiction, conditions and sources.
- English source content, translations, revision tracking and editorial comments.
- Optional tracking units, related substances and sourced nutrient mappings.

A substance's classification does not establish whether an individual is natural, whether a particular use is legal, or whether a sporting rule applies. A missing status is unknown. Statuses are scoped to an authority, jurisdiction, conditions and effective dates. They must be checked against the current primary source.

## Quick start

Requires Python 3.11 or later.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python build/validate.py
python build/build_catalog.py --version local --base-url https://example.org/catalog/local --output artifacts
```

The `example.org` URL is a local-build placeholder. A release supplies the actual commit-specific asset URL. The build produces `opensupplementdb.sqlite`, `schema.json`, `manifest.json`, `checksums.sha256` and `release-notes.md` in `artifacts/`.

## Releases and app consumption

The initial catalog release is **0.0.1**. This content release number is distinct from the catalog schema version, currently **2**. The first release contains creatine monohydrate, caffeine, testosterone and four testosterone ester records. English content currently marked `ai_generated_source` is AI-generated and has not been human-reviewed. It is not individual medical advice.


Every successful push to `main` builds and publishes a commit-specific GitHub release. Pull requests validate and build without publishing. `workflow_dispatch` can rerun the process; a published release for the same commit is left intact. Release artifacts are staged before the release is published, and the manifest points to that release's immutable commit-specific tag. A failed build never publishes an incomplete release.

GitHub's latest release endpoint provides the latest release manifest at `https://github.com/<owner>/<repo>/releases/latest/download/manifest.json`. While the repository is private, release metadata and assets require authorized GitHub access. A public app cannot anonymously download them from a private repository; publication or a separately authorized distribution service is required before general users can receive updates.

A client should check schema compatibility, download to a temporary location, verify the SHA-256 digest and SQLite integrity, then replace its current catalog atomically. Preserve the existing catalog on failure. Store user tracking separately. Do not treat an omitted translation or regulatory record as a negative result.

See [SCHEMA.md](SCHEMA.md), [RESEARCH.md](RESEARCH.md), [CONTRIBUTING.md](CONTRIBUTING.md), and [LICENSE.md](LICENSE.md).
