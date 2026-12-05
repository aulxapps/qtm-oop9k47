import unittest
from check_fact_lookup import parse_wordbook,evaluate,verify_runtime_lookup,decode_string
DECL='private static let table: [(id: String, title: String, icon: String, words: String)] = [\n'
def table(rows):return DECL+'\n'.join(rows)+'\n]'
RUNTIME='''return Dictionary(f.entries.map { ($0.word.lowercased(), $0.fact) }, uniquingKeysWith: { a, _ in a })
static func fact(_ word: String) -> String? { byWord[word.lowercased()] }'''
class FactLookupTests(unittest.TestCase):
 def test_actual_row_syntax(self):
  r=parse_wordbook(table(['("toys", "Toys", "🪀", "yo-yo=🪀, kiwi fruit=🥝"),']),1,2)
  self.assertEqual(r,[('toys','yo-yo'),('toys','kiwi fruit')])
 def test_missing_key_despite_matching_asset_id(self):
  r=evaluate([('toys','yo-yo')],[{'id':'obj_yoyo','word':'yoyo','fact':'A toy.'}])
  self.assertFalse(r['passed']);self.assertEqual(r['missing_lookup'][0]['existing_fact_word'],'yoyo')
 def test_correct_key_and_case(self):
  self.assertTrue(evaluate([('toys','yo-yo')],[{'id':'obj_yoyo','word':'YO-YO','fact':'A toy.'}])['passed'])
 def test_duplicate_word_keys(self):
  r=evaluate([('toys','yo-yo')],[{'id':'obj_yoyo','word':'yo-yo','fact':'One.'},{'id':'obj_other','word':'YO-YO','fact':'Two.'}])
  self.assertFalse(r['passed'])
 def test_wrong_id(self):
  self.assertFalse(evaluate([('toys','yo-yo')],[{'id':'obj_other','word':'yo-yo','fact':'A toy.'}])['passed'])
 def test_parse_fail_closed(self):
  with self.assertRaises(ValueError):parse_wordbook(table(['someNewRowRepresentation()']),1,1)
 def test_wrong_count(self):
  with self.assertRaises(ValueError):parse_wordbook(table(['("toys", "Toys", "🪀", "yo-yo"),']),1,2)
 def test_duplicate_catalogue(self):
  with self.assertRaises(ValueError):parse_wordbook(table(['("toys", "Toys", "🪀", "yo-yo, YO-YO"),']),1,2)
 def test_runtime_lookup_guard(self):
  verify_runtime_lookup(RUNTIME)
  with self.assertRaises(ValueError):verify_runtime_lookup(RUNTIME.replace('word.lowercased()','word'))
 def test_swift_escape(self):
  self.assertEqual(decode_string(r'"\u{1F600}"'),'😀')
  with self.assertRaises(ValueError):decode_string(r'"\(foo)"')
if __name__=='__main__':unittest.main()
