import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from fastapi.testclient import TestClient
from loan_platform.service import app, products, evaluate, Profile
from loan_platform.personal_rules import build_record
from loan_platform import collect_personal as collector
from loan_platform.banks import PUBLIC, PRIVATE, bank_directory


class PersonalCoverageTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app)
        self.catalogue={p['id']:p for p in products()}
        self.profile=dict(age=28,monthly_income=50000,employment_type='corporate',loan_amount=200000,loan_tenure_months=24,
                          credit_score=750,total_work_experience_months=36,current_employer_experience_months=24)

    def result(self, product_id, **changes):
        return evaluate(Profile(**(self.profile|changes)),self.catalogue[product_id])

    def check(self, result, criterion):
        return next(c['status'] for c in result['checks'] if c['name']==criterion)

    def test_rbi_scope_and_transparent_coverage(self):
        self.assertEqual(len(PUBLIC),12);self.assertEqual(len(PRIVATE),21)
        directory=self.client.get('/lenders').json()
        self.assertEqual(directory['total_banks'],33)
        self.assertEqual(len({b['lender'] for b in directory['banks']}),33)
        self.assertGreaterEqual(directory['represented_banks'],25)
        self.assertGreaterEqual(directory['evaluable_banks'],24)
        self.assertLess(directory['evaluable_banks'],directory['total_banks'])
        self.assertFalse(any('attempts' in b for b in directory['banks']))

    def test_unverified_banks_are_not_fabricated_products(self):
        banks=bank_directory(list(self.catalogue.values()))
        for bank in banks:
            if bank['product_count']==0:
                self.assertNotIn(bank['lender'],{p['lender'] for p in self.catalogue.values() if p['category']=='personal'})
                self.assertTrue(bank['issue'])

    def test_canara_has_real_supported_product_but_legacy_evidence_stays_insufficient(self):
        self.assertTrue(self.catalogue['canara_ready_cash']['evaluation_available'])
        self.assertFalse(self.catalogue['canara_bank']['evaluation_available'])
        self.assertEqual(self.check(self.result('canara_ready_cash',credit_score=650),'Credit Score'),'FAIL')
        self.assertEqual(self.check(self.result('canara_ready_cash',age=56),'Age'),'FAIL')

    def test_bandhan_employment_specific_maturity_age(self):
        self.assertEqual(self.check(self.result('bandhan_personal',age=59,loan_tenure_months=24),'Age'),'FAIL')
        self.assertEqual(self.check(self.result('bandhan_personal',age=59,loan_tenure_months=24,employment_type='self_employed'),'Age'),'PASS')
        self.assertEqual(self.check(self.result('bandhan_personal',age=22,employment_type='self_employed'),'Age'),'FAIL')
        self.assertEqual(self.check(self.result('bandhan_personal',employment_type=None),'Age'),'UNKNOWN')

    def test_pnb_typo_is_not_interpreted_as_72_year_tenure(self):
        r=self.result('pnb_swaagat_personal',loan_tenure_months=120)
        self.assertEqual(self.check(r,'Loan Tenure'),'UNKNOWN')
        self.assertIsNone(r['terms']['tenure']['max'])

    def test_indusind_salary_rule_not_applied_to_self_employed(self):
        r=self.result('indusind_personal',monthly_income=10000,employment_type='self_employed')
        self.assertEqual(self.check(r,'Monthly Income'),'UNKNOWN')

    def test_uco_scoped_extraction_does_not_pick_pensioner_tenure(self):
        record=self.catalogue['uco_cash_personal']
        self.assertEqual(record['terms']['tenure']['max'],60)
        self.assertEqual(record['terms']['loan_amount']['max'],1000000)

    def test_info_only_dhanlaxmi_does_not_enter_recommendations(self):
        self.assertFalse(self.catalogue['dhanlaxmi_dhanam_personal']['evaluation_available'])
        self.assertEqual(self.result('dhanlaxmi_dhanam_personal')['overall_status'],'INSUFFICIENT_SOURCE_EVIDENCE')
        results=self.client.post('/evaluate',json={'profile':self.profile}).json()
        self.assertNotIn('dhanlaxmi_dhanam_personal',[r['product_id'] for r in results])

    def test_city_union_numeric_criteria_are_not_offer_approval(self):
        result=self.result('city_union_pqpl_personal')
        self.assertEqual(result['overall_status'],'CONDITIONAL')
        self.assertEqual(self.check(self.result('city_union_pqpl_personal',credit_score=730),'Credit Score'),'FAIL')

    def test_federal_published_range_and_fee_scenario(self):
        result=self.result('federal_digital_personal')
        self.assertEqual(result['cost']['annual_rate'],11.99)
        self.assertEqual(result['processing_fee']['published_fee_cap_scenario'],4000)

    def test_employee_filter_uses_reviewed_scope_rules(self):
        ids={p['id'] for p in self.client.get('/products?category=personal&employment_type=self_employed').json()}
        self.assertNotIn('union_personal_private',ids)
        self.assertIn('state_bank_of_india',ids)

    def test_changed_official_evidence_is_rejected(self):
        root=Path(__file__).resolve().parents[1]
        evidence=json.loads((root/'data/raw/personal_expansion/canara_ready_cash.json').read_text(encoding='utf-8'))
        changed=copy.deepcopy(evidence);changed['text']=changed['text'].replace('CIC Score: 700 & above','CIC Score: 900 & above')
        with self.assertRaises(ValueError):build_record(changed)

    def test_failed_collection_preserves_previous_record(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);target=root/'data/catalogue/test.json';target.parent.mkdir(parents=True)
            target.write_text('{"preserved":true}',encoding='utf-8')
            job=dict(id='test',lender='Test Bank',success=False,error='403 Forbidden',previous_record_preserved=True)
            with patch.object(collector,'ROOT',root),patch.object(collector,'SOURCES',[('test','Test Bank','Test Product','https://example.com')]),patch.object(collector,'fetch_source',return_value=job):
                self.assertFalse(collector.collect())
            self.assertEqual(json.loads(target.read_text()),{'preserved':True})

    def test_browser_profile_does_not_enter_metros_watched_mobile_tree(self):
        profile_paths=[]
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            def render(arguments,**kwargs):
                profile=Path(next(a.split('=',1)[1] for a in arguments if a.startswith('--user-data-dir=')))
                profile_paths.append(profile)
                self.assertFalse(profile.is_relative_to(root/'mobile'))
                self.assertNotIn('--ignore-certificate-errors',arguments)
                return SimpleNamespace(returncode=0,stdout=('<html><title>Public personal loan</title><body>'+('Public product terms. '*20)+'</body></html>').encode())
            with patch.object(collector,'ROOT',root),patch.object(collector.subprocess,'run',side_effect=render):
                result=collector.fetch_browser_source(('idbi_personal','IDBI Bank','IDBI Personal Loan','https://www.idbi.bank.in/faq-personal-loan.aspx'))
            self.assertTrue(result['success'])
        for path in profile_paths:
            path.rmdir()


if __name__=='__main__':
    unittest.main()
