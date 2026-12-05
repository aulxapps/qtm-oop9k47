import tempfile,json,unittest
from pathlib import Path
from validate_fact_packs import validate
class FactTests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.ledger=self.p/'a.csv';self.ledger.write_text('file\nobj_test.png\n')
 def tearDown(self):self.d.cleanup()
 def pack(self,name,e,lang='en-AU'):
  f=self.p/name;f.write_text(json.dumps({'schema':1,'language':lang,'entries':e}));return f
 def test_valid(self):
  p=self.pack('a.json',[{'id':'obj_test','word':'test','fact':'This is a test.'}]);self.assertEqual(validate(self.ledger,[p])['error_count'],0)
 def test_duplicate(self):
  e=[{'id':'obj_test','word':'test','fact':'This is a test.'}];a=self.pack('a.json',e);b=self.pack('b.json',e);self.assertEqual(validate(self.ledger,[a,b])['error_count'],1)
 def test_unknown(self):
  p=self.pack('a.json',[{'id':'obj_wrong','word':'wrong','fact':'Unknown.'}]);self.assertEqual(validate(self.ledger,[p])['error_count'],1)
 def test_long(self):
  p=self.pack('a.json',[{'id':'obj_test','word':'test','fact':'a'*151}]);self.assertEqual(validate(self.ledger,[p])['error_count'],1)
 def test_control(self):
  p=self.pack('a.json',[{'id':'obj_test','word':'te\nst','fact':'Test.'}]);self.assertEqual(validate(self.ledger,[p])['error_count'],1)
if __name__=='__main__':unittest.main()
