import copy
import hashlib
import json
import unittest
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
from loan_platform.service import app
from loan_platform.approval_probability import ROOT,ApprovalApplication,model_info,load_model,predict


class INRApprovalTests(unittest.TestCase):
    def setUp(self):self.client=TestClient(app);self.example=model_info()['example']

    def test_model_is_actually_trained_from_45k_source_and_excludes_currency_magnitudes(self):
        model=load_model();self.assertEqual(model['evaluation']['original_rows'],45000)
        self.assertEqual(model['evaluation']['used_rows'],44993)
        self.assertTrue(model['currency_invariant']);self.assertIn('loan_to_income',model['features'])
        self.assertNotIn('annual_income',model['features']);self.assertNotIn('loan_amount',model['features'])
        self.assertEqual(model['source']['sha256'],hashlib.sha256((ROOT/model['source']['file']).read_bytes()).hexdigest())
        self.assertFalse(model['evaluation']['group_overlap'])

    def test_rupee_scaling_does_not_change_probability(self):
        result=predict(ApprovalApplication(values=self.example))
        scaled=self.example|{'monthly_income':self.example['monthly_income']*100,'loan_amount':self.example['loan_amount']*100}
        other=predict(ApprovalApplication(values=scaled))
        self.assertEqual(result['approval_probability'],other['approval_probability'])
        self.assertEqual(result['factors'],other['factors'])
        self.assertTrue(result['synthetic']);self.assertFalse(result['applicable_to_indian_banks'])

    def test_runtime_matches_real_holdout_verification_predictions(self):
        examples=json.loads((ROOT/'data/approval_research/taweilo_inr/verification.json').read_text(encoding='utf8'))
        for record in examples:
            values=copy.deepcopy(record['application']['values']);values['monthly_income']=values.pop('annual_income')/12
            result=predict(ApprovalApplication(values=values))
            self.assertAlmostEqual(result['approval_probability'],record['expected_probability'],places=5)

    def test_new_endpoint_accepts_inr_without_acknowledgement_or_dataset_selector(self):
        info=self.client.get('/approval-probability/model').json()
        self.assertEqual(info['source_rows'],45000);self.assertEqual(info['currency'],'INR')
        self.assertNotIn('evaluation',info)
        self.assertIn('monthly_income',{f['name'] for f in info['fields']})
        result=self.client.post('/approval-probability/predict',json={'currency':'INR','values':self.example})
        self.assertEqual(result.status_code,200);self.assertIsNotNone(result.json()['approval_probability'])

    def test_wrong_currency_extra_fields_and_unknown_values_rejected(self):
        for change in [{'currency':'USD'},{'dataset_id':'us_ca'},{'acknowledge_synthetic':True}]:
            self.assertEqual(self.client.post('/approval-probability/predict',json={'currency':'INR','values':self.example}|change).status_code,422)
        for values in [self.example|{'monthly_income':True},self.example|{'loan_amount':-1},self.example|{'credit_score':'700'},self.example|{'loan_purpose':'GOLD'},self.example|{'annual_income':600000}]:
            self.assertEqual(self.client.post('/approval-probability/predict',json={'values':values}).status_code,400)

    def test_missing_fields_and_out_of_range_are_not_invented_estimates(self):
        values={k:v for k,v in self.example.items() if k!='previous_defaults'}
        self.assertEqual(self.client.post('/approval-probability/predict',json={'values':values}).status_code,400)
        result=predict(ApprovalApplication(values=self.example|{'credit_score':999}))
        self.assertIsNone(result['approval_probability']);self.assertIn('credit_score',result['out_of_range_fields'])

    def test_higher_credit_never_reduces_estimate_and_full_input_range_is_accepted(self):
        for purpose in ('PERSONAL','EDUCATION','MEDICAL'):
            for defaults in (False,True):
                baseline=self.example|{'loan_purpose':purpose,'previous_defaults':defaults}
                scores=list(range(300,901,25))+[750,751,784,785,800,850,900]
                probabilities=[predict(ApprovalApplication(values=baseline|{'credit_score':score}))['approval_probability'] for score in sorted(set(scores))]
                self.assertTrue(all(value is not None for value in probabilities))
                self.assertTrue(all(a<=b for a,b in zip(probabilities,probabilities[1:])))

    def test_higher_income_and_lower_loan_cannot_reduce_estimate(self):
        for defaults in (False,True):
            baseline=self.example|{'previous_defaults':defaults}
            probabilities=[predict(ApprovalApplication(values=baseline|{'monthly_income':income}))['approval_probability'] for income in [30000,40000,50000,75000,100000,200000]]
            self.assertTrue(all(value is not None for value in probabilities))
            self.assertTrue(all(a<=b for a,b in zip(probabilities,probabilities[1:])))
            probabilities=[predict(ApprovalApplication(values=baseline|{'loan_amount':amount}))['approval_probability'] for amount in [300000,250000,200000,100000,50000]]
            self.assertTrue(all(a<=b for a,b in zip(probabilities,probabilities[1:])))

    def test_boundary_mapping_is_explicit_and_does_not_mutate_user_profile(self):
        values=self.example|{'credit_score':850}
        result=predict(ApprovalApplication(values=values))
        self.assertEqual(values['credit_score'],850)
        self.assertEqual(result['input_adjustments'][0]['provided'],850)
        training=next(f for f in load_model()['fields'] if f['name']=='credit_score')
        self.assertEqual(result['input_adjustments'][0]['model_value'],training['max'])
        self.assertIn('credit_score',result['limited_feature_effects'])
        self.assertIn('loan_to_income',result['limited_feature_effects'])
        field=next(f for f in model_info()['fields'] if f['name']=='credit_score')
        self.assertEqual((field['min'],field['max']),(300,900))
        self.assertEqual((field['training_min'],field['training_max']),(training['min'],training['max']))

    def test_monotonic_model_and_calibrator_are_fitted_with_constraints(self):
        model=load_model()
        self.assertGreaterEqual(model['calibration_coefficient'],0)
        for feature,direction in model['monotonic_constraints'].items():
            self.assertGreaterEqual(model['coefficients'][model['features'].index(feature)]*direction,0)
        self.assertIn('unconstrained_comparator',model['evaluation'])

    def test_http_accepts_credit_above_750(self):
        for score in (751,785,800,850,900):
            result=self.client.post('/approval-probability/predict',json={'currency':'INR','values':self.example|{'credit_score':score}})
            self.assertEqual(result.status_code,200)
            self.assertIsNotNone(result.json()['approval_probability'])

    def test_housing_is_not_used_and_renting_or_owning_cannot_change_estimate(self):
        model=load_model();info=model_info()
        self.assertNotIn('home_ownership',{field['name'] for field in info['fields']})
        self.assertFalse(any(name.startswith('home_ownership') for name in model['features']))
        baseline=predict(ApprovalApplication(values=self.example))['approval_probability']
        for option in ('RENT','OWN','MORTGAGE','OTHER'):
            result=predict(ApprovalApplication(values=self.example|{'home_ownership':option}))
            self.assertEqual(result['approval_probability'],baseline)
            self.assertEqual(result['ignored_inputs'],['home_ownership'])

    def test_all_experience_values_are_non_decreasing_across_profiles(self):
        model=load_model()
        for purpose in ('PERSONAL','EDUCATION','MEDICAL'):
            for defaults in (False,True):
                baseline=self.example|{'loan_purpose':purpose,'previous_defaults':defaults}
                for field in ('employment_years','credit_history_years'):
                    definition=next(f for f in model['fields'] if f['name']==field)
                    values=range(int(definition['min']),int(definition['max'])+1)
                    probabilities=[predict(ApprovalApplication(values=baseline|{field:value}))['approval_probability'] for value in values]
                    self.assertTrue(all(value is not None for value in probabilities))
                    self.assertTrue(all(a<=b for a,b in zip(probabilities,probabilities[1:])),field)

    def test_all_numeric_directions_and_default_history_are_explicitly_guarded(self):
        self.assertEqual(load_model()['monotonic_constraints'],{'credit_score':1,'loan_to_income':-1,'previous_defaults':-1,'employment_years':1,'credit_history_years':1})
        for purpose in ('PERSONAL','EDUCATION','MEDICAL'):
            baseline=self.example|{'loan_purpose':purpose}
            clean=predict(ApprovalApplication(values=baseline|{'previous_defaults':False}))['approval_probability']
            defaults=predict(ApprovalApplication(values=baseline|{'previous_defaults':True}))['approval_probability']
            self.assertLessEqual(defaults,clean)

    def test_runtime_rejects_artifact_with_negative_experience_effect(self):
        for feature in ('employment_years','credit_history_years'):
            model=load_model();model['coefficients'][model['features'].index(feature)]=-0.1
            with patch.object(Path,'read_text',return_value=json.dumps(model)):
                with self.assertRaisesRegex(ValueError,'Invalid monotonic model'):load_model()


if __name__=='__main__':unittest.main()
