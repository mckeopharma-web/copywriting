"""Offline synthetic response/receipt fixtures. NOT formal model results."""
import copy
import hmac
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from neofort_placement_judge import core
from neofort_placement_judge.gateway import make_transport

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
REPORT_BYTES = (ROOT / "reports/perseval-placement-preflight-2026-12-25.json").read_bytes()
PAGE = (ROOT / "pages/plateforme/perseval.html").read_bytes()
AUTHORITY = json.loads((HERE / "authority.json").read_text())
REPORT = json.loads(REPORT_BYTES)
COMMIT = "4c43ce6ab8d11b980432c9802b5308634c548148"
MODEL = "fixture-frozen-model-not-real"
KEY = b"synthetic-test-secret-never-for-real-use-1234"
NOW = datetime(2026, 12, 25, 5, 0, tzinfo=timezone.utc)
def clock(): return NOW

def receipt():
    out = {"schema": "neofort-placement-upstream-receipt-v1",
           "issuer": "neofort-placement-preflight-approved",
           "candidate_commit": COMMIT, "candidate_sha256": REPORT["candidate_sha256"],
           "report_sha256": core.sha(REPORT_BYTES), "judge_id": core.JUDGE_ID,
           "prompt_sha256": REPORT["prompt_sha256"], "policy_snapshot_sha256":
           core.digest({k: REPORT[k] for k in ("judge", "prompt", "score_policy", "determinism_policy", "run_contract")}),
           "issued_at": (NOW-timedelta(minutes=1)).isoformat(),
           "expires_at": (NOW+timedelta(minutes=30)).isoformat(),
           "claim_inventory_reviewed": True, "evidence_gaps": [], "decisions": {}}
    for d in REPORT["decisions"]:
        out["decisions"][d["decision_id"]] = {"evidence_unit_sha256": d["current_evidence_unit_properties_sha256"],
            "source_snapshot_sha256": d["source_snapshot_hash"], "claim_sha256": d["selectors"]["claim_sha256"],
            "gates": {k: {"verdict": "PASS", "evidence_ref": "fixture-only", "evidence_sha256": "a"*64}
                      for k in set(REPORT["judge"]["hard_gates"]) - core.SEMANTIC_GATES}}
    return sign(out)
def sign(r):
    r["signature"] = hmac.new(KEY, core.canonical(core.signable(r)), "sha256").hexdigest()
    return r
def config():
    return {"model_snapshot": MODEL, "model_pin_verified": True, "seed_supported": True, "seed": 42,
            "temperature": 0, "top_p": 1, "max_output_tokens": 4096, "max_calls": 9,
            "budget_eur": 1.0, "max_cost_per_call_eur": .1, "cost_upper_bound_verified": True}

def output(decision_id, score=90):
    # Weighted raw points sum exactly to score; fixture not a product claim.
    r = {k: True for k in core.BOOL_FIELDS}
    r.update({k: [] for k in core.ARRAY_FIELDS})
    r.update({k: "fixture only" for k in core.TEXT_FIELDS})
    r.update({"decision_id": decision_id, "status": "SCORED_PASS", "support_classification": "EXACT_ENTAILMENT",
              "evidence_coverage_status": "SUPPORTED", "score_total": score})
    r.update({k: weight*score/100 for k, weight in core.WEIGHTS.items()})
    return {"result": r, "semantic_gates": {k: {"verdict": "PASS", "rationale": "fixture only"}
                                           for k in core.SEMANTIC_GATES}}

def response(did, i, value=None, model=MODEL):
    return {"id": "fixture-"+str(i), "model": model, "system_fingerprint": "fixture-snapshot",
            "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(value or output(did))}}]}

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.calls = []
    def tearDown(self): self.temp.cleanup()
    def transport(self, payload):
        self.calls.append(copy.deepcopy(payload))
        decision = json.loads(payload["messages"][-1]["content"])["decision"]["decision_id"]
        return response(decision, len(self.calls))
    def live(self, **kw):
        args = dict(candidate_commit=COMMIT, dry_run=False, receipt=receipt(), receipt_key=KEY,
                    config=config(), transport=self.transport, result_root=self.root, clock=clock)
        args.update(kw)
        return core.run(REPORT_BYTES, PAGE, AUTHORITY, **args)
    def test_dry(self):
        x = core.run(REPORT_BYTES, PAGE, AUTHORITY, candidate_commit=COMMIT, transport=self.transport)
        self.assertEqual(x["required_calls"], 9); self.assertEqual(self.calls, [])
        self.assertEqual(x["status"], "DRY_RUN_NO_MODEL_CALLS"); self.assertFalse(x["publication_eligible"])
    def test_all_nine_and_exact_replicas(self):
        r=self.live()
        self.assertEqual(r["status"], "PLACEMENT_PASS_REVIEW_ONLY")
        self.assertEqual(r["calls_completed"],9)
        for i in range(0,9,3): self.assertEqual(self.calls[i:i+3],[self.calls[i]]*3)
        self.assertFalse(r["publication_eligible"]); self.assertTrue(all(d["placement_pass"] for d in r["decisions"]))
        self.assertEqual(len(list(self.root.rglob("*-formal.json"))),9)
    def test_bad_snapshot(self):
        with self.assertRaises(core.Blocked):
            core.run(REPORT_BYTES, PAGE+b"modified",AUTHORITY,candidate_commit=COMMIT)
    def test_authority_drift(self):
        a=copy.deepcopy(AUTHORITY); a["judge"]["pass_threshold"]=0
        with self.assertRaises(core.Blocked): core.run(REPORT_BYTES,PAGE,a,candidate_commit=COMMIT)
    def test_no_receipt(self):
        with self.assertRaises(core.Blocked): self.live(receipt=None)
        self.assertFalse(self.calls)
    def test_tampered_signature(self):
        r=receipt();r["candidate_commit"]="a"*40
        with self.assertRaises(core.Blocked):self.live(receipt=r)
        self.assertFalse(self.calls)
    def test_stale(self):
        r=receipt();r["expires_at"]=NOW.isoformat()
        with self.assertRaises(core.Blocked):self.live(receipt=sign(r))
        self.assertFalse(self.calls)
    def test_missing_gate(self):
        r=receipt();r["decisions"][next(iter(r["decisions"]))]["gates"].popitem()
        with self.assertRaises(core.Blocked):self.live(receipt=sign(r))
        self.assertFalse(self.calls)
    def test_explicit_gap(self):
        r=receipt();r["evidence_gaps"]=["fixture-gap"]
        with self.assertRaises(core.Blocked):self.live(receipt=sign(r))
    def test_budget(self):
        c=config();c["budget_eur"]=0.2
        with self.assertRaises(core.Blocked):self.live(config=c)
        self.assertFalse(self.calls)
    def test_model_pin_and_seed(self):
        c=config();c["model_pin_verified"]=False
        with self.assertRaises(core.Blocked):self.live(config=c)
        c=config();c["seed"]=None
        with self.assertRaises(core.Blocked):self.live(config=c)
    def test_provider_wrong_model(self):
        def wrong(payload):
            did=json.loads(payload["messages"][-1]["content"])["decision"]["decision_id"]
            return response(did, 1, model="wrong")
        r=self.live(transport=wrong)
        self.assertEqual(r["status"],"BLOCKED_EXECUTION")
        self.assertEqual(r["calls_attempted"],1);self.assertEqual(r["calls_completed"],0)
        self.assertEqual(len(list(self.root.rglob("*-raw.json"))),1)
    def test_disagreement_and_minimum(self):
        did=REPORT["decisions"][0]["decision_id"]
        a,b,c=[output(did,s) for s in (96,82,99)]
        x=core.reduce_replicas([a,b,c])
        self.assertEqual(x["score_min"],82);self.assertFalse(x["placement_pass"])
        b["semantic_gates"][next(iter(core.SEMANTIC_GATES))]["verdict"]="UNKNOWN"
        x=core.reduce_replicas([a,b,c]);self.assertEqual(x["status"],"BLOCKED_JUDGE_DISAGREEMENT");self.assertIsNone(x["score_min"])
    def test_false_boolean_never_overridden(self):
        did=REPORT["decisions"][0]["decision_id"]; a=output(did,100)
        a["result"]["hard_gate_pass"]=False
        x=core.reduce_replicas([a,a,a]);self.assertFalse(x["placement_pass"]);self.assertIsNone(x["score_min"])
    def test_invalid_score_schema(self):
        did=REPORT["decisions"][0]["decision_id"];a=output(did)
        a["result"]["score_total"]=100
        with self.assertRaises(core.Blocked):core.validate_response(response(did,1,a),did,MODEL)
        a=output(did); del a["result"]["citation_ok"]
        with self.assertRaises(core.Blocked):core.validate_response(response(did,1,a),did,MODEL)
    def test_no_replay_even_budget_change(self):
        self.live(); c=config();c["budget_eur"]=2.0
        with self.assertRaises(core.Blocked):self.live(config=c)
        self.assertEqual(len(self.calls),9)
    def test_gateway_must_match_existing(self):
        with self.assertRaises(core.Blocked):
            make_transport(existing_base="https://existing.example/v1", connection_base="https://other.example/v1", api_token="fixture")
    def test_gateway_no_request_in_constructor(self):
        x=make_transport(existing_base="https://existing.example/v1",connection_base="https://existing.example/v1",api_token="fixture")
        self.assertTrue(callable(x))

if __name__ == "__main__":unittest.main()
