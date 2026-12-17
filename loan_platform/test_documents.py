import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from loan_platform.service import app
from loan_platform.document_checklists import ROOT,SPECS,build,checklists,collect


class DocumentTests(unittest.TestCase):
    def test_every_category_has_source_backed_multilingual_documents(self):
        for category in ('personal','home','education','vehicle','gold'):
            data=checklists(category);self.assertGreaterEqual(len({r['lender'] for r in data['checklists']}),3)
            for record in data['checklists']:
                self.assertEqual(record['category'],category);self.assertTrue(record['source']['url'].startswith('https://'))
                for item in record['items']:
                    self.assertTrue(item['evidence']);self.assertEqual(set(item['labels']),{'en','hi','kn'})

    def test_education_vehicle_home_gold_lists_are_not_interchanged(self):
        ids=lambda category:{item['id'] for record in checklists(category)['checklists'] for item in record['items']}
        self.assertIn('admission',ids('education'));self.assertIn('expenses',ids('education'));self.assertNotIn('vehicle_quote',ids('education'))
        self.assertIn('vehicle_quote',ids('vehicle'));self.assertIn('valuation',ids('vehicle'));self.assertNotIn('admission',ids('vehicle'))
        self.assertIn('title13',ids('home'));self.assertNotIn('salary6',ids('gold'))

    def test_personal_kyc_exception_and_digital_conflict_are_preserved(self):
        sbi=build('docs_sbi_personal');hdfc=build('docs_hdfc_personal')
        self.assertEqual(sbi['caveat'],'sbi_kyc');self.assertIn('No need to submit fresh',sbi['caveat_evidence'])
        self.assertEqual(hdfc['caveat'],'digital_conflict');self.assertEqual(hdfc['items'][0]['condition'],'salaried')

    def test_api_validates_category_product_and_never_substitutes_another_bank(self):
        client=TestClient(app)
        self.assertEqual(client.get('/documents?category=wrong').status_code,422)
        self.assertEqual(client.get('/documents?category=home&product_id=not_a_product').status_code,404)
        self.assertEqual(client.get('/documents?category=home&product_id=canara_gold').status_code,400)
        data=client.get('/documents?category=gold&product_id=canara_gold').json();self.assertEqual(data['checklists'],[])
        self.assertEqual(data['products'][0]['document_status'],'NOT_VERIFIED')
        data=client.get('/documents?category=vehicle&product_id=indian_vehicle_new_car').json()
        self.assertEqual(len(data['checklists']),1);self.assertEqual(data['checklists'][0]['lender'],'Indian Bank')

    def test_expanded_sources_validate_and_reference_real_products(self):
        from loan_platform.service import products
        catalogue={p['id']:p for p in products()}
        for key in SPECS:
            record=build(key)
            self.assertTrue(record['items'])
            for product_id in record['product_ids']:
                self.assertIn(product_id,catalogue)
                self.assertEqual(catalogue[product_id]['category'],record['category'])
                self.assertEqual(catalogue[product_id]['lender'],record['lender'])

    def test_expanded_product_checklists_keep_conditions_and_bank_identity(self):
        data=checklists('gold','icici_gold')['checklists']
        self.assertEqual([r['lender'] for r in data],['ICICI Bank'])
        self.assertIn('landholding',{i['id'] for i in data[0]['items']})
        self.assertNotIn('income',{i['id'] for i in data[0]['items']})
        axis=build('docs_axis_personal')
        self.assertEqual(axis['caveat'],'axis_variants')
        self.assertTrue(axis['caveat_evidence'])
        hdfc=build('hdfc_bank_education')
        self.assertEqual(next(i['condition'] for i in hdfc['items'] if i['id']=='itr2'),'self_employed')

    def test_every_catalogue_product_has_explicit_document_coverage(self):
        from loan_platform.service import products
        catalogue=products();client=TestClient(app);seen=set()
        for category in ('personal','home','education','vehicle','gold'):
            reply=client.get('/documents',params={'category':category}).json()
            self.assertEqual({p['id'] for p in reply['products']},{p['id'] for p in catalogue if p['category']==category})
            records={r['id']:r for r in reply['checklists']}
            for product in reply['products']:
                seen.add(product['id'])
                self.assertEqual(product['document_status'],'PUBLISHED_EXCERPT' if product['checklist_ids'] else 'NOT_VERIFIED')
                for key in product['checklist_ids']:
                    self.assertIn(product['id'],records[key]['product_ids'])
                    self.assertEqual(product['lender'],records[key]['lender'])
        self.assertEqual(seen,{p['id'] for p in catalogue})

    def test_shared_source_sections_do_not_mix_loan_requirements(self):
        gold=build('docs_pnb_gold');education=build('docs_pnb_education')
        self.assertEqual([i['id'] for i in gold['items']],['gold_application'])
        self.assertIn('admission',{i['id'] for i in education['items']})
        self.assertNotIn('gold_application',{i['id'] for i in education['items']})
        self.assertTrue(education['caveat_evidence'])

    def test_product_filtered_response_only_contains_that_product(self):
        reply=TestClient(app).get('/documents?category=vehicle&product_id=union_vehicle_two_wheeler').json()
        self.assertEqual([p['id'] for p in reply['products']],['union_vehicle_two_wheeler'])
        self.assertEqual(reply['checklists'],[])

    def test_raw_source_tampering_is_rejected(self):
        with patch.object(Path,'read_bytes',return_value=b'tampered source'):
            with self.assertRaisesRegex(ValueError,'hash/path mismatch'):build('docs_uco_personal')

    def test_changed_document_evidence_fails_closed(self):
        evidence=json.loads((ROOT/'data/raw/multi_category/canara_education.json').read_text(encoding='utf8'))
        evidence['text']=evidence['text'].replace('Proof of admission to the course.','UNVERIFIED')
        with patch.object(Path,'read_text',return_value=json.dumps(evidence)):
            with self.assertRaises(ValueError):build('canara_education')

    def test_failed_collection_preserves_existing_checklist(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);target=root/'data/document_checklists/hdfc_bank_gold.json';target.parent.mkdir(parents=True);target.write_text('existing verified record')
            with patch('loan_platform.document_checklists.ROOT',root),patch('loan_platform.document_checklists.SPECS',{'hdfc_bank_gold':SPECS['hdfc_bank_gold']}),patch('loan_platform.document_checklists.build',side_effect=ValueError('Source changed')):
                self.assertFalse(collect())
            self.assertEqual(target.read_text(),'existing verified record')


if __name__=='__main__':unittest.main()
