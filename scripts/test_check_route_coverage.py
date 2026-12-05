import csv,json,tempfile,unittest
from pathlib import Path
from check_route_coverage import check,REQUIRED
class RouteCoverage(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.p=Path(self.t.name);self.cat=self.p/'cat.json';self.csv=self.p/'matrix.csv'
  self.cat.write_text(json.dumps({'routes':[{'id':'frog','group':'original'},{'id':'words','group':'premium'}]}))
  self.rows=[dict(route_id=k,group=v,source_evidence='Scene.swift:12',native_evidence='',not_applicable_reason='',**{f:'source-confirmed' for f in REQUIRED}) for k,v in [('frog','original'),('words','premium')]]
 def tearDown(self):self.t.cleanup()
 def runcheck(self):
  with self.csv.open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=['route_id','group','source_evidence','native_evidence','not_applicable_reason',*REQUIRED]);w.writeheader();w.writerows(self.rows)
  return check(self.cat,self.csv,False)
 def test_source_not_native(self):
  r=self.runcheck();self.assertFalse(r['errors']);self.assertFalse(r['native_complete'])
 def test_native_requires_evidence(self):
  self.rows[0]['music']='native-confirmed';self.assertTrue(self.runcheck()['errors'])
 def test_missing_route(self):
  self.rows.pop();self.assertIn('missing route: words',self.runcheck()['errors'])
 def test_duplicate(self):
  self.rows.append(self.rows[0].copy());self.assertTrue(self.runcheck()['errors'])
 def test_unknown(self):
  self.rows[0]['route_id']='other';self.assertTrue(self.runcheck()['errors'])
 def test_na_reason(self):
  self.rows[0]['educational_narration']='not-applicable';self.assertTrue(self.runcheck()['errors'])
 def test_core_na_never(self):
  self.rows[0]['music']='not-applicable';self.rows[0]['not_applicable_reason']='not used';self.assertTrue(self.runcheck()['errors'])
 def test_real_native(self):
  for r in self.rows:
   r.update({f:'native-confirmed' for f in REQUIRED});r['native_evidence']='xcresult:test ID'
  self.assertTrue(self.runcheck()['native_complete'])
if __name__=='__main__':unittest.main()
