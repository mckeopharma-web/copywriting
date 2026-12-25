#!/usr/bin/env python3
"""Fail-closed review-candidate checks; does NOT grant publication approval."""
from pathlib import Path
from html.parser import HTMLParser
import argparse, hashlib, json, re, shutil, subprocess, sys, tempfile, unicodedata
ROOT=Path(__file__).resolve().parents[1]
PAGE=Path('pages/plateforme/perseval.html')
CONTRACT=Path('contracts/perseval-landing-review.json')

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sections=[]; self.nav=[]; self.ctas=[]; self.ids={}; self.hrefs=[]; self.citations=[]
        self.claims={}; self.section_text={}; self.active_claim=None; self.in_nav=False; self.section=None
        self.html={}; self.robots=None; self.payload=False
    def handle_starttag(self,tag,attributes):
        a=dict(attributes)
        if tag=='html': self.html=a
        if tag=='meta' and a.get('name')=='robots': self.robots=a.get('content')
        if a.get('id'): self.ids[a['id']]=self.ids.get(a['id'],0)+1
        if tag=='section': self.section=a.get('id'); self.sections.append(self.section); self.section_text[self.section]=[]
        if tag=='nav': self.in_nav=True
        if tag=='a':
            href=a.get('href'); self.hrefs.append(href)
            if self.in_nav: self.nav.append(href)
            if 'btn' in a.get('class','').split(): self.ctas.append(href)
        if tag=='button' and 'evidence-trigger' in a.get('class','').split():
            self.citations.append(a.get('data-eu'))
        if tag=='p' and a.get('data-evidence-id'):
            self.active_claim=a.get('id')
            self.claims[self.active_claim]={'section':self.section,'attributes':a,'text':''}
        if tag=='script' and a.get('id')=='neofort-claim-loop-contract': self.payload=True
    def handle_data(self,data):
        if self.active_claim: self.claims[self.active_claim]['text']+=data
        if self.section is not None: self.section_text[self.section].append(data)
    def handle_endtag(self,tag):
        if tag=='nav': self.in_nav=False
        if tag=='section': self.section=None
        if tag=='p': self.active_claim=None

def validate(source, contract):
    doc=Page();doc.feed(source)
    def require(ok,message):
        if not ok: raise ValueError(message)
    require(doc.sections==contract['baseline_sections'] and len(doc.sections)==17,'section lock')
    require(doc.nav==contract['navigation_hrefs'],'navigation lock')
    require(doc.ctas==contract['cta_hrefs'],'CTA lock')
    require(all(v==1 for v in doc.ids.values()),'unique DOM anchors')
    require(all(h[1:] in doc.ids for h in doc.hrefs if h and h.startswith('#')),'local links resolve')
    require(doc.robots=='noindex,nofollow','noindex draft')
    require(doc.html.get('data-publication-status')=='PENDING_FORMAL_LLM_JUDGE','fail-closed release metadata')
    require(contract['release_eligible'] is False and contract['publication_status']=='BLOCKED_PENDING_FORMAL_LLM_JUDGE','release must remain blocked')
    require(doc.html.get('data-claim-loop-version')=='external-capability-v1.2-topology-preserving' and doc.payload,'existing claim loop contract')
    require('Research review · not admitted' not in source and 'data-graph-id=' not in source and 'data:image/png;base64,' not in source,'unadmitted graph must not be in candidate')
    require('CLAIM_LOOP_UPGRADE_BEGIN' not in source and 'claim-loop-seed-archive' not in source and 'claim-loop-page' not in source,'no destructive loop residue')
    expected=contract['external_claim_placements']
    require(doc.citations==[x['id'] for x in expected],'one ordered citation per selected EU')
    require(set(doc.claims)=={x['claim_id'] for x in expected},'claim coverage')
    for p in expected:
        r=p['source_record']; c=doc.claims[p['claim_id']]
        require(c['section']==p['section_id'] and doc.ids.get(p['claim_id'])==1,'exact claim anchor')
        require(p['target_xpath']==f'//section[@id="{p["section_id"]}"]//p[@id="{p["claim_id"]}"]','exact locator')
        require(c['attributes']['data-evidence-id']==p['id'] and c['attributes']['data-placement-status']=='PENDING_PAGE_SPECIFIC_PLACEMENT_JUDGE','no false placement approval')
        require(c['text']==p['claim']+f'[{p["citation"]}]','exact claim span')
        require(p['evidence_admission']=='ADMITTED' and r['id']==p['id'] and r['admission_status']=='ADMITTED' and r['current'] is True,'current source admission')
        require(r['agent_exploitability_status']=='ALLOWED' and r['deterministic_preflight_pass'] is True and r['factfulness_gate_status']=='PASS' and r['factfulness_score']>=90 and r['factfulness_snapshot_current'] is True and r['all_applicable_llm_judges_pass'] is True,'source gates')
        require(bool(re.fullmatch(r'[0-9a-f]{64}',r['source_snapshot_hash'])) and r['source_url'] in doc.hrefs,'source integrity and primary link')
        require(p['placement_approved'] is False and p['placement_status']=='PENDING_PAGE_SPECIFIC_PLACEMENT_JUDGE','three-replica publication judge not run')
    return True

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--check-materializer',action='store_true')
    args=parser.parse_args()
    source=(ROOT/PAGE).read_text(); contract=json.loads((ROOT/CONTRACT).read_text())
    validate(source,contract)
    receipt=json.loads((ROOT/'contracts/perseval-first-party-doc-review.json').read_text())
    assert len(receipt['documents'])==11 and len(receipt['claims'])==12
    urls={x['url'] for x in receipt['documents']}
    assert len(urls)==11 and all(re.fullmatch('[0-9a-f]{64}',x['sha256']) for x in receipt['documents'])
    assert all(x['status']=='DOCUMENTED_NOT_RUNTIME_VERIFIED' and set(x['sources'])<=urls for x in receipt['claims'])
    assert receipt['runtime_status']=='NOT_TESTED_HTTP_403_FROM_EXECUTION_ENVIRONMENT'
    judge=json.loads((ROOT/'contracts/perseval-placement-judge-request.json').read_text())
    assert judge['candidate_sha256']==hashlib.sha256((ROOT/PAGE).read_bytes()).hexdigest()
    assert judge['status']=='PENDING_FORMAL_JUDGE_EXECUTION' and not judge['publication_eligible']
    assert judge['replica_count']==3 and judge['minimum_score']==85 and not judge['replica_receipts']
    assert judge['judge']=='judge:evidence-placement:presentation-v1.2'
    assert judge['model_revision'] is None and judge['input_receipt_sha256'] is None
    assert judge['prompt_revision']=='prompt:evidence-placement:presentation-v1.2@1.2'
    report=json.loads((ROOT/judge['preflight_report']).read_text())
    assert report['candidate_sha256']==judge['candidate_sha256']
    assert report['judge']['id']==judge['judge'] and report['judge']['current']
    assert report['prompt_sha256']==judge['prompt_sha256']==hashlib.sha256(report['prompt']['prompt_template'].encode()).hexdigest()
    assert report['output_contract_sha256']==judge['output_contract_sha256']==hashlib.sha256(report['prompt']['output_contract'].encode()).hexdigest()
    assert report['model_runs_executed']==0 and report['required_model_runs']==9 and not report['publication_eligible']
    assert report['model_revision'] is None and report['status']=='BLOCKED_PENDING_PINNED_MODEL_AND_FORMAL_REPLICAS'
    assert len(report['decisions'])==len(judge['claims'])==3
    parsed=Page(); parsed.feed(source)
    for claim,decision in zip(judge['claims'],report['decisions']):
        assert claim['decision_id']==decision['decision_id'] and claim['selectors']==decision['selectors']
        assert claim['evidence_id']==decision['eu_id'] and claim['source_snapshot_hash']==decision['source_snapshot_hash']
        selector=claim['selectors'];seq=selector['normalized_sequence_text'];q=selector['text_quote'];offset=selector['text_position']
        assert seq==unicodedata.normalize('NFC',' '.join(' '.join(parsed.section_text[claim['section_id']]).split()))
        assert seq[offset['start']:offset['end']]==q['exact']==claim['claim']
        assert seq.count(q['exact'])==1 and selector['page_sha256']==judge['candidate_sha256']
        assert selector['claim_sha256']==hashlib.sha256(q['exact'].encode()).hexdigest()
        assert selector['sequence_sha256']==hashlib.sha256(seq.encode()).hexdigest()
        assert set(decision['gate_checks'])==set(report['judge']['hard_gates']) and len(decision['gate_checks'])==38
        assert decision['score_total'] is None and not decision['replica_receipts']
        assert decision['status']=='BLOCKED_PENDING_PINNED_MODEL_AND_FORMAL_REPLICAS'
    print('PASS: canonical placement judge v1.2, 38-gate preflight, exact selectors and prompt hashes; 0/9 model calls, no formal scores.')
    assert {x['claim_id'] for x in judge['claims']}=={x['claim_id'] for x in contract['external_claim_placements']}
    # Negative controls ensure the review gate cannot be silently promoted by changing metadata.
    for tampered in [source.replace('PENDING_FORMAL_LLM_JUDGE','PUBLISHED',1),source.replace('id="triggers"','id="changed"',1),source.replace('data-placement-status="PENDING_PAGE_SPECIFIC_PLACEMENT_JUDGE"','data-placement-status="PASS"',1)]:
        try: validate(tampered,contract)
        except ValueError: continue
        raise AssertionError('negative-control failure')
    if args.check_materializer:
        with tempfile.TemporaryDirectory() as d:
            base=Path(d); (base/PAGE).parent.mkdir(parents=True)
            (base/PAGE).write_text(source)
            tool=Path('tools/claim_loop_topology_preserving_v12.py')
            (base/tool).parent.mkdir()
            shutil.copyfile(ROOT/tool,base/tool)
            subprocess.run([sys.executable,str(base/tool)],capture_output=True,check=True)
            assert (base/PAGE).read_text()==source, 'canonical materializer is not idempotent on candidate'
            report=json.loads((base/'reports/claim-loop-topology-preserving-v12.json').read_text())
            assert report['topology_preserved'] and report['source_section_gate']['pass']
            print('PASS: existing claim-loop materializer; Sou/Sec =', report['min_ratio'])
    print('PASS: 17 sections; navigation & CTA lock; 3 admitted source receipts; unique citation targets; negative controls.')
    print('BLOCKED: formal page-specific placement/presentation judgement; live product verification; independent benchmark; no release.')
if __name__=='__main__': main()
