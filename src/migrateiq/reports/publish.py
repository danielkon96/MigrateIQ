from migrateiq.models import Artifact, Revision
from migrateiq.reports import excel, word
from migrateiq.reports.view import export_view
from migrateiq.storage import Conflict, Store


def publish(store: Store, revision: Revision, status: str = "draft",
            branding: dict | None = None) -> list[Artifact]:
    view = export_view(revision, status, branding)
    result = []
    for kind, render in (("docx", word.render), ("xlsx", excel.render)):
        data = render(view)
        digest = store.put_artifact(revision, kind, status, data)
        result.append(Artifact(assessment_id=revision.assessment_id, revision=revision.revision,
                               format=kind, status=status, sha256=digest, size=len(data)))
    return result


def download(store: Store, aid: str, owner: str, version: int, kind: str, final: bool) -> bytes:
    if kind not in ("docx", "xlsx"):
        raise ValueError("Use docx or xlsx")
    with store.connect() as db:
        row = store._row(db, aid, owner)
        if row["current"] != version:
            raise Conflict("Artifact superseded; review current revision")
        if final and row["approved"] != version:
            raise PermissionError("Current revision approval required for final export")
        artifact = db.execute("SELECT data FROM artifacts WHERE id=? AND revision=? AND format=? AND status=?",
                              (aid, version, kind, "approved" if final else "draft")).fetchone()
        if artifact is None:
            raise ValueError("Artifact not generated; inspect run status and retry report stage")
        return artifact["data"]
