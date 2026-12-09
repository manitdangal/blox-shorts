"""Cast showcase: the fixed In-this-town cast. Writes timed.json (no voice)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'cast'))
from in_this_town import cast
NAMES = [('Me', 'smile', 'wave'), ('Friend', 'grin', 'cheer'), ('Maya', 'smile', 'idle'), ('TwinA', 'laugh', 'cheer'),
         ('Grandpa', 'smile', 'wave'), ('Girl1', 'smile', 'idle'), ('Girl2', 'grin', 'wave'), ('Boy1', 'grin', 'point'), ('Boy2', 'smile', 'idle')]
C = cast(*[n for n, _, _ in NAMES], 'TwinB')
def A(who, at, **kw): return dict(who=who, at=at, **kw)
P = {'Lineup': dict(kind='outdoor', ground='grass', backdrop='trees', props=[])}
def S(t0, t1, cam, subj, actors, **kw): return dict(t0=t0, t1=t1, text='', set='Lineup', cam=cam, subject=subj, mood='sunny', actors=actors, move='lock', **kw)
LINE = [A('Me', [-5.0, 0], anim='wave', face='smile', yaw=10), A('Friend', [-2.5, 0.4], anim='cheer', face='grin', yaw=5),
        A('Maya', [0, 0], anim='idle', face='smile', yaw=0), A('TwinA', [2.5, 0.4], anim='cheer', face='laugh', yaw=-5),
        A('Grandpa', [5.0, 0], anim='wave', face='smile', yaw=-10)]
shots = [S(0, 1, 'ews', 'Maya', LINE)]
shots += [S(1 + i, 2 + i, 'mls', n, [A(n, [0, 0], anim=a, face=f, yaw=-15)]) for i, (n, f, a) in enumerate(NAMES)]
shots += [S(10, 11, 'two', 'TwinA', [A('TwinA', [-1.4, 0], anim='disco', face='laugh', yaw=20), A('TwinB', [1.4, 0], anim='disco', face='laugh', yaw=-20)])]
json.dump(dict(dur=11.0, keys=[], music=[[0, 'playful']], cast=C, things={}, places=P, shots=shots), open(os.path.join(HERE, 'timed.json'), 'w'), indent=1)
print('ok')
