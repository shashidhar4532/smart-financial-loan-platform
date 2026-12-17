import copy
import hashlib
import json
import unittest
from fastapi.testclient import TestClient
from loan_platform.service import app
from loan_platform.synthetic_approval import ROOT,SPECS,SyntheticApplication,load,registry,predict_synthetic


class SyntheticApprovalTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app)
        self.examples={key:json.loads((ROOT/'data/approval_research'/key/'verification.json').read_text()) for key in SPECS}

    def test_both_user_files_audited_without_being_changed_or_merged(self):
        for key,count in [('taweilo',45000),('us_ca',50000)]:
            model=load(key);self.assertEqual(model['evaluation']['original_rows'],count)
            path=ROOT/model['source']['file'];self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),model['source']['sha256'])
            self.assertFalse(model['evaluation']['group_overlap']);self.assertTrue(model['synthetic'])
            self.assertEqual(sum(model['evaluation']['split'][k] for k in ('training','calibration','test')),model['evaluation']['used_rows'])

    def test_outliers_and_target_prevalence_are_reported(self):
        self.assertEqual(load('taweilo')['evaluation']['excluded_rows'],7)
        self.assertEqual(load('us_ca')['evaluation']['excluded_rows'],0)
        self.assertGreater(load('taweilo')['evaluation']['labels']['0'],load('taweilo')['evaluation']['labels']['1'])

    def test_json_inference_matches_actual_sklearn_predictions_for_both_models(self):
        for examples in self.examples.values():
            self.assertGreaterEqual(len(examples),5)
            for row in examples:
                result=predict_synthetic(SyntheticApplication(**row['application']))
                self.assertAlmostEqual(result['approval_probability'],row['expected_probability'],places=5)
                self.assertFalse(result['applicable_to_indian_banks'])

    def test_unknown_product_or_purpose_is_rejected_not_relabelled(self):
        for field,value in [('product_type','Gold Loan'),('loan_purpose','VEHICLE')]:
            application=copy.deepcopy(self.examples['us_ca'][0]['application']);application['values'][field]=value
            self.assertEqual(self.client.post('/approval-lab/predict',json=application).status_code,400)

    def test_currency_acknowledgement_missing_inputs_and_boolean_validation(self):
        base=self.examples['taweilo'][0]['application']
        for change in [dict(currency='INR'),dict(acknowledge_synthetic=False),dict(bank='SBI'),dict(dataset_id='unknown')]:
            self.assertEqual(self.client.post('/approval-lab/predict',json=base|change).status_code,422)
        for values in [base['values']|dict(previous_defaults='No'),base['values']|dict(credit_score=True),{k:v for k,v in base['values'].items() if k!='annual_income'}]:
            self.assertEqual(self.client.post('/approval-lab/predict',json=base|dict(values=values)).status_code,400)

    def test_out_of_range_abstains_and_raw_age_gender_rate_are_not_features(self):
        application=copy.deepcopy(self.examples['taweilo'][0]['application']);application['values']['credit_score']=900
        result=predict_synthetic(SyntheticApplication(**application))
        self.assertIsNone(result['approval_probability']);self.assertIn('credit_score',result['out_of_range_fields'])
        for key in SPECS:
            fields={f['name'] for f in load(key)['fields']}
            self.assertTrue(fields.isdisjoint({'age','gender','education','customer_id','interest_rate','loan_status','loan_term'}))

    def test_model_selector_contract_and_prediction_routes(self):
        models=self.client.get('/approval-lab/models').json();self.assertEqual(len(models),2)
        self.assertTrue(all(m['available'] and m['synthetic'] for m in models))
        for key in SPECS:
            result=self.client.post('/approval-lab/predict',json=self.examples[key][0]['application'])
            self.assertEqual(result.status_code,200);self.assertEqual(result.json()['dataset_id'],key)


if __name__=='__main__':unittest.main()
