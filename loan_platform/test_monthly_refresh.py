import json
import tempfile
import unittest
from datetime import datetime,timedelta,timezone
from pathlib import Path
from unittest.mock import patch
from loan_platform import monthly_refresh as monthly


class MonthlyTests(unittest.TestCase):
    def test_exact_thirty_day_boundary(self):
        now=datetime(2026,11,17,tzinfo=timezone.utc)
        state={'next_due_utc':(now+timedelta(days=30)).isoformat()}
        self.assertFalse(monthly.due(state,now+timedelta(days=29,hours=23)))
        self.assertTrue(monthly.due(state,now+timedelta(days=30)))
        self.assertTrue(monthly.due(state,now+timedelta(days=50)))

    def test_manifest_covers_every_current_product_and_document_source(self):
        from loan_platform.service import products
        from loan_platform.document_checklists import SOURCE_URLS,SPECS
        manifest=monthly.manifest(products());urls={s['url'] for s in manifest}
        self.assertEqual(len(urls),len(manifest))
        for product in products():
            for source in product['sources']:self.assertIn(source['url'],urls)
        for key in SPECS:self.assertIn(SOURCE_URLS[key],urls)

    def test_scheduling_skips_early_runs_and_catches_up(self):
        now=datetime(2026,11,17,tzinfo=timezone.utc);calls=[]
        def worker(catalogue,run_id):calls.append(run_id);return {'products':[],'documents':[],'sources':[]}
        with tempfile.TemporaryDirectory() as directory,patch.object(monthly,'ROOT',Path(directory)):
            first=monthly.execute(now=now,runner=worker)
            self.assertEqual(first['status'],'SUCCESS')
            self.assertEqual(monthly.execute(now=now+timedelta(days=1),runner=worker)['status'],'NOT_DUE')
            self.assertEqual(monthly.execute(now=now+timedelta(days=31),runner=worker)['status'],'SUCCESS')
            self.assertEqual(len(calls),2)

    def test_crashed_worker_writes_report_and_retries_next_day(self):
        now=datetime(2026,11,17,tzinfo=timezone.utc)
        def worker(*args):raise RuntimeError('Fixture failure')
        with tempfile.TemporaryDirectory() as directory,patch.object(monthly,'ROOT',Path(directory)):
            result=monthly.execute(now=now,runner=worker)
            self.assertEqual(result['status'],'ERROR')
            self.assertEqual(datetime.fromisoformat(result['next_due_utc']),now+timedelta(days=1))
            self.assertTrue((Path(directory)/'data/refresh_reports/monthly/latest.json').exists())

    def test_partial_run_is_reported_without_claiming_success(self):
        worker=lambda *args:dict(products=[dict(id='x',status='REVIEW_REQUIRED')],documents=[],sources=[])
        with tempfile.TemporaryDirectory() as directory,patch.object(monthly,'ROOT',Path(directory)):
            self.assertEqual(monthly.execute(runner=worker)['status'],'PARTIAL')

    def test_loss_or_conflict_change_cannot_replace_working_record(self):
        old=dict(lender='Bank',product={'rate':9.5,'tenure':{'status':'conflicting_source_values'}})
        with tempfile.TemporaryDirectory() as directory,patch.object(monthly,'ROOT',Path(directory)):
            target=Path(directory)/'data/catalogue/test.json';monthly.save(target,old)
            before=target.read_bytes()
            with self.assertRaises(ValueError):monthly.activate(Path('data/catalogue/test.json'),dict(lender='Bank',product={'rate':None}),'fixture')
            self.assertEqual(before,target.read_bytes())
            with self.assertRaises(ValueError):monthly.guard(old,dict(lender='Bank',product={'rate':9.5,'tenure':{'status':'resolved'}}))

    def test_valid_update_has_restorable_history(self):
        old=dict(lender='Bank',product={'rate':9.5});new=dict(lender='Bank',product={'rate':9.6})
        with tempfile.TemporaryDirectory() as directory,patch.object(monthly,'ROOT',Path(directory)):
            target=Path(directory)/'data/catalogue/test.json';monthly.save(target,old)
            self.assertTrue(monthly.activate(Path('data/catalogue/test.json'),new,'fixture'))
            self.assertEqual(json.loads(target.read_text(encoding='utf8')),new)
            backup=Path(directory)/'data/history/monthly/fixture/data/catalogue/test.json'
            self.assertEqual(json.loads(backup.read_text(encoding='utf8')),old)

    def test_concurrent_run_cannot_acquire_same_lock(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'run.lock'
            with monthly.exclusive(path):
                with self.assertRaises(OSError):
                    with monthly.exclusive(path):pass
            with monthly.exclusive(path):pass

    def test_activation_cannot_write_outside_project_data(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(monthly,'ROOT',Path(directory)):
            with self.assertRaises(ValueError):monthly.activate(Path('../outside.json'),{},'fixture')


if __name__=='__main__':unittest.main()
