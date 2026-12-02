import hashlib
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from migrateiq.models import Revision, now


class Conflict(ValueError):
    pass


class Store:
    """Local transactional development store, not an Azure Blob emulator."""

    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS assessments (
                  id TEXT PRIMARY KEY, owner TEXT NOT NULL, request_key TEXT NOT NULL,
                  input_hash TEXT NOT NULL, current INTEGER NOT NULL, approved INTEGER,
                  expires TEXT NOT NULL, raw BLOB NOT NULL, state TEXT NOT NULL,
                  lease_until TEXT, UNIQUE(owner,request_key));
                CREATE TABLE IF NOT EXISTS revisions (
                  id TEXT, revision INTEGER, payload TEXT NOT NULL, PRIMARY KEY(id,revision));
                CREATE TABLE IF NOT EXISTS checkpoints (
                  id TEXT, revision INTEGER, stage TEXT, payload TEXT, PRIMARY KEY(id,revision,stage));
                CREATE TABLE IF NOT EXISTS artifacts (
                  id TEXT, revision INTEGER, format TEXT, status TEXT, data BLOB, sha256 TEXT,
                  PRIMARY KEY(id,revision,format,status));
                CREATE TABLE IF NOT EXISTS previews (
                  token TEXT PRIMARY KEY, id TEXT, revision INTEGER, owner TEXT, payload TEXT,
                  expires TEXT, used INTEGER DEFAULT 0);
            """)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=30)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def _row(self, db, aid: str, owner: str):
        row = db.execute("SELECT * FROM assessments WHERE id=?", (aid,)).fetchone()
        if row is None:
            raise KeyError("Assessment not found")
        if row["owner"] != owner:
            raise PermissionError("Assessment access denied")
        if row["expires"] <= now():
            raise ValueError("Assessment expired; generate a new synthetic run")
        return row

    def create(self, owner: str, key: str, revision: Revision, raw: bytes) -> str:
        if not key or len(key) > 128:
            raise ValueError("Idempotency key must be 1..128 characters")
        digest = hashlib.sha256(raw + revision.inventory.model_dump_json().encode()
                                + revision.dependencies.model_dump_json().encode()
                                + revision.assumptions.model_dump_json().encode()).hexdigest()
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute("SELECT * FROM assessments WHERE owner=? AND request_key=?", (owner, key)).fetchone()
            if existing:
                self._row(db, existing["id"], owner)
                if existing["input_hash"] != digest:
                    raise Conflict("Idempotency key reused with different input")
                return existing["id"]
            aid = uuid4().hex
            revision = revision.model_copy(update={"assessment_id": aid, "owner": owner})
            state = json.dumps({"status": "queued", "revision": 1, "stages": {}, "updated": now()})
            expiry = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()
            db.execute("INSERT INTO assessments VALUES (?,?,?,?,?,?,?,?,?,?)",
                       (aid, owner, key, digest, 1, None, expiry, raw, state, None))
            db.execute("INSERT INTO revisions VALUES (?,?,?)", (aid, 1, revision.model_dump_json()))
            return aid

    def get(self, aid: str, owner: str, revision: int | None = None) -> Revision:
        with self.connect() as db:
            row = self._row(db, aid, owner)
            version = revision or row["current"]
            value = db.execute("SELECT payload FROM revisions WHERE id=? AND revision=?", (aid, version)).fetchone()
            if value is None:
                raise KeyError("Revision not found")
            return Revision.model_validate_json(value[0])

    def state(self, aid: str, owner: str) -> dict:
        with self.connect() as db:
            row = self._row(db, aid, owner)
            return {**json.loads(row["state"]), "current": row["current"], "approved": row["approved"],
                    "expires": row["expires"]}

    def append(self, revision: Revision, expected: int, preview_token: str | None = None):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self._row(db, revision.assessment_id, revision.owner)
            if row["current"] != expected or revision.revision != expected + 1:
                raise Conflict("Stale revision: refresh review and preview again")
            if preview_token is not None:
                preview = db.execute("SELECT * FROM previews WHERE token=?", (preview_token,)).fetchone()
                if not preview or preview["used"] or preview["expires"] <= now():
                    raise Conflict("Preview expired or already used")
                if (preview["id"], preview["owner"], preview["revision"]) != (
                        revision.assessment_id, revision.owner, expected):
                    raise PermissionError("Preview does not belong to this revision")
                db.execute("UPDATE previews SET used=1 WHERE token=?", (preview_token,))
            db.execute("INSERT INTO revisions VALUES (?,?,?)",
                       (revision.assessment_id, revision.revision, revision.model_dump_json()))
            state = json.dumps({"status": "queued", "revision": revision.revision, "stages": {}, "updated": now()})
            db.execute("UPDATE assessments SET current=?,approved=NULL,state=?,lease_until=NULL WHERE id=?",
                       (revision.revision, state, revision.assessment_id))

    def claim(self, aid: str, owner: str):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self._row(db, aid, owner)
            if row["lease_until"] and row["lease_until"] > now():
                raise Conflict("Run already executing; poll status")
            lease = (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat()
            db.execute("UPDATE assessments SET lease_until=? WHERE id=?", (lease, aid))
            return row["current"]

    def checkpoint(self, aid: str, owner: str, version: int, stage: str, payload: Revision, state: dict):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self._row(db, aid, owner)
            if row["current"] != version:
                raise Conflict("Run superseded; discard stale computation")
            db.execute("INSERT OR REPLACE INTO checkpoints VALUES (?,?,?,?)",
                       (aid, version, stage, payload.model_dump_json()))
            db.execute("UPDATE assessments SET state=? WHERE id=?", (json.dumps(state), aid))

    def latest_checkpoint(self, aid: str, owner: str, stage: str) -> Revision | None:
        with self.connect() as db:
            row = self._row(db, aid, owner)
            item = db.execute("SELECT payload FROM checkpoints WHERE id=? AND revision=? AND stage=?",
                              (aid, row["current"], stage)).fetchone()
            return Revision.model_validate_json(item[0]) if item else None

    def release(self, aid: str, owner: str, version: int):
        with self.connect() as db:
            self._row(db, aid, owner)
            db.execute("UPDATE assessments SET lease_until=NULL WHERE id=? AND current=?", (aid, version))

    def put_artifact(self, rev: Revision, kind: str, status: str, data: bytes):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self._row(db, rev.assessment_id, rev.owner)
            if row["current"] != rev.revision:
                raise Conflict("Cannot publish superseded revision")
            digest = hashlib.sha256(data).hexdigest()
            db.execute("INSERT OR REPLACE INTO artifacts VALUES (?,?,?,?,?,?)",
                       (rev.assessment_id, rev.revision, kind, status, data, digest))
            return digest


class BlobArchive:
    """Immutable Azure staging primitive; cloud activation requires external validation."""

    def __init__(self, container):
        self.container = container

    def stage(self, assessment_id: str, revision: int, filename: str, data: bytes):
        if not assessment_id.isalnum() or revision < 1 or filename not in ("inventory.csv", "dependencies.csv"):
            raise ValueError("Invalid authorized staging reference")
        name = f"{assessment_id}/r{revision}/{filename}"
        self.container.upload_blob(name=name, data=data, overwrite=False)
        return name
