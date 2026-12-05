import csv, os, sys, tempfile, unittest, zipfile, io
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from preflight_candidates import report,files
class PreflightTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.p=Path(self.t.name);self.ledger=self.p/'missing.csv'
  with self.ledger.open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=['status','file','size','kind']);w.writeheader();w.writerow({'status':'missing','file':'obj_test.png','size':'1024×1024 on mint','kind':'sprite'})
 def tearDown(self):self.t.cleanup()
 def image(self,size=(1024,1024),name='obj_test.png'):
  im=Image.new('RGB',size,(142,213,168));d=ImageDraw.Draw(im);d.ellipse((100,100,size[0]-100,size[1]-100),fill=(255,160,50));p=self.p/name;im.save(p);return p
 def test_valid(self):
  a=report(self.ledger,[self.image()]);self.assertEqual(a['hard_error_count'],0);self.assertGreater(a['results'][0]['estimate']['box_fill'],.65)
 def test_wrong_size(self):
  self.assertEqual(report(self.ledger,[self.image((512,512))])['hard_error_count'],1)
 def test_unknown_filename(self):
  self.assertEqual(report(self.ledger,[self.image(name='missing_unknown.png')])['hard_error_count'],1)
 def test_duplicate_name(self):
  p=self.image();z=self.p/'a.zip'
  with zipfile.ZipFile(z,'w') as f:f.write(p,p.name)
  self.assertEqual(report(self.ledger,[p,z])['hard_error_count'],2)
 def test_unsafe_zip(self):
  p=self.p/'a.zip'
  with zipfile.ZipFile(p,'w') as z:z.writestr('../bad.png',b'not image')
  with self.assertRaises(ValueError):list(files([p]))
 def test_nonimage(self):
  p=self.p/'obj_test.png';p.write_bytes(b'not PNG');self.assertEqual(report(self.ledger,[p])['hard_error_count'],1)
 def test_floating_parts(self):
  im=Image.new('RGB',(1024,1024),(142,213,168));d=ImageDraw.Draw(im);d.ellipse((200,200,700,700),fill=(255,160,50))
  for i in range(14):d.rectangle((760,120+i*60,800,150+i*60),fill=(120,120,250))
  p=self.p/'obj_test.png';im.save(p);r=report(self.ledger,[p])['results'][0]
  self.assertEqual(r['errors'],[]);self.assertTrue(any('float apart' in a for a in r['advisories']))
 def test_joined_parts_no_advisory(self):
  r=report(self.ledger,[self.image()])['results'][0];self.assertEqual(r['advisories'],[])
if __name__=='__main__':unittest.main()
