import copy
import unittest
from fastapi.testclient import TestClient
from loan_platform.service import app,products,evaluate,Profile
from loan_platform.multi_category_sources import SOURCES
from loan_platform.multi_category_rules import SPECS,build_record
from loan_platform.collect_multi_category import saved_source


class MultiCategoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records={p['id']:p for p in products()}

    def result(self,key,**kwargs):
        return evaluate(Profile(**(dict(loan_amount=500000,loan_tenure_months=60,age=28)|kwargs)),self.records[key])

    def test_every_expanded_category_has_at_least_four_banks(self):
        for category in ('home','education','vehicle','gold'):
            self.assertGreaterEqual(len({p['lender'] for p in self.records.values() if p['category']==category}),4)

    def test_all_new_records_rebuild_from_hash_checked_official_sources(self):
        for source in SOURCES:
            evidence=saved_source(source)
            for key,spec in SPECS.items():
                if spec.get('evidence_id',key)==source[0]:
                    self.assertEqual(build_record(key,evidence),self.records[key]['raw'])

    def test_minor_student_and_co_applicant_are_evaluated(self):
        result=self.result('hdfc_bank_education',age=16,co_borrower_available=False,admission_secured=True)
        checks={c['name']:c['status'] for c in result['checks']}
        self.assertEqual(checks['Age'],'PASS');self.assertEqual(checks['Co-applicant available'],'FAIL')
        self.assertTrue(result['overall_status'].startswith('NOT_ELIGIBLE'))
        self.assertIsNone(result['cost'])
        client=TestClient(app)
        self.assertIn('co_borrower_available',[f['name'] for f in client.get('/profile-fields?category=education').json()])
        self.assertEqual(client.post('/evaluate',json=dict(category='education',product_ids=['hdfc_bank_education'],profile=dict(age=16,loan_amount=500000,loan_tenure_months=60,co_borrower_available=True))).status_code,200)

    def test_gold_variants_have_separate_tenure_and_no_bullet_emi(self):
        bullet=self.result('pnb_gold_bullet',loan_tenure_months=24,resident_indian=True)
        regular=self.result('pnb_gold_emi',loan_tenure_months=24,resident_indian=True)
        self.assertIn('FAIL',[c['status'] for c in bullet['checks'] if c['name']=='Loan Tenure'])
        self.assertNotIn('FAIL',[c['status'] for c in regular['checks'] if c['name']=='Loan Tenure'])
        # Even if a rate is subsequently verified, bullet repayment must not use EMI.
        product=copy.deepcopy(self.records['canara_gold']);product['terms']['interest_rate']['starting_rate']=9
        result=evaluate(Profile(loan_amount=500000,loan_tenure_months=12),product)
        self.assertIsNone(result['cost']);self.assertEqual(result['repayment_type'],'bullet')

    def test_fixed_car_minimum_and_age_at_maturity(self):
        result=self.result('bank_of_baroda_vehicle',age=68,loan_tenure_months=36)
        statuses={c['name']:c['status'] for c in result['checks']}
        self.assertEqual(statuses['Loan Tenure'],'FAIL');self.assertEqual(statuses['Age at maturity'],'FAIL')

    def test_vehicle_table_columns_and_cross_variant_rejection(self):
        for key,months,amount in [('indian_vehicle_new_car',84,50000000),('indian_vehicle_two_wheeler',48,1000000),('indian_vehicle_used_car',72,30000000)]:
            p=self.records[key]
            self.assertEqual(p['raw']['product']['tenure']['max_months'],months)
            self.assertEqual(p['raw']['product']['loan_amount']['max'],amount)
        result=self.result('indian_vehicle_two_wheeler',vehicle_type='two_wheeler',loan_tenure_months=49)
        self.assertTrue(any(c['name']=='Loan Tenure' and c['status']=='FAIL' for c in result['checks']))
        result=self.result('indian_vehicle_new_car',vehicle_type='used_car')
        self.assertTrue(any(c['name']=='Vehicle type' and c['status']=='FAIL' for c in result['checks']))

    def test_union_credit_threshold_is_asked_and_evaluated(self):
        client=TestClient(app)
        self.assertIn('credit_score',[f['name'] for f in client.get('/profile-fields?category=vehicle').json()])
        for score,status in [(699,'FAIL'),(700,'PASS'),(None,'UNKNOWN')]:
            result=self.result('union_vehicle_two_wheeler',credit_score=score,vehicle_type='two_wheeler')
            self.assertTrue(any(c['name']=='Credit score' and c['status']==status for c in result['checks']))

    def test_information_only_home_excluded_from_recommendations(self):
        self.assertFalse(self.records['union_home']['evaluation_available'])
        response=TestClient(app).post('/evaluate',json=dict(category='home',profile=dict(loan_amount=500000,loan_tenure_months=60)))
        self.assertNotIn('union_home',[r['product_id'] for r in response.json()])

    def test_premier_abroad_scope_does_not_include_other_category_limits(self):
        p=self.records['union_education']['raw']['product']
        self.assertEqual(p['loan_amount']['min'],750000)
        self.assertEqual(p['loan_amount']['max'],15000000)
        result=self.result('union_education',loan_amount=700000)
        self.assertTrue(any(c['name']=='Loan Amount' and c['status']=='FAIL' for c in result['checks']))
        source=next(s for s in SOURCES if s[0]=='union_education');evidence=saved_source(source)
        evidence['text']=evidence['text'].replace('Category \u2018A\u2019','Category \u2018B\u2019')
        with self.assertRaises(ValueError):build_record('union_education',evidence)

    def test_indian_gold_has_35_month_emi_and_12_month_bullet(self):
        for key,months in [('indian_gold_emi',35),('indian_gold_bullet',12)]:
            self.assertEqual(self.records[key]['raw']['product']['tenure']['max_months'],months)
        self.assertIsNone(self.result('indian_gold_bullet',loan_tenure_months=12)['cost'])

    def test_calculator_and_product_identity_are_not_accepted_as_rules(self):
        source=next(s for s in SOURCES if s[0]=='axis_bank_vehicle');evidence=saved_source(source)
        evidence['text']=evidence['text'].replace('Maximum Tenure Up to 7 years','Calculator 8 years')
        with self.assertRaises(ValueError):build_record('axis_bank_vehicle',evidence)
        evidence['text']='Page Not Found'
        with self.assertRaises(ValueError):build_record('axis_bank_vehicle',evidence)


if __name__=='__main__':unittest.main()
