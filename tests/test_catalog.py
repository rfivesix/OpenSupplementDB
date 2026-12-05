import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
import unittest

from opensupplementdb.build import build_catalog
from opensupplementdb.catalog import CatalogError, load_catalog

ROOT = Path(__file__).resolve().parents[1]


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "schema", self.root / "schema")
        for path in [
            "data/substances",
            "data/sources",
            "data/comments",
            "translations/en",
        ]:
            (self.root / path).mkdir(parents=True)

    def source(self):
        return {
            "id": "example-study",
            "type": "randomized_trial",
            "title": "Example",
            "authors": ["Example Author"],
            "year": 2025,
            "url": "https://example.org/study",
            "publication_status": "published",
            "doi": "10.1234/example",
        }

    def substance(self):
        return {
            "id": "example-substance",
            "status": "published",
            "types": ["drug", "peptide"],
            "classification_tags": ["performance_enhancing_drug", "peptide"],
            "content_revision": 1,
            "created_at": "2026-01-01",
            "updated_at": "2026-01-02",
            "tracking": {"enabled": True, "units": ["mg"]},
            "regulatory": [
                {
                    "id": "example-sports-rule",
                    "domain": "sport",
                    "authority": "Example federation",
                    "jurisdiction": "Example sport",
                    "status": "conditional",
                    "conditions": "Subject to the applicable rules.",
                    "effective_date": "2026-01-01",
                    "last_checked": "2026-01-02",
                    "source_ids": ["example-study"],
                }
            ],
        }

    def translation(self, language="en"):
        return {
            "substance_id": "example-substance",
            "language": language,
            "based_on_content_revision": 1,
            "translation_status": (
                "human_reviewed" if language == "en" else "machine_translated"
            ),
            "name": "Example",
            "short_description": "Example description",
            "sections": [
                {
                    "id": "effects",
                    "kind": "effects",
                    "heading": "Effects",
                    "text": "Example finding. {ref:example-study}",
                    "evidence_certainty": "not_assessed",
                    "last_reviewed": "2026-01-02",
                }
            ],
        }

    def populate(self):
        write_json(self.root / "data/sources/example-study.json", self.source())
        write_json(
            self.root / "data/substances/example-substance.json", self.substance()
        )
        write_json(
            self.root / "translations/en/example-substance.json", self.translation()
        )

    def test_source_unknown_year_is_preserved_and_invalid_year_rejected(self):
        self.populate()
        source = self.source()
        source["year"] = None
        write_json(self.root / "data/sources/example-study.json", source)
        self.assertIsNone(load_catalog(self.root)["source"][0]["year"])
        output = self.root / "out"
        build_catalog(self.root, output, "test", "https://example.org/test")
        with sqlite3.connect(output / "opensupplementdb.sqlite") as db:
            record = db.execute("SELECT record_json FROM sources WHERE id = ?", ("example-study",)).fetchone()
            self.assertIsNone(json.loads(record[0])["year"])
        source["year"] = "unknown"
        write_json(self.root / "data/sources/example-study.json", source)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)

    def test_empty_catalog_builds_valid_database_and_manifest(self):
        output = self.root / "out"
        manifest = build_catalog(
            self.root, output, "test-commit", "https://example.org/releases/test-commit"
        )
        self.assertEqual(manifest["substance_count"], 0)
        self.assertEqual(
            manifest["sha256"],
            hashlib.sha256(
                (output / "opensupplementdb.sqlite").read_bytes()
            ).hexdigest(),
        )
        with sqlite3.connect(output / "opensupplementdb.sqlite") as db:
            self.assertEqual(
                db.execute("SELECT COUNT(*) FROM substances").fetchone()[0], 0
            )
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
        self.assertEqual(
            json.loads((output / "schema.json").read_text())["schema_version"], 2
        )

    def test_published_fixture_builds_references_and_regulatory_records(self):
        self.populate()
        substance = self.substance()
        substance["legacy_ids"] = ["old-substance"]
        substance["nutrient_mappings"] = [
            {
                "system": "example",
                "code": "x",
                "unit": "mg",
                "basis": "direct",
                "source_ids": ["example-study"],
            }
        ]
        write_json(self.root / "data/substances/example-substance.json", substance)
        write_json(
            self.root / "translations/de/example-substance.json", self.translation("de")
        )
        write_json(
            self.root / "data/comments/note-one.json",
            {
                "id": "note-one",
                "substance_id": "example-substance",
                "section_id": "effects",
                "kind": "research_note",
                "text": "Example note",
                "author": "Contributor",
                "created_at": "2026-01-02",
                "status": "open",
                "source_ids": ["example-study"],
            },
        )
        output = self.root / "out"
        build_catalog(self.root, output, "test", "https://example.org/releases/test")
        with sqlite3.connect(output / "opensupplementdb.sqlite") as db:
            self.assertEqual(
                db.execute("SELECT type FROM substance_types ORDER BY type").fetchall(),
                [("drug",), ("peptide",)],
            )
            self.assertEqual(
                db.execute(
                    "SELECT authority, status FROM regulatory_statuses"
                ).fetchone(),
                ("Example federation", "conditional"),
            )
            self.assertEqual(
                db.execute("SELECT source_id FROM regulatory_sources").fetchone()[0],
                "example-study",
            )
            self.assertEqual(
                db.execute("SELECT COUNT(*) FROM section_sources").fetchone()[0], 2
            )
            self.assertEqual(
                db.execute("SELECT COUNT(*) FROM editorial_comments").fetchone()[0], 1
            )
            self.assertEqual(
                db.execute(
                    "SELECT legacy_id, substance_id FROM substance_id_aliases"
                ).fetchone(),
                ("old-substance", "example-substance"),
            )
            self.assertEqual(
                db.execute("SELECT source_id FROM nutrient_mapping_sources").fetchone()[
                    0
                ],
                "example-study",
            )
            self.assertEqual(
                db.execute("SELECT source_id FROM comment_sources").fetchone()[0],
                "example-study",
            )

    def test_conflicting_legacy_ids_rejected(self):
        self.populate()
        substance = self.substance()
        substance["legacy_ids"] = ["example-substance"]
        write_json(self.root / "data/substances/example-substance.json", substance)
        with self.assertRaisesRegex(CatalogError, "conflicting legacy ID"):
            load_catalog(self.root)

    def test_draft_is_valid_but_not_published(self):
        record = self.substance()
        record.update(status="draft", regulatory=[])
        write_json(self.root / "data/substances/example-substance.json", record)
        output = self.root / "out"
        self.assertEqual(
            build_catalog(
                self.root, output, "test", "https://example.org/releases/test"
            )["substance_count"],
            0,
        )

    def test_published_requires_current_english(self):
        record = self.substance()
        record["regulatory"] = []
        write_json(self.root / "data/substances/example-substance.json", record)
        with self.assertRaisesRegex(CatalogError, "current English"):
            load_catalog(self.root)

    def test_ai_generated_source_builds_without_human_review_claim(self):
        self.populate()
        translation = self.translation()
        translation["translation_status"] = "ai_generated_source"
        translation["reviewed_by"] = None
        translation["reviewed_at"] = None
        translation["sections"][0]["last_reviewed"] = None
        write_json(self.root / "translations/en/example-substance.json", translation)
        output = self.root / "out"
        build_catalog(self.root, output, "test", "https://example.org/releases/test")
        with sqlite3.connect(output / "opensupplementdb.sqlite") as db:
            row = db.execute("SELECT status, record_json FROM translations").fetchone()
            self.assertEqual(row[0], "ai_generated_source")
            self.assertIsNone(json.loads(row[1])["sections"][0]["last_reviewed"])
            self.assertEqual(db.execute("SELECT source_id FROM section_sources").fetchall(), [("example-study",)])

    def test_ai_generated_source_rejects_non_english_or_review_claims(self):
        self.populate()
        translation = self.translation()
        translation["translation_status"] = "ai_generated_source"
        # A section review date would incorrectly imply review.
        write_json(self.root / "translations/en/example-substance.json", translation)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)
        translation["sections"][0]["last_reviewed"] = None
        translation["reviewed_by"] = "A human reviewer"
        write_json(self.root / "translations/en/example-substance.json", translation)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)
        translation["reviewed_by"] = None
        translation["language"] = "de"
        write_json(self.root / "translations/de/example-substance.json", translation)
        write_json(self.root / "translations/en/example-substance.json", self.translation())
        with self.assertRaises(CatalogError):
            load_catalog(self.root)

    def test_unknown_reference_rejected(self):
        self.populate()
        translation = self.translation()
        translation["sections"][0]["text"] = "Example. {ref:missing-study}"
        write_json(self.root / "translations/en/example-substance.json", translation)
        with self.assertRaisesRegex(CatalogError, "unknown source"):
            load_catalog(self.root)

    def test_published_section_needs_reference(self):
        self.populate()
        translation = self.translation()
        translation["sections"][0]["text"] = "Unsourced finding."
        write_json(self.root / "translations/en/example-substance.json", translation)
        with self.assertRaisesRegex(CatalogError, "need a source"):
            load_catalog(self.root)

    def test_translation_references_must_match(self):
        self.populate()
        translation = self.translation("de")
        translation["sections"][0]["text"] = "Example without a citation."
        write_json(self.root / "translations/de/example-substance.json", translation)
        with self.assertRaisesRegex(CatalogError, "source references"):
            load_catalog(self.root)

    def test_stale_translation_is_excluded_from_release(self):
        self.populate()
        substance = self.substance()
        substance["content_revision"] = 2
        write_json(self.root / "data/substances/example-substance.json", substance)
        english = self.translation()
        english["based_on_content_revision"] = 2
        write_json(self.root / "translations/en/example-substance.json", english)
        translation = self.translation("de")
        write_json(self.root / "translations/de/example-substance.json", translation)
        output = self.root / "out"
        build_catalog(self.root, output, "test", "https://example.org/releases/test")
        with sqlite3.connect(output / "opensupplementdb.sqlite") as db:
            self.assertEqual(
                db.execute("SELECT language FROM translations").fetchall(), [("en",)]
            )

    def test_invalid_status_and_dates_rejected(self):
        self.populate()
        substance = self.substance()
        substance["regulatory"][0]["status"] = "definitely_natural"
        write_json(self.root / "data/substances/example-substance.json", substance)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)
        substance["regulatory"][0]["status"] = "permitted"
        substance["regulatory"][0]["effective_date"] = "2026-02-31"
        write_json(self.root / "data/substances/example-substance.json", substance)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)

    def test_regulatory_requires_source(self):
        self.populate()
        substance = self.substance()
        substance["regulatory"][0]["source_ids"] = []
        write_json(self.root / "data/substances/example-substance.json", substance)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)

    def test_comment_must_reference_existing_section(self):
        self.populate()
        write_json(
            self.root / "data/comments/note-one.json",
            {
                "id": "note-one",
                "substance_id": "example-substance",
                "section_id": "missing",
                "kind": "research_note",
                "text": "Example note",
                "author": "Contributor",
                "created_at": "2026-01-02",
                "status": "open",
                "source_ids": [],
            },
        )
        with self.assertRaisesRegex(CatalogError, "unknown section"):
            load_catalog(self.root)


if __name__ == "__main__":
    unittest.main()
