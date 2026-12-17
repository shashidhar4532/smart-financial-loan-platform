import csv
import hashlib
import json
import unittest
from fastapi.testclient import TestClient
from loan_platform.service import app
from loan_platform.approval_model import PATH,ResearchApplication,load_model,model_info,predict

ROOT=PATH.parents[2]
DATA=ROOT/'data/approval_research'


class ApprovalModelTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app)
        self.example=dict(market='US_historical_Boston',category='home',currency='USD',acknowledge_research_scope=True,
                          loan_amount=89000,annual_income=72000,property_price=118000,term_months=360,
                          self_employed=False,bankruptcy_record=False,credit_history_clean=True)

    def test_trained_model_and_source_provenance_are_real_and_hash_checked(self):
        info=model_info();self.assertTrue(info['available']);self.assertFalse(info['applicable_to_indian_banks'])
        self.assertEqual(info['evaluation']['original_rows'],1989)
        self.assertEqual(info['evaluation']['used_rows'],1981)
        source=json.loads((DATA/'source.json').read_text())
        self.assertEqual(hashlib.sha256((DATA/source['file']).read_bytes()).hexdigest(),source['sha256'])
        evaluation=json.loads((DATA/'evaluation.json').read_text())
        self.assertEqual(hashlib.sha256(PATH.read_bytes()).hexdigest(),evaluation['model_sha256'])

    def test_portable_json_inference_matches_sklearn_heldout_predictions(self):
        examples=json.loads((DATA/'inference_verification.json').read_text())
        self.assertGreaterEqual(len(examples),5)
        for row in examples:
            actual=predict(ResearchApplication(**row['application']))
            self.assertAlmostEqual(actual['approval_probability'],row['expected_probability'],places=5)

    def test_invalid_market_category_currency_and_missing_ack_are_rejected(self):
        for change in [dict(market='India'),dict(category='personal'),dict(currency='INR'),dict(acknowledge_research_scope=False),dict(lender='SBI')]:
            self.assertEqual(self.client.post('/approval-research/predict',json=self.example|change).status_code,422)

    def test_invalid_amounts_and_fractional_tenure_are_rejected(self):
        for change in [dict(annual_income=0),dict(loan_amount=-1),dict(term_months=12.5),dict(property_price=0)]:
            self.assertEqual(self.client.post('/approval-research/predict',json=self.example|change).status_code,422)

    def test_prediction_abstains_outside_training_range(self):
        result=predict(ResearchApplication(**(self.example|dict(loan_amount=10000000,annual_income=1000))))
        self.assertIsNone(result['approval_probability']);self.assertEqual(result['status'],'out_of_training_range')

    def test_research_model_never_overrides_indian_eligibility_or_ranking(self):
        result=self.client.post('/evaluate',json=dict(category='personal',priority='approval_probability',profile=dict(loan_amount=500000,loan_tenure_months=60))).json()
        self.assertTrue(result)
        self.assertTrue(all(row['approval_probability'] is None and row['effective_ranking_priority']=='compatibility' for row in result))

    def test_identical_financial_profiles_do_not_cross_fit_calibration_test(self):
        groups={}
        with (DATA/'model_dataset.csv').open() as handle:
            for row in csv.DictReader(handle):
                key=tuple(row[name] for name in load_model()['features'])
                groups.setdefault(key,set()).add(row['split'])
        self.assertTrue(all(len(splits)==1 for splits in groups.values()))

    def test_research_endpoint_returns_probability_and_association_explanations(self):
        response=self.client.post('/approval-research/predict',json=self.example)
        self.assertEqual(response.status_code,200)
        result=response.json();self.assertGreater(result['approval_probability'],0);self.assertLess(result['approval_probability'],1)
        self.assertEqual(len(result['factors']),6);self.assertFalse(result['applicable_to_indian_banks'])


if __name__=='__main__':unittest.main()
