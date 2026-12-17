import copy
import unittest
from fastapi.testclient import TestClient
from loan_platform.service import app
from loan_platform.ranking import rank_results


class RankingTests(unittest.TestCase):
    def row(self,key,rate=None,status='CONDITIONAL',fee=None):
        return dict(product_id=key,overall_status=status,unknown_count=3,terms=dict(interest_rate=dict(starting_rate=rate)),cost=None,processing_fee=dict(published_fee_cap_scenario=fee))

    def test_interest_unknown_last_and_rejection_not_promoted(self):
        rows=[self.row('unknown'),self.row('expensive',12),self.row('cheap',8),self.row('rejected',1,'NOT_ELIGIBLE_BASED_ON_PUBLISHED_CRITERIA')]
        self.assertEqual([r['product_id'] for r in rank_results(rows,'interest_rate')],['cheap','expensive','unknown','rejected'])

    def test_zero_fee_is_known_and_unknown_is_not_zero(self):
        rows=[self.row('missing'),self.row('paid',fee=500),self.row('free',fee=0)]
        self.assertEqual([r['product_id'] for r in rank_results(rows,'processing_fee')],['free','paid','missing'])

    def test_probability_and_time_have_explicit_fallback_not_fake_scores(self):
        for priority in ['approval_probability','processing_time']:
            rows=rank_results([self.row('a',8)],priority)
            self.assertEqual(rows[0]['effective_ranking_priority'],'compatibility')
            self.assertIsNone(rows[0]['approval_probability']);self.assertIsNotNone(rows[0]['ranking_fallback_reason'])

    def test_estimated_emi_order_and_input_validation(self):
        a=self.row('a');b=self.row('b');a['cost']=dict(monthly_emi=200,total_repayment=1000);b['cost']=dict(monthly_emi=100,total_repayment=500)
        self.assertEqual(rank_results([a,b],'monthly_emi')[0]['product_id'],'b')
        client=TestClient(app);body=dict(profile=dict(loan_amount=500000,loan_tenure_months=60),category='vehicle',priority='interest_rate')
        result=client.post('/evaluate',json=body)
        self.assertEqual(result.status_code,200);self.assertTrue(all(r['ranking_priority']=='interest_rate' for r in result.json()))
        self.assertEqual(client.post('/evaluate',json=body|dict(priority='invented')).status_code,422)
