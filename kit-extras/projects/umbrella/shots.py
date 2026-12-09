"""The Umbrella: in this town, your umbrella only opens if someone at home is waiting for you.
Voice: Voice Studio "in this town" (vo.wav + words.json made by build_audio.py). Writes timed.json."""
import json, os

CAST = {
    'Me': dict(skin=[0.86, 0.66, 0.5], shirt=[0.16, 0.55, 0.62], pants=[0.2, 0.22, 0.3], shoes=[0.92, 0.92, 0.9],
               hair='short', hair_color=[0.08, 0.06, 0.05], height=0.86),
    'Thapa': dict(skin=[0.78, 0.58, 0.42], shirt=[0.92, 0.5, 0.16], pants=[0.25, 0.2, 0.16], shoes=[0.2, 0.15, 0.1],
                  hair='bald', hair_color=[0.1, 0.08, 0.06], extras=['glasses'], height=1.05),
    'Wife': dict(skin=[0.82, 0.62, 0.46], shirt=[0.82, 0.2, 0.36], pants=[0.3, 0.12, 0.2], shoes=[0.3, 0.1, 0.12],
                 hair='bun', hair_color=[0.06, 0.05, 0.05], height=0.97),
    'KidA': dict(skin=[0.8, 0.6, 0.44], shirt=[0.98, 0.82, 0.2], pants=[0.2, 0.3, 0.6], shoes=[0.9, 0.3, 0.3],
                 hair='spiky', hair_color=[0.08, 0.06, 0.05], height=0.72),
    'KidB': dict(skin=[0.8, 0.6, 0.44], shirt=[0.3, 0.7, 0.36], pants=[0.2, 0.2, 0.24], shoes=[0.9, 0.9, 0.9],
                 hair='pigtails', hair_color=[0.08, 0.06, 0.05], height=0.68),
    'KidC': dict(skin=[0.8, 0.6, 0.44], shirt=[0.5, 0.36, 0.86], pants=[0.2, 0.2, 0.24], shoes=[0.3, 0.3, 0.9],
                 hair='curly', hair_color=[0.08, 0.06, 0.05], height=0.64),
    'TwinA': dict(skin=[0.9, 0.72, 0.56], shirt=[0.95, 0.4, 0.55], pants=[0.25, 0.25, 0.45], shoes=[0.95, 0.95, 0.95],
                  hair='cap', cap_color=[0.95, 0.4, 0.55], hair_color=[0.3, 0.18, 0.08], height=0.8),
    'TwinB': dict(skin=[0.9, 0.72, 0.56], shirt=[0.95, 0.4, 0.55], pants=[0.25, 0.25, 0.45], shoes=[0.95, 0.95, 0.95],
                  hair='cap', cap_color=[0.95, 0.4, 0.55], hair_color=[0.3, 0.18, 0.08], height=0.8),
    'Postman': dict(skin=[0.7, 0.52, 0.38], shirt=[0.16, 0.3, 0.7], pants=[0.12, 0.16, 0.36], shoes=[0.1, 0.1, 0.1],
                    hair='cap', cap_color=[0.1, 0.2, 0.55], hair_color=[0.1, 0.08, 0.06], extras=['tie', 'pocket'],
                    tie_color=[0.85, 0.15, 0.15], height=1.0),
}

# ---- things the story needs (front faces -y, z = up, floor z 0)
def umbrella(col, canopy_z=6.3, r=2.3, closed=False):
    if closed:
        return [['cone', col, 0.3, 2.2, [0, 0, 1.35], {'flip': True, 'main': True}], ['tube', '#3a3a44', 0.07, 0.9, [0, 0, 2.9]],
                ['tube', '#2a2a30', 0.09, 0.45, [0.18, 0, 3.35], {'tilt': [0, 90, 0]}]]
    return [['cone', col, r, 1.1, [0, 0, canopy_z], {'main': True}],
            ['tube', '#3a3a44', 0.08, canopy_z - 2.7, [0, 0, (canopy_z + 2.7) / 2]],
            ['ball', '#3a3a44', 0.14, [0, 0, canopy_z + 0.6]],
            ['tube', '#2a2a30', 0.1, 0.5, [0.2, 0, 2.7], {'tilt': [0, 90, 0]}]]

THINGS = {
    'umb_red': umbrella('#d23b3b'),
    'umb_blue': umbrella('#2f6fd0'),
    'umb_green': umbrella('#3fae5a'),
    'umb_kid': umbrella('#f2c230', canopy_z=5.4, r=2.0),
    'umb_closed': umbrella('#f2c230', closed=True),
    'umb_double': umbrella('#f07ab0', canopy_z=5.6, r=2.2) + [['cone', '#8f5ce0', 2.2, 1.1, [0, 0, 6.9]],
                                                               ['tube', '#3a3a44', 0.08, 1.3, [0, 0, 6.3]]],
    'umb_up': [['tube', '#3a3a44', 0.08, 1.6, [0, 0, 5.4]], ['cone', '#f2c230', 0.32, 2.4, [0, 0, 7.4], {'main': True}]],
    'umb_tiny': [['cone', '#f2c230', 1.0, 0.6, [0, 0, 3.6], {'main': True}], ['tube', '#3a3a44', 0.05, 1.6, [0, 0, 2.8]]],
    'dog': [['block', '#8a6a4a', [0.75, 2.2, 0.85], [0, 0, 1.45], {'main': True}],
            ['block', '#8a6a4a', [0.8, 0.85, 0.8], [0, -1.35, 2.25], {'main': True}],
            ['block', '#6e5238', [0.45, 0.5, 0.35], [0, -1.9, 2.05]],
            ['ball', '#151515', 0.1, [0, -2.17, 2.12]],
            ['ball', '#151515', 0.08, [0.2, -1.78, 2.45]], ['ball', '#151515', 0.08, [-0.2, -1.78, 2.45]],
            ['block', '#5a4230', [0.18, 0.25, 0.45], [0.33, -1.25, 2.75], {'tilt': [0, -20, 0]}],
            ['block', '#5a4230', [0.18, 0.25, 0.45], [-0.33, -1.25, 2.75], {'tilt': [0, 20, 0]}],
            ['tube', '#8a6a4a', 0.12, 0.9, [0, 1.25, 2.15], {'tilt': [-35, 0, 0]}],
            ['tube', '#7a5c40', 0.14, 1.05, [0.25, -0.8, 0.52]], ['tube', '#7a5c40', 0.14, 1.05, [-0.25, -0.8, 0.52]],
            ['tube', '#7a5c40', 0.14, 1.05, [0.25, 0.8, 0.52]], ['tube', '#7a5c40', 0.14, 1.05, [-0.25, 0.8, 0.52]]],
    'cat': [['block', '#e08a3a', [0.45, 0.9, 0.45], [0, 0, 0.5], {'main': True}],
            ['block', '#e08a3a', [0.45, 0.4, 0.4], [0, -0.55, 0.85], {'main': True}],
            ['cone', '#e08a3a', 0.1, 0.22, [0.14, -0.55, 1.13], {'main': True}], ['cone', '#e08a3a', 0.1, 0.22, [-0.14, -0.55, 1.13], {'main': True}],
            ['tube', '#e08a3a', 0.06, 0.6, [0, 0.5, 0.75], {'tilt': [-30, 0, 0], 'main': True}]],
    'parrot': [['block', '#2fb84a', [0.35, 0.4, 0.6], [0, 0, 0.3]], ['block', '#e03a2a', [0.32, 0.35, 0.3], [0, -0.05, 0.75]],
               ['cone', '#f2c230', 0.08, 0.22, [0, -0.28, 0.72], {'tilt': [90, 0, 0]}],
               ['block', '#2a8f3a', [0.2, 0.15, 0.45], [0, 0.22, 0.05], {'tilt': [30, 0, 0]}]],
    'bridge': [['block', '#7a5a3a', [3.4, 14, 0.12], [0, 0, 0.06]],
               ['block', '#5a3f28', [0.2, 14, 0.2], [1.7, 0, 1.4]], ['block', '#5a3f28', [0.2, 14, 0.2], [-1.7, 0, 1.4]]]
              + [['block', '#5a3f28', [0.2, 0.2, 1.4], [sx, y, 0.7]] for sx in (1.7, -1.7) for y in (-6, -3, 0, 3, 6)],
    'puddle': [['ball', '#3a4f66', 1.6, [0, 0, 0.0], {'scale': [1.4, 1.0, 0.05], 'metal': True}]],
}

def U(name, x, y, opt=None):
    o = {'in_clear': True}
    o.update(opt or {})
    return [name, x, y, 0, o]

PLACES = {
    # the town in the rain: umbrellas over the people
    'RainTown': dict(base='Street', props=[U('umb_red', -3.45, 0.75), U('umb_blue', 4.05, 1.25), U('umb_double', 0.55, 2.25),
                                          U('puddle', -1.5, -2.5)]),
    'ThapaHome': dict(kind='outdoor', ground='pavers', backdrop='houses', props=[
        ['house', 0, 6.5, 0, {'color': '#e8c27a', 'roof': '#a04a3a', 'w': 16}],
        U('umb_red', -0.45, 0.25), U('parrot', 0.55, 0.45, {'s': 1.0}),
        ['plant', -9, 4, 0], ['plant', 9, 4, 0]]),
    'TwinsSpot': dict(kind='outdoor', ground='grass', backdrop='trees', props=[U('umb_double', 0.0, 0.6), ['bench', 6, 4, 0], ['tree', -10, 6, 0]]),
    'PostSpot': dict(base='Street', props=[U('umb_blue', 0.55, 0.25)] + [U('cat', x, y, {'color': c}) for x, y, c in [
        (-2.4, -1.2, '#e08a3a'), (-1.6, -2.4, '#f2f2f2'), (1.8, -2.2, '#303030'), (2.8, -0.6, '#c8a070'),
        (-3.2, 0.6, '#909090'), (3.4, 1.2, '#e08a3a'), (-0.6, -3.2, '#f2f2f2'), (1.0, -3.4, '#303030')]]),
    'RainWalk': dict(base='Street', props=[U('dog', 2.6, 1.6), U('umb_closed', -0.45, -0.35), U('puddle', 1.0, -2.0)]),
    'School': dict(kind='outdoor', ground='asphalt', backdrop='city', props=[
        ['house', 0, 7.0, 0, {'color': '#b8c4cc', 'roof': '#4a5a6a', 'w': 22}], ['fence', -10, 3, 0], ['fence', 10, 3, 0],
        U('puddle', 2.0, -1.5)]),
    'Lift': dict(kind='outdoor', ground='asphalt', backdrop='city', props=[
        ['house', 0, 7.0, 0, {'color': '#b8c4cc', 'roof': '#4a5a6a', 'w': 22}], U('umb_up', -0.4, 0.0)]),
    'Opened': dict(kind='outdoor', ground='asphalt', backdrop='city', props=[
        ['house', 0, 7.0, 0, {'color': '#b8c4cc', 'roof': '#4a5a6a', 'w': 22}], U('umb_kid', 0.45, -0.25)]),
    'Bridge': dict(kind='outdoor', ground='grass', backdrop='trees', props=[U('bridge', 0, 0, {'in_clear': True}), ['tree', -9, 5, 0],
                                                                         ['tree', 9, 6, 0], ['rock', -6, -3, 0]]),
    'HomeNight': dict(kind='outdoor', ground='pavers', backdrop='houses', props=[
        ['house', 0, 4.8, 0, {'color': '#8a7a6a', 'roof': '#3a2a2a', 'w': 16}], U('dog', 1.6, 2.0), U('umb_kid', -2.05, 0.25),
        ['lamp_post', -8, 2, 0]]),
    'Ending': dict(base='Street', props=[U('umb_kid', -1.55, 0.25), U('dog', 1.6, 0.6), U('umb_tiny', 1.6, 0.6)]),
}

ME_RAIN = [-1.3, -0.4]


def A(who, at, **kw): return dict(who=who, at=at, **kw)
def S(t0, t1, text, cam, subject, actors, place, mood='storm', **kw):
    return dict(t0=t0, t1=t1, text=text, set=place, cam=cam, subject=subject, mood=mood, actors=actors, **kw)


TOWN = [A('Thapa', [-4.0, 1.0], anim='idle', face='smile', yaw=10), A('Postman', [3.5, 1.5], anim='wave', face='smile', yaw=-10),
        A('TwinA', [-0.2, 2.5], anim='idle', face='grin', yaw=0), A('TwinB', [1.3, 2.5], anim='idle', face='grin', yaw=0)]
FAMILY = [A('Thapa', [-1.0, 0.5], anim='talk', face='smug', yaw=10), A('Wife', [2.6, 1.5], anim='wave', face='smile', yaw=-20),
          A('KidA', [-4.0, 1.2], anim='cheer', face='laugh', yaw=20), A('KidB', [5.2, 2.0], anim='wave', face='grin', yaw=-25),
          A('KidC', [-6.2, 2.4], anim='idle', face='smile', yaw=30)]
DOG_SHOTS = dict(talk=[0, 99])

shots = [
    S(0.00, 1.06, 'In this town,', 'ws', 'TwinA', TOWN, 'RainTown', move='push'),
    S(1.06, 2.36, 'your umbrella only opens', 'ms', 'Thapa', TOWN, 'RainTown', move='creep'),
    S(2.36, 4.21, 'if someone at home is waiting for you.', 'ws', 'Wife', FAMILY, 'ThapaHome', mood='sunny', move='creep'),
    S(4.21, 6.82, '(huss huss huss)', 'cu', 'Me', [A('Me', ME_RAIN, anim='shrug', face='sad', yaw=15, fx=['raincloud@-1'])],
      'RainWalk', aimUp=True, move='crash_in'),
    S(6.82, 8.78, "Mr. Thapa's opens before it even rains.", 'ms', 'Thapa',
      [A('Thapa', [-1.0, 0.5], anim='cross_arms', face='smug', yaw=15)], 'ThapaHome', mood='sunny', move='creep'),
    S(8.78, 11.02, 'Five kids, one wife, and a very loud parrot.', 'ws', 'Thapa', FAMILY, 'ThapaHome', mood='sunny', move='drift'),
    S(11.02, 12.40, 'The twins share one umbrella.', 'two', 'TwinA',
      [A('TwinA', [-0.8, 0.5], anim='idle', face='grin', yaw=15), A('TwinB', [0.8, 0.5], anim='idle', face='grin', yaw=-15)],
      'TwinsSpot', move='creep'),
    S(12.40, 13.36, 'It opens twice.', 'low', 'TwinA',
      [A('TwinA', [-0.8, 0.5], anim='cheer', face='laugh', yaw=15), A('TwinB', [0.8, 0.5], anim='cheer', face='laugh', yaw=-15)],
      'TwinsSpot', aimUp=True, move='push'),
    S(13.36, 14.52, "Even the postman's opens.", 'ms', 'Postman', [A('Postman', [0, 0], anim='wave', face='smile', yaw=0)],
      'PostSpot', move='creep'),
    S(14.52, 15.98, 'He has eleven cats.', 'ws', 'Postman', [A('Postman', [0, 0], anim='shrug', face='grin', yaw=0)],
      'PostSpot', move='reveal_push'),
    S(15.98, 16.78, 'Mine?', 'cu', 'Me', [A('Me', ME_RAIN, anim='idle', face='worried', yaw=10, look=[0, 0.8], fx=['raincloud@-1'])],
      'RainWalk', aimUp=True, move='lock'),
    S(16.78, 17.84, 'Never. Not once.', 'ins', 'Me', [A('Me', ME_RAIN, anim='sad', face='sad', yaw=10)], 'RainWalk',
      focus='umb_closed', move='creep'),
    S(17.84, 19.40, 'So every day, I walk home in the rain,', 'ws', 'Me',
      [A('Me', [-5.0, -0.6], walkTo=[-1.3, -0.4], anim='walk', face='sad', yaw=90, fx=['raincloud@-1'])], 'RainWalk', move='drift'),
    S(19.40, 21.76, 'and every day, the same skinny stray dog walks behind me.', 'two', 'Me',
      [A('Me', ME_RAIN, anim='idle', face='neutral', yaw=20, look=[0.8, 0])], 'RainWalk', move='creep'),
    S(21.76, 23.20, 'Soaked, just like me.', 'ins', 'Me', [A('Me', ME_RAIN, anim='idle', face='neutral', yaw=20)], 'RainWalk',
      focus='dog', move='creep'),
    S(23.20, 24.74, 'I tell him to go away. He never does.', 'ms', 'Me',
      [A('Me', ME_RAIN, anim='point', face='angry', yaw=45, talk=[0, 99], fx=['raincloud@-1'])], 'RainWalk', move='creep'),
    S(24.74, 26.14, "I tell him nobody's waiting for us.", 'cu', 'Me',
      [A('Me', ME_RAIN, anim='sad', face='sad', yaw=30, fx=['raincloud@-1'])], 'RainWalk', aimUp=True, move='creep'),
    S(26.14, 27.14, 'He just wags.', 'ins', 'Me', [A('Me', ME_RAIN, anim='idle', face='smile', yaw=30)], 'RainWalk',
      focus='dog', move='push'),
    S(27.14, 29.48, '(huss huss huss)', 'two', 'Me',
      [A('Me', ME_RAIN, anim='idle', face='smile', yaw=40, faceAt=[[1.0, 'grin']])], 'RainWalk', move='drift'),
    S(29.48, 31.82, 'Then one evening, the biggest storm of the year,', 'ews', 'Me',
      [A('Me', [0, 1.0], anim='scared', face='scared', yaw=0, fx=['bigstorm@-1', 'bolt@0.9'])], 'School', flash=True, impact=0.9,
      aimUp=True),
    S(31.82, 33.06, 'I step outside school,', 'ws', 'Me',
      [A('Me', [0, 2.6], walkTo=[0, 0.2], anim='walk', face='neutral', yaw=0, fx=['storm@-1'])], 'School', move='creep'),
    S(33.06, 35.88, "and for the first time in nine years, the dog isn't behind me.", 'ms', 'Me',
      [A('Me', [0, 0.2], anim='idle', face='worried', yaw=60, look=[0.9, 0], faceAt=[[1.6, 'shock']], fx=['storm@-1'])],
      'School', move='creep'),
    S(35.88, 37.64, "I look everywhere. He's gone.", 'ws', 'Me',
      [A('Me', [0, 0.2], anim='think', face='worried', yaw=-50, animAt=[[0.9, 'sad']], faceAt=[[0.9, 'sad']], fx=['storm@-1'])],
      'School', move='drift'),
    S(37.64, 40.54, 'I lift my umbrella to the sky, like always.', 'low', 'Me',
      [A('Me', [-0.4, 0.0], anim='cheer', face='sad', yaw=0)], 'Lift', aimUp=True, move='creep'),
    S(40.54, 42.06, 'Click. It opens.', 'low', 'Me',
      [A('Me', [-0.1, 0.0], anim='idle', face='shock', yaw=0, faceAt=[[0.45, 'grin']])], 'Opened', aimUp=True, flash=True,
      impact=0.05, move='crash_in'),
    S(42.06, 44.58, 'I run, all the way home, across the bridge, through the mud.', 'ws', 'Me',
      [A('Me', [0, -5.5], walkTo=[0, 5.5], anim='run', face='worried', yaw=180)], 'Bridge', move='drift'),
    S(44.58, 45.88, 'My heart is going crazy.', 'cu', 'Me',
      [A('Me', [-2.5, 0.0], anim='scared', face='scared', yaw=10)], 'HomeNight', mood='storm', move='crash_in'),
    S(45.88, 47.02, 'Mum? Dad? Anybody?', 'ms', 'Me',
      [A('Me', [-2.5, 0.0], anim='talk', face='worried', yaw=-30, talk=[0, 99])], 'HomeNight', mood='storm', move='creep'),
    S(47.02, 49.04, "The house is dark. Nobody's there.", 'high', 'Me',
      [A('Me', [-2.5, 0.0], anim='sad', face='sad', yaw=0)], 'HomeNight', mood='storm', move='drift'),
    S(49.04, 50.32, 'Except on the doorstep.', 'ins', 'Me', [A('Me', [-2.5, 0.0], anim='shock', face='shock', yaw=40)],
      'HomeNight', mood='storm', focus='dog', move='reveal_push'),
    S(50.32, 51.40, 'Skinny. Soaked.', 'ins', 'Me', [A('Me', [-2.5, 0.0], anim='idle', face='shock', yaw=40)], 'HomeNight',
      mood='storm', focus='dog', move='push'),
    S(51.40, 52.32, 'Tail going like crazy.', 'ins', 'Me', [A('Me', [-2.5, 0.0], anim='idle', face='smile', yaw=40)], 'HomeNight',
      mood='storm', focus='dog', move='creep'),
    S(52.32, 53.44, 'He ran home ahead of me.', 'two', 'Me',
      [A('Me', [-2.5, 0.0], anim='idle', face='shock', yaw=40, faceAt=[[0.5, 'smile']])], 'HomeNight', mood='storm', move='creep'),
    S(53.44, 54.56, 'He was never following me.', 'cu', 'Me', [A('Me', [-2.5, 0.0], anim='idle', face='sad', yaw=35)], 'HomeNight',
      mood='storm', move='creep'),
    S(54.56, 55.94, 'He was walking me home.', 'two', 'Me',
      [A('Me', [-2.5, 0.0], anim='idle', face='smile', yaw=45, faceAt=[[0.6, 'grin']])], 'HomeNight', mood='storm', move='drift'),
    S(55.94, 57.58, 'Now I carry two umbrellas.', 'ws', 'Me', [A('Me', [-2.0, 0.0], anim='idle', face='smile', yaw=20)],
      'Ending', mood='sunny', move='creep'),
    S(57.58, 58.18, 'One is mine.', 'ms', 'Me', [A('Me', [-2.0, 0.0], anim='wave', face='grin', yaw=10)], 'Ending', mood='sunny',
      move='push'),
    S(58.18, 61.08, "The other one is tiny, and it opens every time I'm on my way.", 'ins', 'Me',
      [A('Me', [-2.0, 0.0], anim='idle', face='smile', yaw=30)], 'Ending', mood='sunny', focus='umb_tiny', move='creep'),
    S(61.08, 64.23, '(huss huss huss)', 'ws', 'Me',
      [A('Me', [-2.0, 0.0], anim='cheer', face='laugh', yaw=15)], 'Ending', mood='sunny', move='drift'),
]

json.dump(dict(dur=64.23, keys=['umbrella', 'opens', 'never', 'dog', 'storm', 'click', 'home', 'huss', 'tiny'],
               music=[[0, 'playful'], [0.46, 'suspense'], [0.86, 'playful']],
               cast=CAST, things=THINGS, places=PLACES, shots=shots),
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'timed.json'), 'w', encoding='utf8'), indent=1)
print('timed.json:', len(shots), 'shots, 64.23 s')
