#!/usr/bin/env python3
"""Deterministic SaaS landing-page structural contract; no evidence admission."""
import argparse, hashlib, json
from html.parser import HTMLParser
from pathlib import Path

VOID = set("area base br col embed hr img input link meta param source track wbr".split())
class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.a, self.parent, self.children = tag, dict(attrs), parent, []
class DOM(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.root=Node("root",[]); self.stack=[self.root]
        self.feed(Path(path).read_text(encoding="utf-8")); self.close()
        if len(self.stack)!=1: raise ValueError("unclosed tags")
    def handle_starttag(self, tag, attrs):
        if len(dict(attrs))!=len(attrs): raise ValueError("duplicate attribute")
        n=Node(tag,attrs,self.stack[-1]); self.stack[-1].children.append(n)
        if tag not in VOID: self.stack.append(n)
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID: self.handle_endtag(tag)
    def handle_endtag(self, tag):
        if tag in VOID: return
        if self.stack[-1].tag!=tag: raise ValueError("unexpected close tag "+tag)
        self.stack.pop()
def walk(n):
    yield n
    for c in n.children: yield from walk(c)
def path(n, root):
    out=[]
    while n is not root and n is not None:
        out.append((n.tag,n.a.get("data-component"),n.a.get("id") if n.tag=="section" else None))
        n=n.parent
    if n is None: raise ValueError("node outside expected root")
    return list(reversed(out))
def snapshot(filename):
    d=DOM(filename).root
    nodes=list(walk(d))
    ids=[n.a["id"] for n in nodes if "id" in n.a]
    if len(set(ids))!=len(ids): raise ValueError("duplicate id")
    mains=[n for n in nodes if n.tag=="main" and n.a.get("data-component")=="landing-page"]
    if len(mains)!=1: raise ValueError("expected one main")
    main=mains[0]
    sections=[]
    for s in [n for n in nodes if n.tag=="section"]:
        nested=list(walk(s))
        if sum(n.tag=="section" for n in nested)!=1: raise ValueError("nested section")
        if s.parent.parent is not main: raise ValueError("wrong section hierarchy")
        slots=[n.a["data-evidence-slot"] for n in nested if "data-evidence-slot" in n.a]
        graph=[n.a["data-graph-slot"] for n in nested if "data-graph-slot" in n.a]
        cta=[n.a["data-cta"] for n in nested if "data-cta" in n.a]
        components=[n.a["data-component"] for n in nested if "data-component" in n.a]
        component_paths=[path(n,s) for n in nested if "data-component" in n.a or "data-cta" in n.a or "data-evidence-slot" in n.a or "data-graph-slot" in n.a]
        if len(slots)!=1 or len(graph)>1: raise ValueError("slot cardinality")
        sections.append({"id":s.a.get("id"),"role":s.a.get("data-section-role"),"major_components":components,"evidence_slot":slots[0],"graph_slot":graph[0] if graph else None,"cta_slots":cta,"hierarchy":component_paths})
    navigation_nodes=[n for n in nodes if n.tag=="nav" and n.a.get("aria-label")=="Page navigation"]
    if len(navigation_nodes)!=1: raise ValueError("missing navigation")
    nav=[n.a.get("href") for n in walk(navigation_nodes[0]) if n.tag=="a"]
    for n in nodes:
        if n.tag=="a" and (n.a.get("href") or "").startswith("#") and n.a["href"][1:] not in ids: raise ValueError("unresolved anchor "+n.a["href"])
    top=[n.a.get("data-cta") for n in nodes if n.a.get("data-cta")=="header-docs"]
    footer=[n for n in nodes if n.tag=="footer" and n.a.get("data-component")=="site-footer"]
    if len(top)!=1 or len(footer)!=1: raise ValueError("header/footer contract")
    refs=[n for n in nodes if n.tag=="details" and n.a.get("data-reference-status")]
    for r in refs:
        if r.parent.a.get("data-evidence-slot") is None: raise ValueError("reference outside slot")
        if r.a["data-reference-status"]!="DOCUMENTATION_ONLY_NOT_ADMITTED_EU": raise ValueError("unverified evidence status")
        descendants=list(walk(r))
        if not any(n.a.get("class")=="lp-evidence-bubble-scroll" for n in descendants): raise ValueError("missing reference card")
        if not any(n.tag=="a" and (n.a.get("href") or "").startswith("https://") for n in descendants): raise ValueError("missing source URL")
    return {"sections":sections,"navigation":nav,"header_cta":top[0],"documentation_reference_count":len(refs),"sha256":hashlib.sha256(Path(filename).read_bytes()).hexdigest()}
def validate(reference,candidate,contract_path):
    c=json.loads(Path(contract_path).read_text()); r=snapshot(reference); a=snapshot(candidate)
    def summary(s): return [{k:v for k,v in x.items() if k!="hierarchy"} for x in s["sections"]]
    structure_hash=hashlib.sha256(json.dumps(r["sections"],sort_keys=True,separators=(",",":")).encode()).hexdigest()
    checks={"reference_hash_locked":r["sha256"]==c["reference_html_sha256"],"reference_structure_hash_locked":structure_hash==c["reference_structure_sha256"],"reference_equals_contract":summary(r)==c["ordered_sections"],"candidate_equals_contract":summary(a)==c["ordered_sections"],"reference_and_candidate_topology_equal":r["sections"]==a["sections"],"section_count":len(r["sections"])==len(a["sections"])==c["section_count"],"navigation":r["navigation"]==a["navigation"]==c["navigation"],"header_cta":r["header_cta"]==a["header_cta"]==c["header_cta"]}
    return {"status":"PASS" if all(checks.values()) else "FAIL","scope":"STRUCTURE_ONLY_NOT_DEVICEV_ADMISSION","checks":checks,"reference_sha256":r["sha256"],"candidate_sha256":a["sha256"],"section_count":len(a["sections"]),"documentation_reference_count":a["documentation_reference_count"]}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--reference",default="templates/saas-landing-page/v1/mickael-umt.com.html")
    p.add_argument("--candidate",default="reviews/videos/nadia/mickael-umt.com.html")
    p.add_argument("--contract",default="contracts/saas-landing-page-v1.json")
    p.add_argument("--report")
    a=p.parse_args()
    res=validate(a.reference,a.candidate,a.contract)
    report=json.dumps(res,indent=2)+"\n"
    if a.report: Path(a.report).write_text(report)
    print(report,end="")
    raise SystemExit(0 if res["status"]=="PASS" else 1)
