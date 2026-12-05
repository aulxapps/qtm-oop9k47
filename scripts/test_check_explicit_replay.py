import unittest
from check_explicit_replay import check_scene,section,method
GOOD='''final class Demo: PlaygroundScene {
    private func replayPrompt() {
        guard !moving, t - lastReplayAt >= 0.8 else { return }
        if LearningNarration.enabled { LearningNarrator.shared.say(currentWord) } else { Phonics.shared.say(currentWord) }
    }
    override func handleTap(at p: CGPoint) -> Bool {
        if picture.contains(p) { replayPrompt(); return true }
        return false
    }
    override func performAccessibilityAction(_ name: String) {
        if name == "Hear it again" { replayPrompt() }
    }
}
'''
def chk(s):return check_scene(s,'picture.contains(p)','!moving','Phonics.shared.say(currentWord)')
class Checks(unittest.TestCase):
 def test_valid(self):self.assertEqual(chk(GOOD),[])
 def test_gate(self):self.assertIn('developer gated teacher replay missing',chk(GOOD.replace('LearningNarration.enabled','true')))
 def test_cooldown(self):self.assertIn('0.8-second replay guard missing',chk(GOOD.replace('0.8','0.2')))
 def test_missing_guard(self):self.assertIn('replay guard missing',chk(GOOD.replace('!moving','true')))
 def test_missing_voice(self):self.assertIn('current teaching voice missing',chk(GOOD.replace('Phonics.shared.say(currentWord)','pass()')))
 def test_missing_touch(self):self.assertIn('touch replay connection missing',chk(GOOD.replace('picture.contains(p) { replayPrompt()','picture.contains(p) { noop()')))
 def test_missing_access(self):self.assertIn('VoiceOver replay dispatch missing',chk(GOOD.replace('name == "Hear it again" { replayPrompt()','name == "Hear it again" { noop()')))
 def test_no_mutation(self):self.assertIn('replay mutates gameplay',chk(GOOD.replace('Phonics.shared.say(currentWord)','Phonics.shared.say(currentWord); game.startAgain()')))
 def test_section(self):self.assertNotIn('Other',section(GOOD+'final class Other: PlaygroundScene {}','Demo'))
 def test_method(self):self.assertNotIn('handleTap',method(GOOD,'replayPrompt'))
if __name__=='__main__':unittest.main()
