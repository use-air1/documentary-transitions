"""Portable endpoint and audio cue invariant tests. python test_engine.py"""
import numpy as np
from render import CAT, demo, transition, sound, SR
def main():
    a=demo(320,180,0,0);b=demo(320,180,0,1)
    for slug,m in CAT.items():
        assert np.array_equal(np.asarray(transition(a,b,0,slug)),np.asarray(a)),slug
        assert np.array_equal(np.asarray(transition(a,b,1,slug)),np.asarray(b)),slug
        for p in (.2,.4,.5,.65,.8):
            im=transition(a,b,p,slug)
            assert im.size==a.size and im.mode=='RGB', slug
        s=sound(m['sfx'],m['duration'],1,2);assert len(s)==SR*2
        assert .02<max(abs(s))<=.08
        idx=np.flatnonzero(abs(s)>max(abs(s))*.05)
        assert np.all((idx/SR>=.65)&(idx/SR<=1.35))
        muted=sound(m['sfx'],m['duration'],1,2,mute=True);assert not muted.any()
        off=sound(m['sfx'],m['duration'],1,2,offset=.1)
        assert np.argmax(abs(off))-np.argmax(abs(s))==4800
    print(f'{len(CAT)} endpoint, midpoint, sound peak, timing, offset and mute invariants passed')
if __name__=='__main__':main()
