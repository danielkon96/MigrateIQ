from migrateiq.agent.tools import local_classify, local_price, local_profile
from migrateiq.intake import parse_dependencies, parse_inventory
from migrateiq.models import Assumptions, Revision, now
from migrateiq.orchestration import result, run_stages
from migrateiq.pricing.scenarios import IllustrativePrices, PriceProvider
from migrateiq.reports import publish
from migrateiq.review import confirm, preview
from migrateiq.security import LocalSafety, Principal, authorize
from migrateiq.storage import Conflict, Store


class AssessmentAPI:
    """Local POC application service. Hosted provider execution is not silently emulated."""

    def __init__(self, store: Store, prices: PriceProvider | None = None, safety=None,
                 branding: dict | None = None, limitations: list[str] | None = None,
                 approval_reason: str = "Explicit local revision approval"):
        self.store = store
        self.prices = prices or IllustrativePrices()
        self.safety = safety or LocalSafety()
        self.branding, self.limitations, self.approval_reason = branding, limitations, approval_reason

    def start(self, actor: Principal, raw: bytes, kind: str, dependencies: bytes | None, key: str,
              filename: str = "synthetic.csv") -> str:
        authorize(actor, "architect")
        inventory = parse_inventory(raw, kind, filename)
        if not inventory.workloads:
            raise ValueError("No accepted rows; correct input")
        self.safety.check(raw.decode("utf-8-sig"))
        dependency_model = parse_dependencies(dependencies, {w.id for w in inventory.workloads})
        revision = Revision(assessment_id="pending", owner=actor.subject, revision=1,
                            inventory=inventory, dependencies=dependency_model, assumptions=Assumptions.configured())
        if self.limitations is not None:
            revision.limitations = list(self.limitations)
        return self.store.create(actor.subject, key, revision, raw)

    def status(self, actor: Principal, aid: str) -> dict:
        authorize(actor, "architect")
        return self.store.state(aid, actor.subject)

    def run(self, actor: Principal, aid: str) -> Revision:
        authorize(actor, "architect")
        handlers = {"Profile": local_profile, "Classify": local_classify,
                    "Size & Price": lambda r: local_price(r, self.prices),
                    "Report": lambda r: self._report(r)}
        return run_stages(self.store, aid, actor.subject, handlers)

    def _report(self, revision: Revision) -> Revision:
        self.safety.check(revision.model_dump_json())
        publish.publish(self.store, revision, branding=self.branding)
        return revision

    def review(self, actor: Principal, aid: str) -> Revision:
        authorize(actor, "architect")
        return result(self.store, aid, actor.subject)

    def preview(self, actor: Principal, aid: str, version: int, change: dict) -> dict:
        authorize(actor, "architect")
        self.safety.check(str(change))
        return preview(self.store, aid, actor.subject, version, change)

    def confirm(self, actor: Principal, aid: str, token: str) -> int:
        authorize(actor, "architect")
        return confirm(self.store, aid, actor.subject, token)

    def approve(self, actor: Principal, aid: str, version: int):
        authorize(actor, "architect")
        revision = result(self.store, aid, actor.subject)
        if version != revision.revision:
            raise Conflict("Cannot approve stale revision")
        if self.status(actor, aid)["status"] != "completed":
            raise ValueError("Cannot approve an incomplete run")
        self.safety.check(revision.model_dump_json())
        approval = {"actor": actor.subject, "time": now(), "reason": self.approval_reason,
                    "before": "draft", "after": "approved", "revision": version}
        approved_view = revision.model_copy(deep=True)
        approved_view.audit.append(approval)
        publish.publish(self.store, approved_view, "approved", self.branding)
        with self.store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self.store._row(db, aid, actor.subject)
            if row["current"] != version:
                raise Conflict("Assessment changed during approval")
            state = self.store.state(aid, actor.subject)
            state["approval"] = approval
            db.execute("UPDATE assessments SET approved=? WHERE id=?", (version, aid))
            import json
            db.execute("UPDATE assessments SET state=? WHERE id=?", (json.dumps(state), aid))

    def download(self, actor: Principal, aid: str, version: int, kind: str, final: bool = True) -> bytes:
        authorize(actor, "architect")
        return publish.download(self.store, aid, actor.subject, version, kind, final)
