"""Validate all Matrix EGIA v2 review artifacts; requires jsonschema.
Run: python scripts/validate-matrix-egia-v2.py [repository root].
No network or write side effects.
"""
import json, sys, pathlib, math, xml.etree.ElementTree as ET
from html.parser import HTMLParser
from copy import deepcopy
import jsonschema

root = pathlib.Path(sys.argv[1] if len(sys.argv)>1 else ".")
folder = root / "avatars/matrix/v2"
schema = json.loads((root / "contracts/egia-avatar-v2.schema.json").read_text())
jsonschema.Draft202012Validator.check_schema(schema)
v = jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())
plans = json.loads((folder / "payment-plans.json").read_text())
expected = {"matrix":"technical-operations","matrix-workspace":"communication-operations","matrix-seat":"independent-consultant"}

def eq(x,e):
    if x is None:
        assert e.get("nil") == "true" and not len(e)
    elif isinstance(x,dict):
        assert list(x) == [c.tag for c in e]
        for c in e: eq(x[c.tag],c)
    elif isinstance(x,list):
        assert len(x)==len(e) and all(c.tag=="item" for c in e)
        for a,c in zip(x,e): eq(a,c)
    else:
        assert e.text==str(x), (e.tag,e.text,x)

def walk(x):
    if isinstance(x,dict):
        yield x
        for y in x.values(): yield from walk(y)
    elif isinstance(x,list):
        for y in x: yield from walk(y)

class HTMLCheck(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids=set();self.hrefs=[];self.disclosures=0;self.details=0
        self.text=[];self.noindex=False
    def handle_starttag(self,t,a):
        d=dict(a)
        if "id" in d:
            assert d["id"] not in self.ids
            self.ids.add(d["id"])
        if t=="a" and d.get("href","").startswith("#"):self.hrefs.append(d["href"][1:])
        if t=="details":self.details+=1
        if t=="meta" and d.get("name")=="robots":self.noindex="noindex" in d.get("content","")
        if "lp-evidence-bubble-scroll" in d.get("class","").split():self.disclosures+=1
    def handle_data(self,data):self.text.append(data)

def validate_refs(obj):
    source_ids={s["id"] for s in obj["sources"]}
    candidate_ids={c["id"] for c in obj["candidates"]}
    assert len(source_ids)==len(obj["sources"]) and len(candidate_ids)==len(obj["candidates"])
    assert obj["selected_candidate"] in candidate_ids
    for node in walk(obj):
        if "source_refs" in node: assert set(node["source_refs"])<=source_ids
        if node.get("status")=="NOT_EVIDENCED": assert node.get("value") is None
    d=obj["discovery_plan"]
    for k in ["primary_buyer_roles","secondary","defer","public_only"]:assert set(d[k])<=candidate_ids
    assert d["operational_user"] in candidate_ids
    return candidate_ids

def validate_economics(obj):
    weights=obj["score_contract"]["weights"]
    assert sum(weights.values())==100
    for c in obj["candidates"]:
        criteria=c["score"]["criteria"]; assert set(criteria)==set(weights)
        covered=sum(weights[k] for k,n in criteria.items() if n is not None)
        assert c["score"]["coverage_weight"]==covered
        if covered<100: assert c["score"]["weighted_score"] is None
        else: assert math.isclose(c["score"]["weighted_score"],sum(weights[k]*n/100 for k,n in criteria.items()))
        if c["buyer_confidence"]=="NONE_DIRECT":
            assert c["economics"]["observed_wtp"]["value"] is None
            assert c["economics"]["approved_budget"]["value"] is None
        q=c["economics"]["scenario"]
        if q is not None:
            assert q["target_minutes"]<=q["baseline_minutes"]
            assert math.isclose(q["baseline_monthly_labor_eur"],q["cases_per_month"]*q["baseline_minutes"]/60*q["loaded_eur_per_hour"],abs_tol=.011)
            assert math.isclose(q["gross_capacity_value_eur"],q["cases_per_month"]*(q["baseline_minutes"]-q["target_minutes"])/60*q["loaded_eur_per_hour"],abs_tol=.011)
        assert c["contradictory_evidence"]

def negatives(obj):
    bad=deepcopy(obj);bad["candidates"][0]["score"]["weighted_score"]=90
    assert not v.is_valid(bad)
    bad=deepcopy(obj);del bad["candidates"][0]["buying_unit"]["budget_holder"]
    assert not v.is_valid(bad)
    bad=deepcopy(obj);bad["candidates"][0]["economics"]["observed_wtp"]["value"]="1000"
    assert not v.is_valid(bad)
    bad=deepcopy(obj);bad["fields"]["commercial"]["willingness_to_pay"]["source_refs"]=["S999"]
    try: validate_refs(bad)
    except AssertionError: pass
    else: raise AssertionError("Missing source not rejected")

assert len(plans["plans"])==3
assert {p["candidate_id"] for p in plans["plans"]}==set(expected.values())
seen=set()
for name, selected in expected.items():
    obj=json.loads((folder/(name+".json")).read_text())
    v.validate(obj)
    eq(obj,ET.parse(folder/(name+".xml")).getroot())
    ids=validate_refs(obj)
    validate_economics(obj)
    negatives(obj)
    assert obj["status"]=="REVIEW_ONLY" and obj["decision"]["publication"]=="BLOCKED"
    assert obj["selected_candidate"]==selected and obj["fields"]["commercial"]["willingness_to_pay"]["value"] is None
    assert obj["id"] not in seen;seen.add(obj["id"])
    p=next(x for x in plans["plans"] if x["candidate_id"]==selected)
    assert p["annual_price_eur_ht"]==p["monthly_price_eur_ht"]*12
    assert p["annual_aggregate_credits"]==p["monthly_shared_credits"]*12
    assert p["observed_wtp"] is None and p["approved_budget"] is None and p["draft_private_pilot"] is True
    assert p["price_test_range_eur_ht_month"]["min"]<=p["monthly_price_eur_ht"]<=p["price_test_range_eur_ht_month"]["max"]
    assert math.isclose(p["break_even_at_50_eur_loaded_hour_minutes"],p["monthly_price_eur_ht"]/50*60)
    price=obj["fields"]["purchase_drivers"]["price_purchase_considerations"]
    assert price["status"]=="DOCUMENTED" and set(price["source_refs"])=={"S9"}
    assert p["monthly_subscription_plan"] in price["value"] and p["annual_subscription_plan"] in price["value"]
    assert f'{p["monthly_price_eur_ht"]} EUR HT/month' in price["value"]
    parser=HTMLCheck(); parser.feed((folder/(name+".html")).read_text());parser.close()
    assert parser.noindex and all(x in parser.ids for x in parser.hrefs)
    assert all("candidate-"+x in parser.ids for x in ids)
    assert parser.disclosures>0 and parser.details>=parser.disclosures
    body="".join(parser.text)
    for f in walk(obj["fields"]):
        if f.get("value") is not None:assert f["value"] in body, f["value"]
    print(f"PASS {name}: EGIA v2 schema, XML equivalence, references, negative tests, score null semantics, price parity, HTML field parity; {parser.disclosures} evidence disclosures.")
addon=plans["add_on"]
assert addon["annual_price_eur_ht"]==addon["monthly_price_eur_ht"]*12
assert addon["annual_aggregate_credits"]==addon["monthly_shared_credits"]*12
assert addon["requires_base_and_matching_billing_period"]
print("PASS 3 distinct full avatar canvases and 8 existing monthly/annual plan references; no buyer validation or publication claim.")
