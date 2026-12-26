"""Synthetic fixture tests, never product results."""
import copy,json,unittest
from pathlib import Path
from evaluate import evaluate,digest,validate_corpus
C=json.loads((Path(__file__).parent/'corpus.seed.json').read_text())
R=next(c for c in C['cases'] if c['track']=='retrieval')
P=next(c for c in C['cases'] if c['track']=='signal' and c['expected_signal'])
N=next(c for c in C['cases'] if c['track']=='signal' and not c['expected_signal'])
def reviews(**labels):return [dict(reviewer_id=i,**labels) for i in ('fixture-a','fixture-b')]
def row(c,**kw):return dict(case_id=c['id'],status='completed',raw_response_sha256='a'*64,**kw)
def candidate():return dict(url=R['reference_url'],review=reviews(primary=True,relevant=True,sufficient=True,relation=R['gold_relation_to_reference']))
def retrieval(candidates):return row(R,candidates=candidates,case_review=reviews(gold_confirmed=True))
def signal(c,value,quote):return row(c,findings=[{'quote':quote}],case_review=reviews(gold_confirmed=True,relevant_signal=value))
class Tests(unittest.TestCase):
    def metrics(self,rows):return evaluate(C,rows)['overall']
    def test_seed(self):
        self.assertEqual(len(validate_corpus(C)),36)
        self.assertEqual(sum(c['track']=='retrieval' for c in C['cases']),24)
        self.assertEqual(sum(c['track']=='signal' for c in C['cases']),12)
    def test_no_run(self):
        x=evaluate(C,[])
        self.assertFalse(x['publication_eligible']);self.assertEqual(x['status'],'NO_PRODUCT_RUN')
        self.assertEqual(x['overall']['statuses']['unattempted'],36)
        self.assertIsNone(x['overall']['known_url_hit_at_5']['value'])
    def test_retrieval(self):
        x=self.metrics([retrieval([candidate()])])
        self.assertEqual(x['known_url_hit_at_5']['value'],1)
        self.assertEqual(x['decision_grade_success_at_5']['value'],1)
    def test_disagree(self):
        q=candidate();q['review'][1]['sufficient']=False
        x=self.metrics([retrieval([q])])
        self.assertEqual(x['retrieval_independent_review_coverage']['value'],0)
        self.assertIsNone(x['decision_grade_success_at_5']['value'])
    def test_empty(self):
        x=self.metrics([retrieval([])])
        self.assertEqual(x['decision_grade_success_at_5']['value'],0)
        self.assertEqual(x['known_url_hit_at_5']['value'],0)
    def test_signal(self):
        x=self.metrics([signal(P,True,P['target_span']),signal(N,True,'not in input')])
        self.assertEqual(x['signal_precision']['value'],.5)
        self.assertEqual(x['signal_recall']['value'],1)
        self.assertEqual(x['exact_quote_fidelity']['value'],.5)
        self.assertEqual(x['signal_confusion'],dict(tp=1,fp=1,fn=0,tn=0))
    def test_errors_not_zero_filled(self):
        x=self.metrics([dict(case_id=R['id'],status='quota',raw_response_sha256='a'*64)])
        self.assertEqual(x['statuses']['quota'],1)
        self.assertIsNone(x['known_url_hit_at_5']['value'])
    def test_invalid_duplicates(self):
        r=retrieval([])
        with self.assertRaises(ValueError):evaluate(C,[r,r])
        with self.assertRaises(ValueError):evaluate(C,[retrieval([candidate()]*6)])
    def test_capture_integrity(self):
        r=retrieval([]); data={'fixture':True};r['raw_response_sha256']=digest(data)
        cap={'corpus_sha256':digest(C),'records':[dict(case_id=R['id'],raw_response=data,raw_response_sha256=digest(data),status='completed')]}
        self.assertTrue(evaluate(C,[r],cap)['raw_capture_verified'])
        self.assertFalse(evaluate(C,[r],cap)['publication_eligible'])
        cap['records'][0]['raw_response']={'fixture':False}
        with self.assertRaises(ValueError):evaluate(C,[r],cap)
if __name__=='__main__':unittest.main()
