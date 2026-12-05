"""The optional classic instruction-replay preview (Codex patch, 5 Dec 2026) for the five original learning games
(Letter Tracing, Counting, Colours & Shapes, Body Parts, Feelings) is DEBUG-only and needs the launch flag
-previewClassicInstructionReplay. Production builds must behave exactly as before: with every #if DEBUG block removed,
nothing of the preview may remain. Exports FAILS for scripts/check_logic.py."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FAILS = []
FILES = ['PoopMachine/Engine/MiniGame.swift', 'PoopMachine/Games/AdvancedLearningGames.swift', 'PoopMachine/Games/LearningGames.swift', 'PoopMachine/Wonderverse/Library/GamePlayerView.swift']
TOKENS = ('supportsInstructionReplay', 'currentReplayInstruction', 'replayCurrentInstruction', 'previewClassicInstructionReplay', 'classicInstructionReplay')
blocks = 0
for f in FILES:
    s = open(os.path.join(ROOT, f), encoding='utf-8').read(); blocks += s.count('#if DEBUG')
    prod = re.sub(r'[ \t]*#if DEBUG\b.*?#endif[^\n]*\n', '', s, flags=re.S)
    for t in TOKENS:
        if t in prod: FAILS.append(f'classic replay preview: {t} appears outside #if DEBUG in {f}')
gp = open(os.path.join(ROOT, FILES[3]), encoding='utf-8').read()
if 'ProcessInfo.processInfo.arguments.contains("-previewClassicInstructionReplay")' not in gp: FAILS.append('classic replay preview: the button is not behind its launch flag')
games = sum(open(os.path.join(ROOT, f), encoding='utf-8').read().count('override var supportsInstructionReplay: Bool { true }') for f in FILES[1:3])
if games != 5: FAILS.append(f'classic replay preview: expected exactly 5 games, found {games}')
mg = open(os.path.join(ROOT, FILES[0]), encoding='utf-8').read()
if not all(k in mg for k in ('time - lastInstructionReplay >= 0.8', 'AppSettings.voiceEnabled', '!FunnyVoice.suppressed')): FAILS.append('classic replay preview: lost its 0.8 s, voice-switch or snapshot guards')
print(f'Classic replay preview: {games} original learning games, {blocks} DEBUG blocks, launch flag required, production code unchanged: ' + ('OK' if not FAILS else f'{len(FAILS)} problems'))
