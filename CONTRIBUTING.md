# Contributing

Contributions to code and catalog content are welcome through issues and pull requests. English is the source language. Do not add placeholders as real published substances.

1. Open a focused issue or pull request describing the substance, question and scope.
2. Follow [RESEARCH.md](RESEARCH.md), use traceable sources and explain limitations, funding and relevant criticism where available.
3. Add source JSON records under `data/sources/`, a substance JSON record under `data/substances/` and an English text record under `translations/en/`. Filenames match record IDs. Follow [SCHEMA.md](SCHEMA.md) and the machine-readable schemas.
4. Use `{ref:source-id}` in the relevant section text. Preserve citation IDs and section IDs in translations. Flag machine translations and AI-generated English source text honestly; change `content_revision` when English content changes.
5. Keep sporting, legal and medical-approval statuses separate, with authority, jurisdiction, conditions, dates and primary sources. Never infer personal natural status.
6. Run `python -m unittest discover -s tests -v`, `python build/validate.py` and a local build. Update `CHANGELOG.md` for notable changes.

Draft records can be committed and validated without appearing as catalog entries. Published records require current sourced English sections. Do not include private personal data, unlicensed third-party text or invented citations. Commentary in `data/comments` becomes public catalog data.

By contributing, you confirm that you may submit the contribution under the applicable repository license described in [LICENSE.md](LICENSE.md), and provide required third-party attribution and permission details. License code under MIT and catalog data under CC BY 4.0.
