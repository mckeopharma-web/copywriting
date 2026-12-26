"""Airflow handoff candidate — NeoFort placement judge, manual shadow mode.

Copy the package into etl/services/mysite/neofort_placement_judge/ and this DAG
into dags/mysite/ in the actual Airflow repository, then use its normal CI/CD.
"""
from datetime import timedelta
from etl.kernel import airflow_compat as af
from etl.kernel.airflow_compat import Param
from etl.kernel.pipeline import pipeline, step

with pipeline(
    "neofort_placement_judge",
    context="knowledge",
    doc=__doc__,
    display="NeoFort · juge de placement (ombre, fail-closed)",
    schedule=None,
    tags=["neofort", "mysite", "copywriting", "llm", "read-only"],
    params={
        "bundle_id": Param("", type="string", title="Identifiant du dossier d'entrée autorisé"),
        "candidate_commit": Param("", type="string", title="Commit GitHub immuable de la page"),
        "dry_run": Param(True, type="boolean", title="Simulation sans aucun appel modèle"),
        "max_llm_calls": Param(9, type="integer", minimum=0, maximum=9),
        "budget_eur": Param(0.0, type="number", minimum=0),
    },
    max_active_runs=1,
    retries=0,
    execution_timeout=timedelta(minutes=30),
    is_paused_upon_creation=True,
):
    @step("Valider et juger le placement en mode ombre")
    def evaluate(params=None) -> dict:
        from pathlib import Path
        import json
        import re
        from etl.kernel.bridges import CursorStore
        from etl.kernel.settings import text
        from etl.services.mysite.neofort_placement_judge.core import Blocked, run
        from etl.services.mysite.neofort_placement_judge.gateway import make_transport
        params = params or {}
        bundle_id = str(params.get("bundle_id", ""))
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,80}", bundle_id):
            raise Blocked("invalid bundle id")
        root = CursorStore().path.parent / "mysite" / "placement-judge"
        inbox = (root / "inbox").resolve()
        bundle = (inbox / bundle_id).resolve()
        if bundle.parent != inbox:
            raise Blocked("bundle escapes trusted intake")
        def read(name, limit):
            path = bundle / name
            if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
                raise Blocked("missing or oversized input: " + name)
            return path.read_bytes()
        from etl.services.mysite.neofort_placement_judge import core
        authority = json.loads(Path(core.__file__).with_name("authority.json").read_text())
        report = read("preflight.json", 2*1024*1024)
        page = read("candidate.html", 2*1024*1024)
        commit = params.get("candidate_commit", "")
        if params.get("dry_run", True):
            return run(report, page, authority, candidate_commit=commit, dry_run=True)
        if params.get("max_llm_calls", 0) <= 0 or params.get("budget_eur", 0) <= 0:
            raise Blocked("live call/cost budget not explicitly authorized")
        # These trusted Connection values are configured by the operator, not DAG-run input.
        conn = af.BaseHook.get_connection("neofort_placement_llm")
        secret = af.BaseHook.get_connection("neofort_placement_receipt").password
        extra = conn.extra_dejson
        base = text("AI_ROUTER_BASE_URL") or text("AI_GATEWAY_BASE_URL")
        transport = make_transport(existing_base=base, connection_base=extra.get("base_url"),
                                   api_token=conn.password, timeout=90)
        config = {k: extra.get(k) for k in ("model_snapshot", "model_pin_verified",
                 "seed_supported", "seed", "max_output_tokens", "max_cost_per_call_eur",
                 "cost_upper_bound_verified")}
        config.update({"temperature": 0, "top_p": 1, "max_calls": params["max_llm_calls"],
                       "budget_eur": params["budget_eur"]})
        result = run(report, page, authority, candidate_commit=commit,
                     dry_run=False, receipt=json.loads(read("upstream-receipt.json", 2*1024*1024)),
                     receipt_key=(secret or "").encode(), config=config, transport=transport,
                     result_root=root / "results")
        # Task fails on an unresolved formal review; full receipts remain in the bridge storage.
        if result["status"] != "PLACEMENT_PASS_REVIEW_ONLY":
            raise Blocked("placement blocked; see immutable execution " + result["execution_sha256"])
        return {k: result[k] for k in ("status", "candidate_commit", "candidate_sha256",
                "execution_sha256", "required_calls", "calls_attempted", "calls_completed", "publication_eligible")}
    evaluate()
