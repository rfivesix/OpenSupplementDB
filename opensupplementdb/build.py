"""Compile validated source data into SQLite and a versioned release manifest."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3

from . import SCHEMA_VERSION
from .catalog import REFERENCE, load_catalog


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_catalog(root, output, version, base_url):
    root, output = Path(root), Path(output)
    if not version or not base_url.startswith("https://"):
        raise ValueError("A version and an HTTPS release base URL are required")
    catalog = load_catalog(root)
    output.mkdir(parents=True, exist_ok=True)
    db_path = output / "opensupplementdb.sqlite"
    if db_path.exists():
        db_path.unlink()
    generated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    translations = {
        (r["substance_id"], r["language"]): r for r in catalog["translation"]
    }
    published = [
        r for r in catalog["substance"] if r["status"] in {"published", "retired"}
    ]
    published_ids = {r["id"] for r in published}
    published_revisions = {r["id"]: r["content_revision"] for r in published}
    db = sqlite3.connect(db_path)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript("""
            CREATE TABLE catalog_metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE substances (id TEXT PRIMARY KEY, status TEXT NOT NULL, content_revision INTEGER NOT NULL, record_json TEXT NOT NULL);
            CREATE TABLE substance_id_aliases (legacy_id TEXT PRIMARY KEY, substance_id TEXT NOT NULL REFERENCES substances(id));
            CREATE TABLE substance_types (substance_id TEXT NOT NULL REFERENCES substances(id), type TEXT NOT NULL, PRIMARY KEY(substance_id, type));
            CREATE TABLE classification_tags (substance_id TEXT NOT NULL REFERENCES substances(id), tag TEXT NOT NULL, PRIMARY KEY(substance_id, tag));
            CREATE TABLE substance_relations (substance_id TEXT NOT NULL REFERENCES substances(id), related_id TEXT NOT NULL REFERENCES substances(id), relation TEXT NOT NULL, PRIMARY KEY(substance_id, related_id, relation));
            CREATE TABLE translations (substance_id TEXT NOT NULL REFERENCES substances(id), language TEXT NOT NULL, name TEXT NOT NULL, short_description TEXT NOT NULL, status TEXT NOT NULL, content_revision INTEGER NOT NULL, record_json TEXT NOT NULL, PRIMARY KEY(substance_id, language));
            CREATE TABLE localized_aliases (substance_id TEXT NOT NULL, language TEXT NOT NULL, alias TEXT NOT NULL, FOREIGN KEY(substance_id, language) REFERENCES translations(substance_id, language), PRIMARY KEY(substance_id, language, alias));
            CREATE TABLE sections (substance_id TEXT NOT NULL, language TEXT NOT NULL, section_id TEXT NOT NULL, kind TEXT NOT NULL, position INTEGER NOT NULL, heading TEXT NOT NULL, text TEXT NOT NULL, evidence_certainty TEXT NOT NULL, record_json TEXT NOT NULL, PRIMARY KEY(substance_id, language, section_id), FOREIGN KEY(substance_id, language) REFERENCES translations(substance_id, language));
            CREATE TABLE sources (id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT NOT NULL, doi TEXT, publication_status TEXT NOT NULL, record_json TEXT NOT NULL);
            CREATE TABLE source_relations (source_id TEXT NOT NULL REFERENCES sources(id), related_source_id TEXT NOT NULL REFERENCES sources(id), PRIMARY KEY(source_id, related_source_id));
            CREATE TABLE section_sources (substance_id TEXT NOT NULL, language TEXT NOT NULL, section_id TEXT NOT NULL, source_id TEXT NOT NULL REFERENCES sources(id), position INTEGER NOT NULL, FOREIGN KEY(substance_id, language, section_id) REFERENCES sections(substance_id, language, section_id), PRIMARY KEY(substance_id, language, section_id, position));
            CREATE TABLE regulatory_statuses (substance_id TEXT NOT NULL REFERENCES substances(id), id TEXT NOT NULL, domain TEXT NOT NULL, authority TEXT NOT NULL, jurisdiction TEXT NOT NULL, status TEXT NOT NULL, conditions TEXT NOT NULL, effective_date TEXT NOT NULL, expires_at TEXT, last_checked TEXT NOT NULL, record_json TEXT NOT NULL, PRIMARY KEY(substance_id, id));
            CREATE TABLE regulatory_sources (substance_id TEXT NOT NULL, status_id TEXT NOT NULL, source_id TEXT NOT NULL REFERENCES sources(id), FOREIGN KEY(substance_id, status_id) REFERENCES regulatory_statuses(substance_id, id), PRIMARY KEY(substance_id, status_id, source_id));
            CREATE TABLE nutrient_mappings (substance_id TEXT NOT NULL REFERENCES substances(id), position INTEGER NOT NULL, system TEXT NOT NULL, code TEXT NOT NULL, unit TEXT NOT NULL, basis TEXT NOT NULL, record_json TEXT NOT NULL, PRIMARY KEY(substance_id, position));
            CREATE TABLE nutrient_mapping_sources (substance_id TEXT NOT NULL, mapping_position INTEGER NOT NULL, source_id TEXT NOT NULL REFERENCES sources(id), FOREIGN KEY(substance_id, mapping_position) REFERENCES nutrient_mappings(substance_id, position), PRIMARY KEY(substance_id, mapping_position, source_id));
            CREATE TABLE editorial_comments (id TEXT PRIMARY KEY, substance_id TEXT NOT NULL REFERENCES substances(id), section_id TEXT, kind TEXT NOT NULL, text TEXT NOT NULL, author TEXT NOT NULL, status TEXT NOT NULL, record_json TEXT NOT NULL);
            CREATE TABLE comment_sources (comment_id TEXT NOT NULL REFERENCES editorial_comments(id), source_id TEXT NOT NULL REFERENCES sources(id), PRIMARY KEY(comment_id, source_id));
        """)
        metadata = {
            "catalog_version": version,
            "schema_version": str(SCHEMA_VERSION),
            "generated_at": generated_at,
        }
        db.executemany("INSERT INTO catalog_metadata VALUES (?, ?)", metadata.items())
        for source in catalog["source"]:
            db.execute(
                "INSERT INTO sources VALUES (?, ?, ?, ?, ?, ?)",
                (
                    source["id"],
                    source["title"],
                    source["url"],
                    source.get("doi"),
                    source["publication_status"],
                    _json(source),
                ),
            )
        for source in catalog["source"]:
            for related in source.get("related_source_ids", []):
                db.execute(
                    "INSERT INTO source_relations VALUES (?, ?)",
                    (source["id"], related),
                )
        for substance in published:
            sid = substance["id"]
            db.execute(
                "INSERT INTO substances VALUES (?, ?, ?, ?)",
                (
                    sid,
                    substance["status"],
                    substance["content_revision"],
                    _json(substance),
                ),
            )
            db.executemany(
                "INSERT INTO substance_id_aliases VALUES (?, ?)",
                [(x, sid) for x in substance.get("legacy_ids", [])],
            )
            db.executemany(
                "INSERT INTO substance_types VALUES (?, ?)",
                [(sid, x) for x in substance["types"]],
            )
            db.executemany(
                "INSERT INTO classification_tags VALUES (?, ?)",
                [(sid, x) for x in substance["classification_tags"]],
            )
        for substance in published:
            sid = substance["id"]
            for related, relation in [
                (substance.get("parent_id"), "parent"),
                *[(x, "related") for x in substance.get("related_ids", [])],
            ]:
                if related in published_ids:
                    db.execute(
                        "INSERT INTO substance_relations VALUES (?, ?, ?)",
                        (sid, related, relation),
                    )
            for status in substance["regulatory"]:
                db.execute(
                    "INSERT INTO regulatory_statuses VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        sid,
                        status["id"],
                        status["domain"],
                        status["authority"],
                        status["jurisdiction"],
                        status["status"],
                        status["conditions"],
                        status["effective_date"],
                        status.get("expires_at"),
                        status["last_checked"],
                        _json(status),
                    ),
                )
                db.executemany(
                    "INSERT INTO regulatory_sources VALUES (?, ?, ?)",
                    [(sid, status["id"], x) for x in status["source_ids"]],
                )
            for position, mapping in enumerate(substance.get("nutrient_mappings", [])):
                db.execute(
                    "INSERT INTO nutrient_mappings VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        sid,
                        position,
                        mapping["system"],
                        mapping["code"],
                        mapping["unit"],
                        mapping["basis"],
                        _json(mapping),
                    ),
                )
                db.executemany(
                    "INSERT INTO nutrient_mapping_sources VALUES (?, ?, ?)",
                    [(sid, position, x) for x in mapping["source_ids"]],
                )
        for (sid, language), translation in sorted(translations.items()):
            if (
                sid not in published_ids
                or translation["translation_status"] in {"draft", "outdated"}
                or translation["based_on_content_revision"] != published_revisions[sid]
            ):
                continue
            db.execute(
                "INSERT INTO translations VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    sid,
                    language,
                    translation["name"],
                    translation["short_description"],
                    translation["translation_status"],
                    translation["based_on_content_revision"],
                    _json(translation),
                ),
            )
            db.executemany(
                "INSERT INTO localized_aliases VALUES (?, ?, ?)",
                [(sid, language, x) for x in translation.get("aliases", [])],
            )
            for position, section in enumerate(translation["sections"]):
                db.execute(
                    "INSERT INTO sections VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        sid,
                        language,
                        section["id"],
                        section["kind"],
                        position,
                        section["heading"],
                        section["text"],
                        section["evidence_certainty"],
                        _json(section),
                    ),
                )
                for ref_position, source_id in enumerate(
                    REFERENCE.findall(section["text"])
                ):
                    db.execute(
                        "INSERT INTO section_sources VALUES (?, ?, ?, ?, ?)",
                        (sid, language, section["id"], source_id, ref_position),
                    )
        for comment in catalog["comment"]:
            if comment["substance_id"] in published_ids:
                db.execute(
                    "INSERT INTO editorial_comments VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        comment["id"],
                        comment["substance_id"],
                        comment.get("section_id"),
                        comment["kind"],
                        comment["text"],
                        comment["author"],
                        comment["status"],
                        _json(comment),
                    ),
                )
                db.executemany(
                    "INSERT INTO comment_sources VALUES (?, ?)",
                    [(comment["id"], x) for x in comment["source_ids"]],
                )
        db.commit()
        if (
            db.execute("PRAGMA integrity_check").fetchone()[0] != "ok"
            or db.execute("PRAGMA foreign_key_check").fetchall()
        ):
            raise ValueError("Generated SQLite database failed integrity checks")
    finally:
        db.close()
    schema = {
        "schema_version": SCHEMA_VERSION,
        "definitions": {
            p.name: json.loads(p.read_text(encoding="utf-8"))
            for p in sorted((root / "schema").glob("*.schema.json"))
        },
    }
    schema_path = output / "schema.json"
    schema_path.write_text(
        json.dumps(schema, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    sha = _sha256(db_path)
    manifest = {
        "catalog_version": version,
        "schema_version": SCHEMA_VERSION,
        "min_app_schema_version": SCHEMA_VERSION,
        "generated_at": generated_at,
        "substance_count": len(published),
        "source_count": len(catalog["source"]),
        "database_file": db_path.name,
        "db_url": base_url.rstrip("/") + "/" + db_path.name,
        "sha256": sha,
        "schema_url": base_url.rstrip("/") + "/schema.json",
        "schema_sha256": _sha256(schema_path),
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    names = ["opensupplementdb.sqlite", "schema.json", "manifest.json"]
    (output / "checksums.sha256").write_text(
        "".join(f"{_sha256(output / name)}  {name}\n" for name in names),
        encoding="utf-8",
    )
    (output / "release-notes.md").write_text(
        f"# OpenSupplementDB {version}\n\nSchema: {SCHEMA_VERSION}  \nSubstances: {len(published)}  \nSources: {len(catalog['source'])}\n",
        encoding="utf-8",
    )
    return manifest
