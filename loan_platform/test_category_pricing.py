import copy
import unittest
from loan_platform.service import products,evaluate,Profile
from loan_platform.collect_multi_category import saved_source
from loan_platform.multi_category_sources import SOURCES
from loan_platform.multi_category_rules import build_record


class CategoryPricingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.products={p['id']:p for p in products()}

    def test_vehicle_rates_and_fees_do_not_cross_variants(self):
        for key,low,high in [('indian_vehicle_new_car',7.75,9.1),('indian_vehicle_used_car',9.8,11.9),('indian_vehicle_two_wheeler',9.15,10.65)]:
            rate=self.products[key]['raw']['product']['interest_rate']
            self.assertEqual((rate['starting_rate'],rate['maximum_rate']),(low,high))
            source=self.products[key]['sources'][rate['source_index']]
            self.assertIn('interest-rates-on-personal-segment',source['url'])
        fee=self.products['indian_vehicle_new_car']['raw']['product']['processing_fee']
        self.assertEqual(fee['fixed_amount'],1200)

    def test_fixed_fee_scenario_and_estimated_emi(self):
        result=evaluate(Profile(loan_amount=500000,loan_tenure_months=60),self.products['indian_vehicle_new_car'])
        self.assertGreater(result['cost']['monthly_emi'],0)
        self.assertEqual(result['processing_fee']['published_fee_cap_scenario'],1200)
        self.assertEqual(result['repayment_plus_fee_cap_excluding_taxes'],result['cost']['total_repayment']+1200)

    def test_gold_bullet_rate_does_not_create_emi_or_apply_to_emi_variant(self):
        bullet=self.products['indian_gold_bullet'];regular=self.products['indian_gold_emi']
        self.assertEqual(bullet['raw']['product']['interest_rate']['starting_rate'],9.35)
        self.assertIsNone(regular['raw']['product']['interest_rate']['starting_rate'])
        self.assertIsNone(evaluate(Profile(loan_amount=500000,loan_tenure_months=12),bullet)['cost'])

    def test_changed_price_evidence_fails_closed(self):
        source=next(s for s in SOURCES if s[0]=='axis_bank_vehicle');evidence=saved_source(source)
        evidence['text']=evidence['text'].replace('8.85% - 11.70%','0.00% - 0.00%')
        with self.assertRaises(ValueError):build_record('axis_bank_vehicle',evidence)

    def test_conditional_fees_and_conflicting_rates_not_flattened(self):
        fee=self.products['indian_home']['raw']['product']['processing_fee']
        self.assertEqual(fee['fee_type'],'conditional');self.assertIsNone(fee['fixed_amount'])
        rate=self.products['hdfc_home']['raw']['product']['interest_rate']
        self.assertIsNone(rate['starting_rate'])
        rate=self.products['canara_gold']['raw']['product']['interest_rate']
        self.assertEqual(rate['status'],'benchmark_only');self.assertIsNone(rate['starting_rate'])


if __name__=='__main__':unittest.main()
