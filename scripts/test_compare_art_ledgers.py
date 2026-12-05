import tempfile,csv,unittest
from pathlib import Path
from compare_art_ledgers import compare
class TestLedger(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name)
 def tearDown(self):self.d.cleanup()
 def make(self,name,rows):
  p=self.p/name
  with p.open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=['file','status','games','sha256']);w.writeheader()
   for n,s,h in rows:w.writerow({'file':n,'status':s,'games':'game1 game2','sha256':h})
  return p
 def test_missing_delta(self):
  a=self.make('a.csv',[('a','missing',''),('b','missing','')]);b=self.make('b.csv',[('b','missing',''),('c','missing','')])
  r=compare(a,b);self.assertEqual(r['no_longer_missing'],['a']);self.assertEqual(r['newly_missing'],['c'])
 def test_full_preserve(self):
  a=self.make('a.csv',[('a','approved','x'),('b','missing','')]);b=self.make('b.csv',[('a','approved','x'),('b','candidate','y')])
  r=compare(a,b,'full');self.assertEqual(r['approved_hash_comparisons'],1);self.assertEqual(r['no_longer_missing'],['b']);self.assertFalse(r['approved_regressions'])
 def test_approval_regression(self):
  a=self.make('a.csv',[('a','approved','x')]);b=self.make('b.csv',[('a','candidate','x')]);self.assertEqual(compare(a,b,'full')['approved_regressions'],['a'])
 def test_hash_mutation(self):
  a=self.make('a.csv',[('a','approved','x')]);b=self.make('b.csv',[('a','approved','y')]);self.assertEqual(compare(a,b,'full')['approved_hash_changes'],['a'])
 def test_duplicate(self):
  a=self.make('a.csv',[('a','missing',''),('a','missing','')]);b=self.make('b.csv',[])
  with self.assertRaises(ValueError):compare(a,b)
if __name__=='__main__':unittest.main()
