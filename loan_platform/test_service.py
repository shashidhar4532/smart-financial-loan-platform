import copy
import unittest
from fastapi.testclient import TestClient
from loan_platform.service import app, products, evaluate, Profile, emi

class FinancialTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.profile = dict(age=28, monthly_income=50000, employment_type="corporate",
                            total_work_experience_months=36, current_employer_experience_months=24,
                            credit_score=750, loan_amount=500000, loan_tenure_months=60)
        catalogue = {p['id']:p for p in products()}
        self.sbi, self.hdfc = catalogue['state_bank_of_india'], catalogue['hdfc_bank']

    def result(self, product=None, **overrides):
        return evaluate(Profile(**(self.profile | overrides)), product or self.hdfc)

    def status(self, result, criterion):
        return next(c["status"] for c in result["checks"] if c["name"] == criterion)

    def test_normal_profile_conditional(self):
        self.assertEqual(self.result()["overall_status"], "CONDITIONAL")

    def test_failures(self):
        for values, criterion in [(dict(monthly_income=1000),"Monthly Income"),
                                  (dict(loan_amount=6000000),"Loan Amount"), (dict(age=20),"Age")]:
            with self.subTest(values=values):
                r=self.result(**values)
                self.assertEqual(self.status(r,criterion),"FAIL")
                self.assertTrue(r["overall_status"].startswith("NOT_"))

    def test_self_employed(self):
        self.assertEqual(self.status(self.result(employment_type="self_employed"),"Employment"),"FAIL")
        self.assertEqual(self.status(self.result(self.sbi,employment_type="self_employed"),"Employment"),"UNKNOWN")

    def test_tenure_conflict(self):
        for months in (3, 6, 12, 60, 72, 100):
            with self.subTest(months=months):
                self.assertEqual(self.status(self.result(loan_tenure_months=months),"Loan Tenure"),"UNKNOWN")
        self.assertEqual(len(self.hdfc["raw"]["product"]["tenure"]["published_ranges"]),2)

    def test_unpublished_sbi_tenure(self):
        self.assertEqual(self.status(self.result(self.sbi),"Loan Tenure"),"UNKNOWN")

    def test_ideal_not_minimum(self):
        self.assertNotEqual(self.status(self.result(credit_score=650),"Credit Score"),"FAIL")

    def test_missing_fields(self):
        r=evaluate(Profile(loan_amount=500000,loan_tenure_months=60),self.hdfc)
        self.assertEqual(r["overall_status"],"CONDITIONAL")
        self.assertEqual(self.status(r,"Age"),"UNKNOWN")

    def test_boundaries(self):
        for age in (21,60):
            self.assertEqual(self.status(self.result(age=age),"Age"),"PASS")
        for amount in (25000,5000000):
            self.assertEqual(self.status(self.result(loan_amount=amount),"Loan Amount"),"PASS")
        for amount in (24999,5000001):
            self.assertEqual(self.status(self.result(loan_amount=amount),"Loan Amount"),"FAIL")

    def test_multiple_failures(self):
        r=self.result(age=20,monthly_income=100,loan_amount=6000000)
        self.assertGreaterEqual(sum(c["status"]=="FAIL" for c in r["checks"]),3)

    def test_government_age_exception_requires_confirmation(self):
        self.assertEqual(self.status(self.result(self.sbi,age=61,employment_type="government"),"Age"),"UNKNOWN")
        self.assertEqual(self.status(self.result(self.sbi,age=61,employment_type="corporate"),"Age"),"FAIL")

    def test_emi(self):
        self.assertEqual(emi(12000,0,12)["monthly_emi"],1000)
        self.assertAlmostEqual(emi(500000,10,60)["monthly_emi"],10623.52,places=2)

    def test_fee_scenarios_preserve_unknown_exact_cost(self):
        self.assertEqual(self.result(self.sbi)["processing_fee"]["published_fee_cap_scenario"],7500)
        self.assertEqual(self.result()["processing_fee"]["published_fee_cap_scenario"],6500)
        self.assertIsNone(self.result()["processing_fee"]["estimate"])

    def test_validation(self):
        for body in [dict(principal=-1,annual_rate=10,months=12),dict(principal=1,annual_rate=10,months=1.5)]:
            self.assertEqual(self.client.post('/emi',json=body).status_code,422)

    def test_api_selection(self):
        r=self.client.post('/evaluate',json={'profile':self.profile,'product_ids':['not-real']})
        self.assertEqual(r.status_code,404)
        r=self.client.post('/evaluate',json={'profile':self.profile})
        self.assertEqual(r.status_code,200)
        self.assertGreaterEqual(len(r.json()),6)
        self.assertTrue(all(p['category']=='personal' for p in r.json()))
        self.assertNotIn('canara_bank',[p['product_id'] for p in r.json()])

if __name__ == '__main__':
    unittest.main()
