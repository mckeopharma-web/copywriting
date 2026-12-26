#!/usr/bin/env python3
"""Offline evaluator. No network, no LLM, no publication decision."""
from __future__ import annotations
import argparse, hashlib, json, math, re, statistics
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
def must(ok,message):
    if not ok: raise ValueError(message)
def canonical_bytes(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(obj): return hashlib.sha256(canonical_bytes(obj)).hexdigest()
def pct(num,den): return {'numerator':num,'denominator':den,'value':num/den if den else None}
def normalize_url(url):
    p=urlsplit(url)
    if p.scheme.lower()!='https' or not p.hostname or p.username or p.password: return None
    # Deliberately conservative: preserve query; do not match by domain.
    return (p.scheme.lower(),p.netloc.lower(),p.path.rstrip('/') or '/',p.query)
def validate_corpus(c):
    cases=c['cases']; ids=[x['id'] for x in cases]
    must(len(ids)==len(set(ids)) and bool(ids),'unique nonempty corpus')
    for x in cases:
        must(x['track'] in {'retrieval','signal'} and x['language'] in {'en','fr'},'track/language')
        must(x['synthetic_claim'] is True and x['family'] and x['input'].strip(),'synthetic source-labelled prompt')
        if x['track']=='retrieval':
            must(10<=len(x['input'])<=500 and normalize_url(x['reference_url']) and x['source_locator'] and x['gold_relation_to_reference'] in {'support','contradict'},'retrieval contract')
        else:
            must(type(x['expected_signal']) is bool,'signal label')
            must(bool(x['target_span'] and x['target_span'] in x['input'])==x['expected_signal'],'signal span contract')
    return {x['id']:x for x in cases}
def consensus(rows, keys):
    if not isinstance(rows,list) or len(rows)!=2: return None
    ids=[r.get('reviewer_id') for r in rows]
    if not all(isinstance(x,str) and x.strip() for x in ids) or len(set(ids))!=2: return None
    v=tuple(rows[0].get(k) for k in keys)
    if None in v or v!=tuple(rows[1].get(k) for k in keys):return None
    return dict(zip(keys,v))
def grade(candidate, expected):
    x=consensus(candidate.get('review'),['primary','relevant','sufficient','relation'])
    if x is None or any(type(x[k]) is not bool for k in ['primary','relevant','sufficient']) or x['relation'] not in {'support','contradict','unclear'}: return None
    return x['primary'] and x['relevant'] and x['sufficient'] and x['relation']==expected
def evaluate(corpus,results,capture=None):
    cases=validate_corpus(corpus)
    must(isinstance(results,list),'results array')
    by={}; raw={}
    if capture is not None:
        must(capture.get('corpus_sha256')==digest(corpus),'capture corpus mismatch')
        for r in capture['records']:
            must(r['case_id'] not in raw and r['case_id'] in cases,'capture case mismatch')
            must(r['raw_response_sha256']==digest(r['raw_response']),'capture response hash mismatch')
            raw[r['case_id']]=r
    for r in results:
        id=r['case_id'];must(id in cases and id not in by,'unknown or duplicate result')
        must(r['status'] in {'completed','error','quota','timeout'},'invalid status')
        must(isinstance(r.get('raw_response_sha256'),str) and re.fullmatch('[0-9a-f]{64}',r['raw_response_sha256']),'missing raw hash')
        if capture is not None:
            must(id in raw and raw[id]['raw_response_sha256']==r['raw_response_sha256'] and raw[id]['status']==r['status'],'review capture identity mismatch')
        if 'latency_ms' in r: must(type(r['latency_ms']) in (int,float) and math.isfinite(r['latency_ms']) and r['latency_ms']>=0,'invalid latency')
        if r['status']=='completed':
            if cases[id]['track']=='retrieval':
                must(isinstance(r.get('candidates'),list) and len(r['candidates'])<=5,'candidate count')
                must(all(isinstance(x,dict) and normalize_url(x.get('url','')) for x in r['candidates']),'candidate HTTPS URL')
            else:
                must(isinstance(r.get('findings'),list) and all(isinstance(x,dict) and (x.get('quote') is None or isinstance(x.get('quote'),str)) for x in r['findings']),'findings format')
        by[id]=r
    def aggregate(sub):
        completed=attempted=ret=hits=ret_reviewed=dg=quotes=exact=missing=signal=signal_reviewed=tp=fp=fn=tn=0
        statuses={'completed':0,'error':0,'quota':0,'timeout':0,'unattempted':0}
        lat={'retrieval':[],'signal':[]}
        for c in sub:
            r=by.get(c['id'])
            if r is None: statuses['unattempted']+=1; continue
            attempted+=1;statuses[r['status']]+=1
            if r['status']!='completed':continue
            completed+=1
            if 'latency_ms' in r:lat[c['track']].append(r['latency_ms'])
            rev=consensus(r.get('case_review'),['gold_confirmed'])
            gold=rev is not None and rev['gold_confirmed'] is True
            if c['track']=='retrieval':
                ret+=1; cand=r['candidates']; target=normalize_url(c['reference_url'])
                hits+=any(normalize_url(x['url'])==target for x in cand)
                grades=[grade(x,c['gold_relation_to_reference']) for x in cand]
                if gold and all(g is not None for g in grades):
                    ret_reviewed+=1;dg+=any(grades)
            else:
                signal+=1
                for f in r['findings']:
                    q=f.get('quote')
                    if not q:missing+=1
                    else:quotes+=1;exact+=q in c['input']
                rr=consensus(r.get('case_review'),['gold_confirmed','relevant_signal'])
                if rr and rr['gold_confirmed'] is True and type(rr['relevant_signal']) is bool:
                    predicted=rr['relevant_signal']; truth=c['expected_signal'];signal_reviewed+=1
                    if predicted and truth:tp+=1
                    elif predicted:fp+=1
                    elif truth:fn+=1
                    else:tn+=1
        def latency(data):
            if not data:return {'n':0,'median_ms':None,'p95_ms':None}
            return {'n':len(data),'median_ms':statistics.median(data),'p95_ms':sorted(data)[math.ceil(.95*len(data))-1]}
        return {'planned':len(sub),'statuses':statuses,'attempt_coverage':pct(attempted,len(sub)),'completion_coverage':pct(completed,len(sub)),
            'known_url_hit_at_5':pct(hits,ret),'retrieval_independent_review_coverage':pct(ret_reviewed,ret),'decision_grade_success_at_5':pct(dg,ret_reviewed),
            'exact_quote_fidelity':pct(exact,quotes),'missing_quote_count':missing,'signal_independent_review_coverage':pct(signal_reviewed,signal),
            'signal_precision':pct(tp,tp+fp),'signal_recall':pct(tp,tp+fn),'signal_f1':pct(2*tp,2*tp+fp+fn),'signal_confusion':{'tp':tp,'fp':fp,'fn':fn,'tn':tn},
            'latency':{k:latency(v) for k,v in lat.items()}}
    allcases=list(cases.values())
    return {'status':'DESCRIPTIVE_REVIEW_ONLY' if results else 'NO_PRODUCT_RUN','publication_eligible':False,
        'raw_capture_verified':capture is not None,'corpus_sha256':digest(corpus),'results_sha256':digest(results),
        'overall':aggregate(allcases),'by_language':{k:aggregate([x for x in allcases if x['language']==k]) for k in sorted({x['language'] for x in allcases})},
        'by_family':{k:aggregate([x for x in allcases if x['family']==k]) for k in sorted({x['family'] for x in allcases})},
        'boundary':'Seed and counterpart cases are correlated; descriptive coverage only. No causal inference; formal evidence admission required. Never publish fixture or unverified raw-capture scores.'}
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--corpus',type=Path,default=ROOT/'corpus.seed.json');p.add_argument('--results',type=Path)
    p.add_argument('--capture',type=Path);p.add_argument('--output',type=Path);p.add_argument('--validate-only',action='store_true')
    a=p.parse_args(); corpus=json.loads(a.corpus.read_text())
    if a.validate_only:
        cases=validate_corpus(corpus)
        print(f'PASS corpus: {len(cases)} cases, {sum(x["track"]=="retrieval" for x in cases.values())} retrieval, {sum(x["track"]=="signal" for x in cases.values())} signal. No product performance measured.')
        return
    results=json.loads(a.results.read_text()) if a.results else []
    report=evaluate(corpus,results,json.loads(a.capture.read_text()) if a.capture else None)
    out=json.dumps(report,indent=2,ensure_ascii=False)+'\n'
    if a.output: a.output.write_text(out)
    else:print(out)
if __name__=='__main__':main()
