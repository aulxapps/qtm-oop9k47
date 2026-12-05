import unittest,copy
from release_readiness import evaluate
SHA='a'*40
def complete():
 return {'repository':{'local_sha':SHA,'remote_sha':SHA,'private':True,'clean_worktree':True},'artwork':{'total':1091,'missing':0,'candidate':0,'approved':1091,'owner_review_complete':True,'approved_hashes_preserved':True,'visual_identity_passed':True},'games':{'original_count':26,'premium_count':63,'route_regression_passed':True,'complete_premium_art':63},'tests':{k:{'status':'passed','sha':SHA,'evidence':'test report','executed':5} for k in ('native_build','unit','ui')},'audio':{'character_voice_approved':True,'teacher_voice_approved':True,'commercial_licences_reviewed':True,'offline_playback_tested':True},'privacy':{'child_nickname_local_only_tested':True,'parent_controls_tested':True}}
class ReleaseTests(unittest.TestCase):
 def test_complete(self):self.assertTrue(evaluate(complete())['release_ready'])
 def test_missing_art(self):
  e=complete();e['artwork']['missing']=1;e['artwork']['approved']-=1;self.assertFalse(evaluate(e)['release_ready'])
 def test_pending_art_is_not_approval(self):
  e=complete();e['artwork']['candidate']=100;e['artwork']['approved']-=100;self.assertFalse(evaluate(e)['release_ready'])
 def test_prior_sha_tests(self):
  e=complete();e['tests']['ui']['sha']='b'*40;self.assertFalse(evaluate(e)['release_ready'])
 def test_static_only(self):
  e=complete();e['tests']['native_build']['status']='static-only';self.assertFalse(evaluate(e)['release_ready'])
 def test_zero_tests(self):
  e=complete();e['tests']['unit']['executed']=0;self.assertFalse(evaluate(e)['release_ready'])
 def test_missing_voice_approval(self):
  e=complete();e['audio']['character_voice_approved']=False;self.assertFalse(evaluate(e)['release_ready'])
 def test_empty_evidence(self):self.assertFalse(evaluate({})['release_ready'])
if __name__=='__main__':unittest.main()
