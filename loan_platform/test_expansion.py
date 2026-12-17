import unittest
from fastapi.testclient import TestClient
from loan_platform.service import app, products, evaluate, Profile


class ExpansionTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app)
        self.products={p['id']:p for p in products()}
        self.profile=dict(age=28,monthly_income=50000,employment_type='corporate',loan_amount=500000,loan_tenure_months=60,
                          credit_score=750,total_work_experience_months=36,current_employer_experience_months=24)

    def result(self, product_id, **overrides):
        return evaluate(Profile(**(self.profile|overrides)), self.products[product_id])

    def check(self, result, name):
        return next(c['status'] for c in result['checks'] if c['name']==name)

    def test_catalogue_covers_seven_lenders_and_five_categories(self):
        self.assertGreaterEqual(len({p['lender'] for p in self.products.values()}),7)
        self.assertEqual({p['category'] for p in self.products.values()},{'personal','home','education','vehicle','gold'})
        self.assertGreaterEqual(len([p for p in self.products.values() if p['category']=='personal']),7)
        self.assertTrue(all(c['available'] for c in self.client.get('/categories').json()))

    def test_all_legacy_sources_recovered(self):
        for product in self.products.values():
            self.assertTrue(any(s.get('url') for s in product['sources']),product['id'])

    def test_canara_not_recommended_or_falsely_evaluated(self):
        p=self.products['canara_bank']
        self.assertFalse(p['evaluation_available'])
        self.assertEqual(self.result('canara_bank')['overall_status'],'INSUFFICIENT_SOURCE_EVIDENCE')
        r=self.client.post('/evaluate',json={'profile':self.profile}).json()
        self.assertNotIn('canara_bank',[p['product_id'] for p in r])

    def test_axis_customer_income_and_maturity_age(self):
        for customer, expected in [(None,'UNKNOWN'),(True,'PASS'),(False,'FAIL')]:
            self.assertEqual(self.check(self.result('axis_bank',monthly_income=20000,axis_customer=customer),'Monthly Income'),expected)
        self.assertEqual(self.check(self.result('axis_bank',age=58,loan_tenure_months=60),'Age'),'FAIL')

    def test_icici_self_employed_and_preferred_score(self):
        r=self.result('icici_bank',age=60,employment_type='self_employed',loan_tenure_months=48,credit_score=650,business_experience_months=24)
        self.assertEqual(self.check(r,'Age'),'PASS')
        self.assertEqual(self.check(r,'Monthly Income'),'UNKNOWN')
        self.assertEqual(self.check(r,'Credit Score'),'UNKNOWN')
        self.assertEqual(self.check(r,'Current Business Experience'),'PASS')
        self.assertEqual(self.check(self.result('icici_bank',age=19),'Age'),'UNKNOWN')

    def test_kotak_ambiguities_do_not_become_false_failures(self):
        r=self.result('kotak_mahindra_bank',age=65,credit_score=650,monthly_income=19000)
        for name in ('Age','Credit Score','Monthly Income'):
            self.assertEqual(self.check(r,name),'UNKNOWN')
        self.assertEqual(self.check(self.result('kotak_mahindra_bank',monthly_income=19000,kotak_salary_account=True),'Monthly Income'),'FAIL')

    def test_category_specific_fields(self):
        education={f['name'] for f in self.client.get('/profile-fields?category=education').json()}
        self.assertIn('admission_secured',education)
        self.assertNotIn('monthly_income',education)
        gold={f['name'] for f in self.client.get('/profile-fields?category=gold').json()}
        self.assertIn('steady_income',gold)
        self.assertNotIn('employment_type',gold)

    def test_admission_and_residency_rules(self):
        self.assertEqual(self.check(self.result('sbi_student_education',admission_secured=False),'Admission secured'),'FAIL')
        self.assertEqual(self.check(self.result('sbi_yono_home',resident_indian=False),'Resident Indian'),'FAIL')
        self.assertIsNone(self.result('sbi_student_education',admission_secured=True)['cost'])

    def test_category_isolation_and_cross_category_comparison(self):
        r=self.client.post('/evaluate',json={'profile':self.profile,'category':'home'})
        self.assertEqual(r.status_code,200)
        self.assertTrue(all(p['category']=='home' for p in r.json()))
        r=self.client.post('/evaluate',json={'profile':self.profile,'category':'personal','product_ids':['hdfc_bank','sbi_yono_home']})
        self.assertEqual(r.status_code,400)
        self.assertEqual(self.client.get('/products?category=unrecognized').status_code,422)

    def test_gold_emi_term_and_vehicle_variant(self):
        self.assertEqual(self.check(self.result('sbi_gold_emi',loan_tenure_months=37),'Loan Tenure'),'FAIL')
        self.assertEqual(self.check(self.result('sbi_new_car_vehicle',vehicle_type='used_car'),'Vehicle type'),'FAIL')

    def test_every_new_category_has_two_comparable_source_backed_products(self):
        for category in ('home','education','vehicle','gold'):
            ids=[p['id'] for p in self.products.values() if p['category']==category]
            self.assertGreaterEqual(len(ids),2)
            response=self.client.post('/evaluate',json={'category':category,'profile':self.profile,'product_ids':ids})
            self.assertEqual(response.status_code,200)
            self.assertEqual(len(response.json()),len(ids))
            for result in response.json():
                raw=self.products[result['product_id']]['raw']
                if raw.get('repayment_type')!='emi' or raw['product']['interest_rate'].get('starting_rate') is None:
                    self.assertIsNone(result['cost'])
                elif self.products[result['product_id']]['evaluation_available']:
                    self.assertGreater(result['cost']['monthly_emi'],0)

    def test_category_age_upper_bound_is_not_lost_in_aggregation(self):
        r=self.result('sbi_yono_home',age=75)
        self.assertEqual(self.check(r,'Age'),'FAIL')
        self.assertEqual(len([c for c in r['checks'] if c['name']=='Age']),1)

    def test_deferred_repayment_never_uses_immediate_emi(self):
        import copy
        product=copy.deepcopy(self.products['icici_education'])
        product['terms']['interest_rate']['starting_rate']=10
        self.assertIsNone(evaluate(Profile(**self.profile),product)['cost'])


if __name__=='__main__':
    unittest.main()
