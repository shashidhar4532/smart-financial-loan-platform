import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from loan_platform.service import app,products


class ProductComparisonTests(unittest.TestCase):
    def setUp(self):self.client=TestClient(app)

    def test_comparison_needs_only_product_ids_and_preserves_selection_order(self):
        ids=['hdfc_bank','state_bank_of_india']
        with patch('loan_platform.service.evaluate',side_effect=AssertionError('Comparison must not evaluate a person')):
            result=self.client.post('/compare-products',json={'category':'personal','product_ids':ids})
        self.assertEqual(result.status_code,200);data=result.json()
        self.assertFalse(data['profile_required']);self.assertEqual(data['mode'],'published_terms')
        self.assertEqual([p['id'] for p in data['products']],ids)
        self.assertTrue(all(p['sources'] and p['terms'] for p in data['products']))
        self.assertNotIn('overall_status',data)

    def test_all_categories_can_compare_published_terms_without_personal_data(self):
        catalogue=products()
        for category in ('personal','home','education','vehicle','gold'):
            ids=[p['id'] for p in catalogue if p['category']==category][:2]
            result=self.client.post('/compare-products',json={'category':category,'product_ids':ids})
            self.assertEqual(result.status_code,200);self.assertEqual(len(result.json()['products']),2)

    def test_information_only_product_is_not_excluded_from_comparison(self):
        result=self.client.post('/compare-products',json={'category':'personal','product_ids':['canara_bank','state_bank_of_india']})
        self.assertEqual(result.status_code,200)
        self.assertIn('canara_bank',[p['id'] for p in result.json()['products']])

    def test_invalid_selection_and_personal_profile_are_rejected(self):
        base={'category':'personal','product_ids':['hdfc_bank','state_bank_of_india']}
        for body in [base|{'product_ids':[]},base|{'product_ids':['hdfc_bank']},base|{'profile':{'monthly_income':50000}}]:
            self.assertEqual(self.client.post('/compare-products',json=body).status_code,422)
        self.assertEqual(self.client.post('/compare-products',json=base|{'product_ids':['hdfc_bank','hdfc_bank']}).status_code,400)
        self.assertEqual(self.client.post('/compare-products',json=base|{'product_ids':['hdfc_bank','missing']} ).status_code,404)
        self.assertEqual(self.client.post('/compare-products',json=base|{'product_ids':['hdfc_bank','canara_gold']} ).status_code,400)


if __name__=='__main__':unittest.main()
