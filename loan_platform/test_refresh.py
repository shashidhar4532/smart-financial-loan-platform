import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from loan_platform import refresh as worker

class RefreshSafetyTests(unittest.TestCase):
    def test_failed_refresh_preserves_existing_data(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/'data'/'processed').mkdir(parents=True)
            normalized=root/'data'/'normalized'
            normalized.mkdir()
            old=normalized/'state_bank_of_india_personal_loan_normalized_v2.json'
            old.write_text('{"lender":"Existing record"}',encoding='utf-8')
            for name in ('loan_data_normalizer.py','hdfc_personal_normalizer.py'):
                (root/name).write_text('raise RuntimeError("fetch failed")',encoding='utf-8')
            with patch.object(worker,'ROOT',root):
                self.assertFalse(worker.refresh())
            self.assertEqual(json.loads(old.read_text())['lender'],'Existing record')
            reports=list((root/'data'/'refresh_reports').glob('*.json'))
            self.assertEqual(len(reports),1)
            self.assertFalse(json.loads(reports[0].read_text())['jobs'][0]['success'])

if __name__=='__main__':
    unittest.main()
