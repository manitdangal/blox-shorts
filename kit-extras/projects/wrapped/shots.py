"""Wrapped: in this town everybody posts their music Wrapped; I only have Grandpa's vinyl, three words long.
Voice: the user's 4 recordings joined by build_audio.py (vo.wav + words.json, 82.65 s). No music (user adds it).
Opens with a top view of the town that glides down onto the street. Writes timed.json."""
import json, os

def rgb(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]

CAST = {
    'Me': dict(skin=rgb('#e2b48c'), shirt=rgb('#e8a33a'), pants=rgb('#2c3440'), shoes=rgb('#e8e8e8'),
               hair='cap', cap_color=rgb('#2f4a7a'), hair_color=rgb('#2a1a10'), height=0.86, sleeves='long'),
    'Friend': dict(skin=rgb('#c98e66'), shirt=rgb('#2fa86a'), pants=rgb('#22314a'), shoes=rgb('#f0f0f0'),
                   hair='spiky', hair_color=rgb('#1a120c'), height=0.92),
    'TwinA': dict(skin=rgb('#f3c9a8'), shirt=rgb('#ffd54a'), pants=rgb('#3a4a6a'), shoes=rgb('#ff6f61'),
                  hair='pigtails', hair_color=rgb('#7a3a1a'), height=0.86, sleeves='long'),
    'TwinB': dict(skin=rgb('#f3c9a8'), shirt=rgb('#ffd54a'), pants=rgb('#3a4a6a'), shoes=rgb('#ff6f61'),
                  hair='pigtails', hair_color=rgb('#7a3a1a'), height=0.86, sleeves='long'),
    'Maya': dict(skin=rgb('#f6d3bd'), shirt=rgb('#c8a8ff'), pants=rgb('#f4f0ff'), shoes=rgb('#ff5f8f'),
                 hair='long', hair_color=rgb('#1e1210'), height=0.9, sleeves='long', extras=['collar']),
    'Grandpa': dict(skin=rgb('#d8a880'), shirt=rgb('#a0603a'), pants=rgb('#4a4038'), shoes=rgb('#2a2420'),
                    hair='grey_old', hair_color=rgb('#dcdcdc'), height=0.96, extras=['glasses', 'cardigan'], sleeves='long'),
    'Boy1': dict(skin=rgb('#8a5a3c'), shirt=rgb('#2e7dd1'), pants=rgb('#2a2a2a'), shoes=rgb('#ffcc33'),
                 hair='curly', hair_color=rgb('#120c08'), height=0.94),
    'Girl1': dict(skin=rgb('#e6b08c'), shirt=rgb('#ff6f61'), pants=rgb('#fff4e8'), shoes=rgb('#ffffff'),
                  hair='bun', hair_color=rgb('#1a1010'), height=0.88, sleeves='long', extras=['collar']),
    'Girl2': dict(skin=rgb('#ad7652'), shirt=rgb('#7fd6c2'), pants=rgb('#f6f6f6'), shoes=rgb('#ff8fb8'),
                  hair='long', hair_color=rgb('#2a1a10'), height=0.89, sleeves='long'),
}

# ---------------------------------------------------------------- things (front faces -y, z up, floor 0)
def phone(screen, extra, glow=2.5):
    """a big phone on a little stand; extras are drawn on the screen (y about -0.2)"""
    return ([['block', '#16161c', [2.0, 0.25, 3.8], [0, 0, 2.4]], ['block', '#2a2a32', [0.9, 0.7, 0.5], [0, 0.35, 0.25]],
             ['block', screen, [1.8, 0.05, 3.5], [0, -0.14, 2.4]] + ([{'glow': glow}] if glow else [])] + extra)
def bar(c, w, z, x=0.0): return ['block', c, [w, 0.04, 0.16], [x, -0.2, z], {'glow': 2}]
THINGS = {
    'phone_wrapped': phone('#7b3fe4', [['block', '#ff5fa8', [1.1, 0.04, 1.1], [0, -0.19, 3.3], {'glow': 2}],
                                       bar('#ffd54a', 1.3, 2.4), bar('#ffffff', 1.0, 2.05), bar('#ffffff', 1.2, 1.75), bar('#1fd176', 0.8, 1.45)]),
    'phone_friend': phone('#1fd176', [['ball', '#16161c', 0.5, [0, -0.2, 3.3], {'scale': [1, 0.1, 1]}],
                                      ['block', '#ffffff', [1.4, 0.04, 0.55], [0, -0.2, 2.2], {'glow': 3}], bar('#16161c', 1.0, 1.6)]),
    'phone_maya': phone('#ff5fa8', [['cone', '#ffcc33', 0.5, 0.7, [0, -0.25, 3.1], {'flip': True, 'glow': 1}],
                                    ['tube', '#ffcc33', 0.12, 0.4, [0, -0.25, 2.6]], ['block', '#ffcc33', [0.6, 0.1, 0.15], [0, -0.25, 2.38]],
                                    ['block', '#ffffff', [1.4, 0.04, 0.5], [0, -0.2, 1.7], {'glow': 3}]]),
    'phone_sticker': phone('#3a7bff', [['ball', '#ffd400', 0.85, [0, -0.3, 3.1], {'scale': [1, 0.12, 1]}],
                                       ['cone', '#ffd400', 0.35, 0.5, [0, -0.3, 4.0]], ['cone', '#ffd400', 0.35, 0.5, [0.85, -0.3, 3.3], {'tilt': [0, 72, 0]}],
                                       ['cone', '#ffd400', 0.35, 0.5, [-0.85, -0.3, 3.3], {'tilt': [0, -72, 0]}],
                                       ['ball', '#151515', 0.08, [-0.25, -0.42, 3.2]], ['ball', '#151515', 0.08, [0.25, -0.42, 3.2]],
                                       bar('#ffffff', 1.3, 1.9), bar('#ffffff', 1.0, 1.55)]),
    'phone_dead': phone('#050506', [['block', '#d0392b', [0.5, 0.04, 0.22], [0, -0.2, 2.4]]], glow=0),
    'phone_reveal': phone('#ff5fa8', [['tube', '#111111', 0.75, 0.06, [0, -0.2, 3.1], {'axis': 'Y'}],
                                      ['tube', '#d0392b', 0.25, 0.08, [0, -0.22, 3.1], {'axis': 'Y'}],
                                      ['block', '#ffffff', [1.4, 0.04, 0.5], [0, -0.2, 2.0], {'glow': 3}], bar('#ffd54a', 1.0, 1.5)]),
    'phone_one': phone('#14141c', [['ball', '#ffd54a', 0.38, [0, -0.25, 3.0], {'glow': 2}],
                                   ['block', '#ffd54a', [0.9, 0.06, 0.6], [0, -0.22, 2.35], {'glow': 2}], bar('#ffffff', 0.5, 1.6)], glow=1),
    'record_player': [['block', '#8a5a32', [3.2, 2.4, 2.3], [0, 0, 1.15]], ['block', '#6a4022', [3.3, 2.5, 0.2], [0, 0, 2.35]],
                      ['tube', '#111111', 1.0, 0.1, [-0.3, 0, 2.5]], ['tube', '#d0392b', 0.32, 0.12, [-0.3, 0, 2.52]],
                      ['block', '#c8c8d0', [0.12, 1.3, 0.1], [0.75, 0.2, 2.65], {'tilt': [0, 0, 25], 'metal': True}],
                      ['tube', '#c8c8d0', 0.1, 0.8, [1.95, 0, 1.6], {'axis': 'X', 'metal': True}],
                      ['block', '#3a2a1a', [0.15, 0.6, 0.15], [2.35, 0, 1.35]],
                      ['tube', '#c8a040', 0.12, 1.6, [0.9, 0.7, 3.2], {'metal': True}],
                      ['cone', '#d4a84a', 1.3, 2.0, [0.9, 0.1, 4.6], {'tilt': [60, 0, 0], 'metal': True}]],
    'crate_records': [['block', '#a07040', [3.0, 1.6, 1.4], [0, 0, 0.7]]]
                     + [['block', c, [0.12, 1.4, 1.5], [-1.2 + i * 0.3, 0, 1.5]] for i, c in
                        enumerate(['#d0392b', '#2e7dd1', '#ffd54a', '#7fd6c2', '#ff8fb8', '#9b7bf2', '#111111', '#ff6f61', '#1fd176'])],
    'guitar': [['ball', '#c8783a', 0.75, [0, 0, 1.0], {'scale': [1, 0.35, 1.2]}], ['ball', '#c8783a', 0.55, [0, 0, 2.0], {'scale': [1, 0.35, 1.1]}],
               ['tube', '#1a1a1a', 0.22, 0.1, [0, -0.28, 1.5], {'axis': 'Y'}], ['block', '#5a3a1e', [0.22, 0.12, 2.0], [0, 0, 3.3]],
               ['block', '#3a2a1a', [0.35, 0.15, 0.5], [0, 0, 4.4]]],
}
def house(lit):
    return [['block', '#c9b8e8', [11, 1.2, 8.5], [0, 0, 4.25]], ['block', '#6a4a8a', [12, 3.0, 0.8], [0, 0.3, 8.8]],
            ['block', '#5a3a2a', [1.8, 0.2, 3.4], [-3.2, -0.65, 1.7]],
            ['block', '#ffffff', [2.4, 0.15, 2.2], [2.5, -0.62, 5.6]],
            ['block', '#ffd27a' if lit else '#1a2236', [2.1, 0.1, 1.9], [2.5, -0.7, 5.6]] + ([{'glow': 6}] if lit else []),
            ['block', '#ffffff', [2.4, 0.15, 2.2], [-2.5, -0.62, 5.6]], ['block', '#1a2236', [2.1, 0.1, 1.9], [-2.5, -0.7, 5.6]]]
THINGS['house_dark'] = house(False)
THINGS['house_lit'] = house(True)

def T(name, x, y, opt=None):
    o = {'in_clear': True}
    o.update(opt or {})
    return [name, x, y, 0, o]

PHONES_A = [T('phone_wrapped', -9, 1), T('phone_friend', -3, 1), T('phone_maya', 3, 1), T('phone_sticker', 9, 1)]
PHONES_B = [T('phone_dead', -7, 1), T('phone_reveal', 0, 1), T('phone_one', 7, 1)]
PLACES = {
    'Town': dict(base='Street', props=[]),
    'PhonesA': dict(wall='#ffe3ef', lower='#ff9ec0', floor='wood', light='warm', props=PHONES_A),
    'PhonesB': dict(wall='#dfe8ff', lower='#8aa0d8', floor='wood', light='warm', props=PHONES_B),
    'MyRoom': dict(wall='#cfe0ff', lower='#5a7ab0', floor='carpet', floor_color='#4a6a9a', light='warm', windows=[0, -7], props=[
        ['bed', -11, 4, 0, {'color': '#ff8f6a'}], ['poster', 7, 7.95, 0, {'color': '#ffd54a'}], T('record_player', 3.2, 1.2)]),
    'GrandpaRoom': dict(base='LivingRoom', props=[T('guitar', 3.6, 1.6), T('crate_records', -3.8, 1.4)]),
    'School': dict(base='Classroom', props=[]),
    'MayaDark': dict(kind='outdoor', ground='pavers', backdrop='houses', props=[T('house_dark', 0, 4.5), ['lamp_post', -7, 2.5, 0], ['tree', 9, 5, 0]]),
    'MayaLit': dict(kind='outdoor', ground='pavers', backdrop='houses', props=[T('house_lit', 0, 4.5), ['lamp_post', -7, 2.5, 0], ['tree', 9, 5, 0]]),
}

def A(who, at, **kw): return dict(who=who, at=at, **kw)
def S(t0, t1, text, cam, subject, actors, place, mood='sunny', **kw):
    return dict(t0=t0, t1=t1, text=text, set=place, cam=cam, subject=subject, mood=mood, actors=actors, **kw)

CROWD = [A('Friend', [-5.0, 0.8], anim='cheer', face='laugh', yaw=30), A('TwinA', [-2.2, 1.6], anim='wave', face='grin', yaw=10),
         A('TwinB', [0.4, 1.6], anim='wave', face='grin', yaw=-10), A('Maya', [3.0, 0.6], anim='idle', face='smug', yaw=-20),
         A('Girl1', [5.6, 1.4], anim='cheer', face='laugh', yaw=-40), A('Boy1', [-1.0, -1.6], anim='point', face='smile', yaw=20)]
BORED = [A('Friend', [-5.0, 0.8], anim='sit', face='sad', yaw=20), A('TwinA', [-2.2, 1.6], anim='cross_arms', face='sad', yaw=10),
         A('TwinB', [0.4, 1.6], anim='cross_arms', face='sad', yaw=-10), A('Girl1', [3.0, 0.8], anim='shrug', face='worried', yaw=-20),
         A('Boy1', [5.6, 1.2], anim='sad', face='sad', yaw=-40)]
DANCERS = [A('Friend', [-5.0, 0.8], anim='dance', face='laugh', yaw=25), A('TwinA', [-2.4, 1.4], anim='disco', face='laugh', yaw=10),
           A('TwinB', [0.0, 1.4], anim='disco', face='laugh', yaw=-10), A('Girl1', [2.6, 1.0], anim='dance', face='grin', yaw=-20),
           A('Boy1', [5.2, 1.2], anim='dance', face='laugh', yaw=-35)]

shots = [
    # ---- the town and its rule
    S(0.00, 2.72, 'In this town, everybody puts their Spotify Wrapped on their story.', 'ws', 'Maya', CROWD, 'Town',
      move='dive', dive_h=80, dive_t=2.4),
    S(2.72, 3.92, 'Top song.', 'ins', 'Friend', [A('Friend', [12.5, -3.5], anim='idle', face='smile', yaw=0)], 'PhonesA', focus='phone_wrapped', move='crash_in'),
    S(3.92, 4.56, 'Top artist.', 'ins', 'Friend', [A('Friend', [12.5, -3.5], anim='idle', face='smile', yaw=0)], 'PhonesA', focus='phone_friend', move='push'),
    S(4.56, 5.72, 'How many minutes they listened.', 'ms', 'Girl1', [A('Girl1', [0, 0.5], anim='cheer', face='laugh', yaw=-10)], 'Town', move='push'),
    S(5.72, 7.82, 'Here, your Wrapped tells everyone who you are.', 'two', 'Girl2',
      [A('Girl1', [-1.4, 0.5], anim='point', face='laugh', yaw=40), A('Girl2', [1.3, 0.5], anim='cheer', face='laugh', yaw=-40)], 'Town', move='creep'),
    S(7.82, 9.24, 'My best friend posts his:', 'ms', 'Friend', [A('Friend', [0, 0.4], anim='point', face='grin', yaw=-15)], 'Town', move='push'),
    S(9.24, 10.34, 'forty thousand minutes.', 'cu', 'Friend', [A('Friend', [0, 0.4], anim='idle', face='smug', yaw=0)], 'Town', move='crash_in'),
    S(10.34, 11.72, 'The twins post theirs together.', 'two', 'TwinA',
      [A('TwinA', [-1.3, 0.4], anim='cheer', face='laugh', yaw=25), A('TwinB', [1.3, 0.4], anim='cheer', face='laugh', yaw=-25)], 'Town', move='push'),
    S(11.72, 13.34, 'Same song, same day.', 'low', 'TwinB',
      [A('TwinA', [-1.3, 0.4], anim='disco', face='grin', yaw=20), A('TwinB', [1.3, 0.4], anim='disco', face='grin', yaw=-20)], 'Town', move='creep'),
    S(13.34, 15.18, 'And Maya, the coolest girl in school,', 'ws', 'Maya',
      [A('Maya', [-4.5, -0.5], walkTo=[0, 0.4], anim='walk', face='smug', yaw=80), A('Boy1', [4.5, 1.6], anim='shock', face='shock', yaw=-40)],
      'Town', move='push'),
    S(15.18, 16.56, 'posts hers like a trophy.', 'mcu', 'Maya', [A('Maya', [0, 0.4], anim='cheer', face='grin', yaw=-10)], 'Town', move='push'),
    S(16.56, 17.84, 'Ninety thousand minutes.', 'ins', 'Maya', [A('Maya', [12.5, -3.5], anim='idle', face='smug', yaw=0)], 'PhonesA', focus='phone_maya', move='crash_in'),
    S(17.84, 19.18, 'Everybody claps.', 'ews', 'Maya', CROWD, 'Town', move='drift'),
    S(19.18, 22.40, 'But her number one song? She always covers it with a sticker.', 'ins', 'Maya',
      [A('Maya', [12.5, -3.5], anim='idle', face='smug', yaw=0)], 'PhonesA', focus='phone_sticker', move='reveal_push'),
    # ---- me and the record
    S(22.40, 23.24, "Me? I don't have Spotify.", 'cu', 'Me', [A('Me', [0, 0], anim='idle', face='worried', yaw=0)], 'Town', move='crash_in'),
    S(23.24, 24.04, "I don't have Spotify.", 'ms', 'Me', [A('Me', [0, 0], anim='shrug', face='smile', yaw=10)], 'Town', move='push'),
    S(24.04, 25.04, 'I listen to vinyl.', 'ins', 'Me', [A('Me', [-1.5, -0.6], anim='idle', face='smile', yaw=40)], 'MyRoom', focus='record_player',
      move='crash_in'),
    S(25.04, 26.10, 'One old record.', 'mcu', 'Me', [A('Me', [0.6, -0.6], anim='point', face='grin', yaw=60)], 'MyRoom', move='push'),
    S(26.10, 26.98, "My grandpa's.", 'ms', 'Grandpa', [A('Grandpa', [0, 0.2], anim='wave', face='smile', yaw=0)], 'GrandpaRoom', move='push'),
    S(26.98, 28.22, 'He made it when he was young.', 'ws', 'Grandpa', [A('Grandpa', [1.0, 0.0], anim='point', face='grin', yaw=40)], 'GrandpaRoom',
      move='creep'),
    S(28.22, 29.06, 'Nobody bought it.', 'ins', 'Grandpa', [A('Grandpa', [1.5, -0.5], anim='shrug', face='sad', yaw=-30)], 'GrandpaRoom',
      focus='crate_records', move='push'),
    S(29.06, 31.32, 'And the whole song is just three words.', 'mcu', 'Me', [A('Me', [0, 0], anim='talk', face='grin', yaw=-10, talk=[0, 99])],
      'MyRoom', move='creep'),
    # ---- hush 1
    S(31.32, 31.78, 'Hush,', 'ins', 'Me', [A('Me', [-1.5, -0.6], anim='dance', face='laugh', yaw=40)], 'MyRoom', focus='record_player', move='crash_in'),
    S(31.78, 32.28, 'hush,', 'mcu', 'Me', [A('Me', [0, 0], anim='disco', face='laugh', yaw=0)], 'MyRoom', move='crash_in'),
    S(32.28, 33.02, 'hush.', 'ms', 'Grandpa', [A('Grandpa', [0, 0.2], anim='dance', face='laugh', yaw=0)], 'GrandpaRoom', move='crash_in'),
    S(33.02, 35.70, 'Grandpa says a song only needs one listener.', 'two', 'Grandpa',
      [A('Grandpa', [-1.4, 0.4], anim='talk', face='smile', yaw=40, talk=[0, 99]), A('Me', [1.3, 0.2], anim='idle', face='smile', yaw=-40)],
      'GrandpaRoom', move='creep'),
    S(35.70, 38.03, 'Every night, I play it by my window.', 'ws', 'Me', [A('Me', [-1.2, 1.6], anim='idle', face='smile', yaw=150)], 'MyRoom',
      mood='night', move='creep'),
    S(38.03, 39.30, 'And every night,', 'ws', 'Me', [A('Me', [-6.0, -2.5], anim='idle', face='smile', yaw=160)], 'MayaDark', mood='night', move='creep'),
    S(39.30, 40.97, 'the light across the street turns on.', 'ins', 'Me', [A('Me', [-6.0, -2.5], anim='idle', face='smile', yaw=160)], 'MayaLit',
      mood='night', focus='house_lit', move='push'),
    # ---- school
    S(40.97, 42.49, 'At school they laugh at me.', 'ws', 'Me',
      [A('Me', [0, 0], anim='sad', face='sad', yaw=0), A('Friend', [-3.6, 1.2], anim='point', face='laugh', yaw=40),
       A('Girl1', [3.4, 1.4], anim='point', face='laugh', yaw=-40)], 'School', move='push'),
    S(42.49, 44.01, 'They say my Wrapped would just be three words,', 'mcu', 'Friend',
      [A('Friend', [0, 0.4], anim='point', face='laugh', yaw=-15)], 'School', move='push'),
    S(44.01, 46.11, 'a thousand times.', 'cu', 'Me', [A('Me', [0, 0], anim='idle', face='sad', yaw=0)], 'School', move='creep', side=-1),
    # ---- the blackout
    S(46.11, 47.27, 'Then, on Wrapped day,', 'ews', 'Girl1', CROWD, 'Town', move='push'),
    S(47.27, 48.33, 'the power goes out.', 'ws', 'Girl1', [dict(a, anim='shock', face='shock') for a in CROWD], 'Town', mood='blackout',
      move='crash_in'),
    S(48.33, 49.25, 'The whole town.', 'top', 'Girl1', BORED, 'Town', mood='blackout', move='drift'),
    S(49.25, 50.07, 'No Wi-Fi.', 'ins', 'Girl1', [A('Girl1', [12.5, -3.5], anim='idle', face='shock', yaw=0)], 'PhonesB', mood='blackout',
      focus='phone_dead', move='crash_in'),
    S(50.07, 50.77, 'No phones.', 'cu', 'Girl1', [A('Girl1', [0, 0.4], anim='shock', face='shock', yaw=0)], 'Town', mood='blackout', move='crash_in'),
    S(50.77, 51.69, 'No music.', 'two', 'TwinA',
      [A('TwinA', [-1.3, 0.4], anim='sad', face='sad', yaw=20), A('TwinB', [1.3, 0.4], anim='sad', face='sad', yaw=-20)], 'Town', mood='blackout',
      move='push'),
    S(51.69, 53.75, 'Everyone sits in the dark, bored.', 'ws', 'TwinA', BORED, 'Town', mood='blackout', move='creep'),
    S(53.75, 55.53, "But my record player doesn't need power.", 'ins', 'Me', [A('Me', [-1.5, -0.6], anim='idle', face='smug', yaw=40)], 'MyRoom',
      mood='blackout', focus='record_player', move='reveal_push'),
    S(55.53, 56.47, 'You wind it up.', 'mcu', 'Me', [A('Me', [0.6, -0.6], anim='point', face='grin', yaw=70)], 'MyRoom', mood='blackout', move='crash_in'),
    S(56.47, 58.45, "So I open my window and play Grandpa's song.", 'ws', 'Me', [A('Me', [-1.2, 1.6], anim='cheer', face='grin', yaw=150)],
      'MyRoom', mood='blackout', move='push'),
    S(58.45, 59.95, 'Loud.', 'cu', 'Me', [A('Me', [0, 0], anim='idle', face='grin', yaw=0)], 'MyRoom', mood='blackout', move='crash_in'),
    # ---- hush 2
    S(59.95, 60.25, 'Hush,', 'ins', 'Me', [A('Me', [-1.5, -0.6], anim='dance', face='laugh', yaw=40)], 'MyRoom', mood='blackout',
      focus='record_player', move='crash_in'),
    S(60.25, 60.65, 'hush,', 'mcu', 'Me', [A('Me', [0, 0], anim='disco', face='laugh', yaw=0)], 'MyRoom', mood='blackout', move='crash_in'),
    S(60.65, 61.53, 'hush.', 'ws', 'Friend', DANCERS, 'Town', mood='blackout', move='crash_in'),
    # ---- the street wakes up
    S(61.53, 62.81, 'People come outside.', 'ws', 'Girl1',
      [A('Girl1', [-5.0, 2.5], walkTo=[-2.0, 0.6], anim='walk', face='shock', yaw=60), A('Boy1', [5.0, 2.5], walkTo=[2.2, 0.8], anim='walk', face='shock', yaw=-60)],
      'Town', mood='blackout', move='drift'),
    S(62.81, 63.53, 'One by one.', 'ms', 'TwinA', [A('TwinA', [-2.5, 1.0], walkTo=[0, 0.3], anim='walk', face='smile', yaw=70)], 'Town',
      mood='blackout', move='push'),
    S(63.53, 64.61, 'Then the whole street.', 'ews', 'Friend', [dict(a, anim='cheer', face='laugh') for a in BORED], 'Town', mood='blackout',
      move='drift'),
    S(64.61, 66.01, 'And then someone sings along.', 'mcu', 'Me', [A('Me', [0, 0], anim='idle', face='shock', yaw=10)], 'MyRoom', mood='blackout',
      move='crash_in'),
    S(66.01, 67.63, 'From the window across the street.', 'ins', 'Me', [A('Me', [-6.0, -2.5], anim='idle', face='shock', yaw=160)], 'MayaLit',
      mood='night', focus='house_lit', move='crash_in'),
    S(67.63, 68.25, 'Maya.', 'cu', 'Maya', [A('Maya', [0, 0.6], anim='idle', face='smile', yaw=0)], 'MayaLit', mood='night', move='crash_in'),
    S(68.25, 69.61, 'She knew all three words.', 'mcu', 'Maya', [A('Maya', [0, 0.6], anim='talk', face='grin', yaw=-10, talk=[0, 99])], 'MayaLit',
      mood='night', move='push'),
    # ---- the morning after
    S(69.61, 71.41, 'Next morning, the power comes back.', 'ws', 'Girl1', CROWD, 'Town', move='dive', dive_h=45, dive_t=1.4),
    S(71.41, 73.31, 'Maya posts her Wrapped without the sticker.', 'ms', 'Maya', [A('Maya', [0, 0.4], anim='point', face='smile', yaw=-10)], 'Town',
      move='push'),
    S(73.31, 74.37, 'Number one song.', 'ins', 'Maya', [A('Maya', [12.5, -3.5], anim='idle', face='smile', yaw=0)], 'PhonesB', focus='phone_reveal',
      move='crash_in'),
    # ---- hush 3
    S(74.37, 74.65, 'Hush,', 'ins', 'Maya', [A('Maya', [12.5, -3.5], anim='idle', face='smile', yaw=0)], 'PhonesB', focus='phone_reveal', move='crash_in'),
    S(74.65, 74.99, 'hush,', 'mcu', 'Maya', [A('Maya', [0, 0.4], anim='disco', face='laugh', yaw=0)], 'Town', move='crash_in'),
    S(74.99, 75.41, 'hush.', 'mcu', 'Me', [A('Me', [0, 0.4], anim='dance', face='laugh', yaw=0)], 'Town', move='crash_in'),
    S(75.41, 76.75, 'A thousand plays.', 'cu', 'Maya', [A('Maya', [0, 0.4], anim='idle', face='smile', yaw=0, faceAt=[[0.5, 'grin']])], 'Town',
      move='creep'),
    S(76.75, 79.15, 'Grandpa checks his phone for the first time in years.', 'ms', 'Grandpa',
      [A('Grandpa', [0, 0.2], anim='think', face='think', yaw=0, animAt=[[1.5, 'shock']], faceAt=[[1.5, 'shock']])], 'GrandpaRoom', move='push'),
    S(79.15, 81.11, 'His Wrapped says he has one listener.', 'ins', 'Grandpa', [A('Grandpa', [12.5, -3.5], anim='idle', face='smile', yaw=0)],
      'PhonesB', focus='phone_one', move='reveal_push'),
    # ---- hush 4
    S(81.11, 81.49, 'Hush,', 'cu', 'Grandpa', [A('Grandpa', [0, 0.2], anim='cheer', face='laugh', yaw=0)], 'GrandpaRoom', move='crash_in'),
    S(81.49, 81.77, 'hush,', 'two', 'Maya',
      [A('Me', [-1.4, 0.4], anim='dance', face='laugh', yaw=20), A('Maya', [1.4, 0.4], anim='disco', face='laugh', yaw=-20)], 'Town', move='crash_in'),
    S(81.77, 82.65, 'hush.', 'ws', 'Friend',
      DANCERS + [A('Me', [-1.2, -1.6], anim='dance', face='laugh', yaw=10), A('Maya', [1.4, -1.6], anim='dance', face='laugh', yaw=-10)],
      'Town', move='drift'),
]

json.dump(dict(dur=82.65, keys=['wrapped', 'vinyl', 'record', 'hush', 'maya', 'grandpa', 'sticker', 'listener', 'power', 'thousand'],
               music=[[0, 'playful'], [0.56, 'suspense'], [0.73, 'playful']],
               cast=CAST, things=THINGS, places=PLACES, shots=shots),
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'timed.json'), 'w', encoding='utf8'), indent=1)
print('timed.json:', len(shots), 'shots, 82.65 s')
