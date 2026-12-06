"""Original synthesized toddler-friendly feedback cues; standard library only."""
import math, wave, struct, pathlib
RATE=24000
OUT=pathlib.Path(__file__).parent/'cues'
OUT.mkdir(exist_ok=True)
def tone(f,t,d):
    a=min(t/.018,1,max(0,(d-t)/.09))
    return a*(math.sin(2*math.pi*f*t)*.74 + math.sin(2*math.pi*f*2*t)*.16 + math.sin(2*math.pi*f*3*t)*.05)
def cue(name, notes, length):
    buf=[0.0]*int(RATE*length)
    for start,midi,duration,gain in notes:
        f=440*2**((midi-69)/12)
        for i in range(int(duration*RATE)):
            j=int(start*RATE)+i
            if j<len(buf): buf[j]+=gain*tone(f,i/RATE,duration)
    peak=max(map(abs,buf),default=1)
    gain=min(1,.32/max(peak,1e-9))
    p=OUT/(name+'.wav')
    with wave.open(str(p),'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','not compressed'))
        w.writeframes(b''.join(struct.pack('<h',round(x*gain*32767)) for x in buf))
    print(p, len(buf)/RATE, 'seconds')
cue('oopsy_tactile_tap',[(0,79,.15,.22)],.22)
cue('oopsy_gentle_retry',[(0,67,.22,.15),(.19,69,.27,.16)],.56)
cue('oopsy_success',[(0,72,.26,.2),(.13,76,.27,.2),(.26,79,.32,.22),(.46,84,.36,.16)],.9)
cue('oopsy_portal',[(i*.12,m,.36,.12) for i,m in enumerate([60,64,67,72,76,79,84])],1.25)
cue('oopsy_wiggle',[(i*.20,m,.28,.17) for i,m in enumerate([72,76,79,76,74,77,81,84])],1.85)
# These are one-shot cues, not background loops. Keep them quiet under teaching.
