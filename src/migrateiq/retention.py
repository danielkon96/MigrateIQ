from datetime import datetime

from migrateiq.storage import Store


def cleanup(store: Store, at: datetime) -> list[str]:
    """Delete only expired assessment rows; no filesystem tree deletion."""
    deleted = []
    with store.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        rows = db.execute("SELECT id FROM assessments WHERE expires<=? AND "
                          "(lease_until IS NULL OR lease_until<=?)", (at.isoformat(), at.isoformat())).fetchall()
        for row in rows:
            aid = row["id"]
            for table in ("artifacts", "checkpoints", "revisions", "previews", "assessments"):
                db.execute(f"DELETE FROM {table} WHERE id=?", (aid,))
            deleted.append(aid)
    return deleted
