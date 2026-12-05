"""Read-only source wiring check for the seven Oopsy replay routes.
This checks explicit method/dispatch and touch path, not Swift compilation, sound
playback, layout, animation or native behaviour.
"""
import argparse,json,re
from pathlib import Path
G=Path('PoopMachine/Wonderverse/Games')
ROUTES={
 'numberIsland':('LearnGames.swift','NumberIslandScene','flag.position','!sailing','Phonics.shared.say'),
 'colourLab':('LearnGames.swift','ColourLabScene','bowl.contains(p)','t - lastReplayAt','Phonics.shared.say(mixInstruction)'),
 'phonicsExpress':('LearnGames.swift','PhonicsExpressScene','picture.contains(lp)','canReplayPrompt','Phonics.shared.say(currentWord)'),
 'shapeFactory':('LearnGames.swift','ShapeFactoryScene','blueprint.calculateAccumulatedFrame().contains(p)','canReplayPrompt','Phonics.shared.say(buildPrompt)'),
 'writingGarden':('LearnGames.swift','WritingGardenScene','replayBadge.contains(p)','traceTouch == nil','Phonics.shared.letterWord'),
 'littleSupermarket':('LittleSupermarketScene.swift','LittleSupermarketScene','L.strip.contains(p)','t - lastLine','game.stillNeeded.joined'),
 'patternRailway':('PatternRailwayScene.swift','PatternRailwayScene','slotRing.contains(p)','!moving, !game.solved','say(patternLine)'),
}
def section(text,cls):
 m=re.search(r'(?m)^final class '+re.escape(cls)+r'\b',text)
 if not m:return ''
 n=re.search(r'(?m)^final class \w+',text[m.end():])
 return text[m.start():m.end()+n.start()] if n else text[m.start():]
def method(s,name):
 m=re.search(r'(?m)^    (?:private |override )?func '+re.escape(name)+r'\b',s)
 if not m:return ''
 # Method closes at 4-space indent. Works for the multiline explicit methods in this source.
 n=re.search(r'(?m)^    }\s*$',s[m.end():])
 return s[m.start():m.end()+n.end()] if n else ''
def check_scene(s,hit,guard,voice):
 errors=[];f=method(s,'replayPrompt')
 if not f:errors.append('explicit replayPrompt missing')
 else:
  if 'guard ' not in f or guard not in f:errors.append('replay guard missing')
  if voice not in f:errors.append('current teaching voice missing')
  if 'LearningNarration.enabled' not in f or 'LearningNarrator.shared.' not in f:errors.append('developer gated teacher replay missing')
  if '>= 0.8' not in f:errors.append('0.8-second replay guard missing')
  if re.search(r'\b(?:game\.(?:startAgain|advance|choose|drop|finish)|showLetter\(|newGoal\(|newBuild\(|nextWord\(|empty\(|pour\(|sail\(|choose\()',f):errors.append('replay mutates gameplay')
 if hit not in s or not re.search(re.escape(hit)+r'[^\n]*\{?[^\n]*replayPrompt\(\)',s):
  # Number Island and Shape Factory use multiline hit guards, then replay.
  if not (hit in ('flag.position','blueprint.calculateAccumulatedFrame().contains(p)') and hit in method(s,'handleTap') and 'replayPrompt(); return true' in method(s,'handleTap')):errors.append('touch replay connection missing')
 a=method(s,'performAccessibilityAction')
 if 'replayPrompt()' not in a or not any(x in a for x in ['"Hear it again"','"Hear the pattern"']):errors.append('VoiceOver replay dispatch missing')
 return errors
def check(root):
 root=Path(root);results={}
 for route,(file,cls,hit,guard,voice) in ROUTES.items():
  source=(root/G/file).read_text()
  results[route]=check_scene(section(source,cls),hit,guard,voice)
 return {'scope':'Source wiring only, not native Swift compile or test','routes':len(results),'passed':sum(not x for x in results.values()),'failures':{k:v for k,v in results.items() if v}}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('root');p.add_argument('--report');a=p.parse_args();r=check(a.root);out=json.dumps(r,indent=2);print(out)
 if a.report:Path(a.report).write_text(out+'\n')
 return int(bool(r['failures']))
if __name__=='__main__':raise SystemExit(main())
