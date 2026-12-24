"""Deterministic EGIA v2 artifact checks. Run: python scripts/validate-egia-v2.py [repo root]. Requires jsonschema."""
import json, sys, pathlib, math, xml.etree.ElementTree as ET
from html.parser import HTMLParser
import jsonschema
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else ".")
p=root/"avatars/perseval/v2"
obj=json.loads((p/"perseval.json").read_text())
schema=json.loads((root/"contracts/egia-avatar-v2.schema.json").read_text())
jsonschema.Draft202012Validator.check_schema(schema)
v=jsonschema.Draft202012Validator(schema,format_checker=jsonschema.FormatChecker())
v.validate(obj)
def eq(x,e):
    if x is None: assert e.get("nil")=="true" and not len(e)
    elif isinstance(x,dict):
        assert list(x)==[c.tag for c in e]; [eq(x[c.tag],c) for c in e]
    elif isinstance(x,list):
        assert len(x)==len(e) and all(c.tag=="item" for c in e)
        [eq(a,c) for a,c in zip(x,e)]
    else: assert e.text==str(x), (e.tag,e.text,x)
eq(obj,ET.parse(p/"perseval.xml").getroot())
source_ids={s["id"] for s in obj["sources"]}
candidate_ids={c["id"] for c in obj["candidates"]}
assert len(source_ids)==len(obj["sources"]) and len(candidate_ids)==len(obj["candidates"])
assert obj["selected_candidate"] in candidate_ids
def walk(x):
    if isinstance(x,dict):
        if "source_refs" in x: assert set(x["source_refs"])<=source_ids
        if x.get("status")=="NOT_EVIDENCED": assert x.get("value") is None
        for y in x.values(): walk(y)
    elif isinstance(x,list):
        for y in x: walk(y)
walk(obj)
weights=obj["score_contract"]["weights"]; assert sum(weights.values())==100
for c in obj["candidates"]:
    crit=c["score"]["criteria"]; covered=sum(weights[k] for k,n in crit.items() if n is not None)
    assert c["score"]["coverage_weight"]==covered
    if covered<100: assert c["score"]["weighted_score"] is None
    else: assert math.isclose(c["score"]["weighted_score"],sum(weights[k]*n/100 for k,n in crit.items()))
    if c["buyer_confidence"]=="NONE_DIRECT":
        assert c["economics"]["observed_wtp"]["value"] is None and c["economics"]["approved_budget"]["value"] is None
    q=c["economics"]["scenario"]
    if q is not None:
        assert q["target_minutes"]<=q["baseline_minutes"]
        assert abs(q["baseline_monthly_labor_eur"]-q["cases_per_month"]*q["baseline_minutes"]/60*q["loaded_eur_per_hour"])<=0.011
        assert abs(q["gross_capacity_value_eur"]-q["cases_per_month"]*(q["baseline_minutes"]-q["target_minutes"])/60*q["loaded_eur_per_hour"])<=0.011
    assert c["contradictory_evidence"]
for k in ["primary_buyer_roles","secondary","defer","public_only"]: assert set(obj["discovery_plan"][k])<=candidate_ids
assert obj["discovery_plan"]["operational_user"] in candidate_ids
class HTMLCheck(HTMLParser):
    def __init__(self): super().__init__();self.ids=set();self.hrefs=[];self.disclosures=0;self.details=0
    def handle_starttag(self,t,a):
        d=dict(a)
        if "id" in d: assert d["id"] not in self.ids;self.ids.add(d["id"])
        if t=="a" and d.get("href","").startswith("#"):self.hrefs.append(d["href"][1:])
        if t=="details":self.details+=1
        if "lp-evidence-bubble-scroll" in d.get("class","").split():self.disclosures+=1
parser=HTMLCheck();parser.feed((p/"perseval.html").read_text())
assert all(x in parser.ids for x in parser.hrefs)
assert all("candidate-"+x in parser.ids for x in candidate_ids)
assert parser.disclosures>0 and parser.details>=parser.disclosures
from copy import deepcopy
bad=deepcopy(obj);bad["candidates"][0]["score"]["weighted_score"]=90
assert not v.is_valid(bad)
bad=deepcopy(obj);del bad["candidates"][0]["buying_unit"]["budget_holder"]
assert not v.is_valid(bad)
bad=deepcopy(obj);bad["candidates"][0]["economics"]["observed_wtp"]["value"]="1000"
assert not v.is_valid(bad)
print(f"PASS schema + negatives, XML equivalence, references, score null/coverage, economic arithmetic, HTML {len(candidate_ids)} profiles and {parser.disclosures} disclosures")
