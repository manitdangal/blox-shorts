"""Heather Day: in this town, a sweater only keeps you warm if someone gave it to you with love.
Voice: the user's 4 recordings (vo.wav + words.json by build_audio.py), 3 silent gaps for "huss huss huss"
(the user adds the sound in the edit) filled with dance shots on the huss beats. Writes timed.json."""
import json, os

def rgb(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]

CAST = {
    'Me': dict(skin=rgb('#e2b48c'), shirt=rgb('#9aa3ad'), pants=rgb('#2c3440'), shoes=rgb('#e8e8e8'),
               hair='short', hair_color=rgb('#2a1a10'), height=0.86, sleeves='short'),
    'MeWarm': dict(skin=rgb('#e2b48c'), shirt=rgb('#c0392b'), pants=rgb('#2c3440'), shoes=rgb('#e8e8e8'),
                   hair='short', hair_color=rgb('#2a1a10'), height=0.86, sleeves='long', extras=['collar']),
    'Heather': dict(skin=rgb('#f6d3bd'), shirt=rgb('#ff8fb8'), pants=rgb('#f4f0ff'), shoes=rgb('#ff5f8f'),
                    hair='long', hair_color=rgb('#f4cf6a'), height=0.9, sleeves='long', extras=['collar']),
    'HeatherOld': dict(skin=rgb('#f6d3bd'), shirt=rgb('#c0392b'), pants=rgb('#f4f0ff'), shoes=rgb('#ff5f8f'),
                       hair='long', hair_color=rgb('#f4cf6a'), height=0.9, sleeves='short'),
    'KidHeather': dict(skin=rgb('#f6d3bd'), shirt=rgb('#b8c4d0'), pants=rgb('#5a6a8a'), shoes=rgb('#ff5f8f'),
                       hair='pigtails', hair_color=rgb('#f4cf6a'), height=0.62, sleeves='short'),
    'Grandma': dict(skin=rgb('#e8c2a0'), shirt=rgb('#8e6bbf'), pants=rgb('#4a3a5a'), shoes=rgb('#3a2a2a'),
                    hair='grey_old', hair_color=rgb('#dcdcdc'), height=0.9, extras=['glasses', 'cardigan'], sleeves='long'),
    'OldMan': dict(skin=rgb('#d2a07a'), shirt=rgb('#d8d4cc'), pants=rgb('#5a5048'), shoes=rgb('#2a2420'),
                   hair='bald', hair_color=rgb('#cfcfcf'), height=0.98, sleeves='short'),
    'OldManWarm': dict(skin=rgb('#e0a888'), shirt=rgb('#8fc7ff'), pants=rgb('#5a5048'), shoes=rgb('#2a2420'),
                       hair='bald', hair_color=rgb('#cfcfcf'), height=0.98, sleeves='long', extras=['collar']),
    'Boy1': dict(skin=rgb('#c98e66'), shirt=rgb('#2e7dd1'), pants=rgb('#22314a'), shoes=rgb('#f0f0f0'),
                 hair='spiky', hair_color=rgb('#1a120c'), height=0.95),
    'Boy2': dict(skin=rgb('#8a5a3c'), shirt=rgb('#2fa86a'), pants=rgb('#2a2a2a'), shoes=rgb('#ffcc33'),
                 hair='cap', cap_color=rgb('#ff6a3a'), hair_color=rgb('#120c08'), height=0.96),
    'Boy3': dict(skin=rgb('#f0c8a8'), shirt=rgb('#ffb03a'), pants=rgb('#3a3a5a'), shoes=rgb('#e0e0e0'),
                 hair='curly', hair_color=rgb('#6a3a1a'), height=0.93),
    'Boy4': dict(skin=rgb('#d8a880'), shirt=rgb('#7a4ad8'), pants=rgb('#202838'), shoes=rgb('#ffffff'),
                 hair='short', hair_color=rgb('#2a1a10'), height=0.97, extras=['glasses']),
    'Girl1': dict(skin=rgb('#f3c9a8'), shirt=rgb('#ff6f61'), pants=rgb('#fff4e8'), shoes=rgb('#ff6f61'),
                  hair='pigtails', hair_color=rgb('#7a3a1a'), height=0.88, sleeves='long', extras=['collar']),
    'Girl2': dict(skin=rgb('#e6b08c'), shirt=rgb('#7fd6c2'), pants=rgb('#f6f0ff'), shoes=rgb('#ffffff'),
                  hair='bun', hair_color=rgb('#1a1010'), height=0.88, sleeves='long', extras=['collar']),
    'Girl3': dict(skin=rgb('#ad7652'), shirt=rgb('#ffd54a'), pants=rgb('#f6f6f6'), shoes=rgb('#ff8fb8'),
                  hair='long', hair_color=rgb('#2a1a10'), height=0.89, sleeves='long'),
}

# ---------------------------------------------------------------- things (front faces -y, z up, floor 0)
RAINBOW = ['#ff8fb8', '#7fd6c2', '#ffd54a', '#9b7bf2', '#ff6f61', '#6ab0ff', '#b8f06a']
def ring(i, z, r): return ['tube', RAINBOW[i % len(RAINBOW)], r, 0.42, [0, 0, z]]
THINGS = {
    # 47 sweaters worn at once: a fat rainbow "cupcake" around Heather's body (her head pops out on top)
    'cupcake': [ring(i, 0.75 + i * 0.36, 1.7 - abs(i - 3.5) * 0.08) for i in range(8)]
               + [['tube', '#ff8fb8', 0.42, 1.6, [1.85, 0, 2.4], {'tilt': [0, 70, 0]}],
                  ['tube', '#7fd6c2', 0.42, 1.6, [-1.85, 0, 2.4], {'tilt': [0, -70, 0]}]],
    'pile_big': [['block', RAINBOW[i % 7], [2.2 - (i % 3) * 0.2, 1.8, 0.32], [((i * 37) % 5 - 2) * 0.12, 0, 0.16 + i * 0.3],
                  {'tilt': [0, 0, (i * 23) % 30 - 15]}] for i in range(12)],
    'pile_small': [['block', RAINBOW[i % 7], [2.0, 1.6, 0.3], [0, 0, 0.15 + i * 0.3], {'tilt': [0, 0, (i * 29) % 26 - 13]}]
                   for i in range(4)],
    'dog_sweater': [['block', '#c8a070', [0.75, 2.1, 0.85], [0, 0, 1.4]], ['block', '#c8a070', [0.8, 0.85, 0.8], [0, -1.3, 2.2]],
                    ['block', '#9a7450', [0.42, 0.45, 0.32], [0, -1.85, 2.0]], ['ball', '#151515', 0.1, [0, -2.1, 2.08]],
                    ['ball', '#151515', 0.08, [0.2, -1.73, 2.4]], ['ball', '#151515', 0.08, [-0.2, -1.73, 2.4]],
                    ['block', '#ff5f8f', [0.95, 1.5, 1.0], [0, 0.05, 1.45]], ['block', '#ffffff', [0.97, 0.18, 1.02], [0, -0.4, 1.45]],
                    ['block', '#ffffff', [0.97, 0.18, 1.02], [0, 0.4, 1.45]],
                    ['tube', '#c8a070', 0.12, 0.8, [0, 1.2, 2.1], {'tilt': [-35, 0, 0]}]]
                   + [['tube', '#9a7450', 0.14, 1.0, [sx, sy, 0.5]] for sx in (0.25, -0.25) for sy in (-0.8, 0.8)],
    'heart_sweater': [['block', '#c0392b', [2.6, 0.35, 2.6], [0, 0, 3.0]], ['block', '#c0392b', [0.9, 0.35, 1.8], [-1.6, 0, 3.3], {'tilt': [0, 35, 0]}],
                      ['block', '#c0392b', [0.9, 0.35, 1.8], [1.6, 0, 3.3], {'tilt': [0, -35, 0]}],
                      ['tube', '#8e2418', 0.55, 0.36, [0, -0.02, 4.25], {'axis': 'Y'}],
                      ['ball', '#ff2244', 0.13, [-0.08, -0.22, 4.12]], ['ball', '#ff2244', 0.13, [0.08, -0.22, 4.12]],
                      ['cone', '#ff2244', 0.16, 0.2, [0, -0.22, 3.98], {'flip': True}],
                      ['block', '#a02a1e', [2.62, 0.37, 0.25], [0, 0, 1.8]]],
    'knitting': [['ball', '#8e6bbf', 0.45, [0.7, -0.2, 0.45]], ['ball', '#ff8fb8', 0.38, [1.4, 0.1, 0.38]],
                 ['block', '#c0392b', [1.4, 0.15, 1.0], [-0.2, 0, 1.0]],
                 ['tube', '#e8d6a0', 0.04, 1.6, [-0.5, -0.1, 1.5], {'tilt': [0, 30, 0]}], ['tube', '#e8d6a0', 0.04, 1.6, [0.1, -0.1, 1.5], {'tilt': [0, -30, 0]}],
                 ['tube', '#b07040', 0.7, 0.6, [0.95, 0.3, 0.3]]],
    'piggy': [['ball', '#ff9ec0', 0.9, [0, 0, 1.0], {'scale': [1.2, 1.0, 1.0]}], ['tube', '#ff7aa8', 0.32, 0.3, [0, -0.95, 1.0], {'axis': 'Y'}],
              ['cone', '#ff9ec0', 0.22, 0.4, [0.45, -0.2, 1.85]], ['cone', '#ff9ec0', 0.22, 0.4, [-0.45, -0.2, 1.85]],
              ['block', '#333333', [0.5, 0.1, 0.06], [0, 0, 1.9]], ['ball', '#ffd54a', 0.18, [0.6, -0.9, 0.18]],
              ['ball', '#ffd54a', 0.18, [-0.5, -1.0, 0.18]], ['ball', '#ffd54a', 0.18, [0.1, -1.2, 0.18]]],
    'sweater_rack': [['tube', '#b0b0b8', 0.08, 6.2, [0, 0, 5.2], {'axis': 'X', 'metal': True}],
                     ['tube', '#b0b0b8', 0.08, 5.2, [-3.0, 0, 2.6], {'metal': True}], ['tube', '#b0b0b8', 0.08, 5.2, [3.0, 0, 2.6], {'metal': True}]]
                    + [['block', RAINBOW[i], [0.9, 0.25, 1.5], [-2.4 + i * 0.8, 0, 4.2]] for i in range(7) if i != 3]
                    + [['block', '#8fc7ff', [1.3, 0.35, 1.9], [0, -0.1, 4.05]], ['ball', '#ffffff', 0.12, [0, -0.32, 4.7]]],
    'gift_sweater': [['block', '#8fc7ff', [1.3, 0.8, 0.45], [0, 0, 2.55]], ['block', '#6fa8e8', [1.32, 0.82, 0.1], [0, 0, 2.42]],
                     ['block', '#ff5f8f', [0.16, 0.84, 0.48], [0, 0, 2.56]], ['ball', '#ff5f8f', 0.16, [0, 0, 2.82]]],
    'snowman': [['ball', '#f4f8ff', 1.3, [0, 0, 1.2]], ['ball', '#f4f8ff', 0.95, [0, 0, 3.0]], ['ball', '#f4f8ff', 0.68, [0, 0, 4.4]],
                ['cone', '#ff8a2a', 0.12, 0.6, [0, -0.85, 4.4], {'tilt': [90, 0, 0]}], ['tube', '#c0392b', 0.75, 0.25, [0, 0, 3.8]],
                ['tube', '#202020', 0.5, 0.7, [0, 0, 5.25]], ['ball', '#151515', 0.07, [0.22, -0.6, 4.6]], ['ball', '#151515', 0.07, [-0.22, -0.6, 4.6]]],
    'snow': [['ball', '#f2f6ff', 3.0, [0, 0, 0], {'scale': [1.6, 1.0, 0.06]}]],
}

def T(name, x, y, opt=None):
    o = {'in_clear': True}
    o.update(opt or {})
    return [name, x, y, 0, o]

SNOWY = [['snow', -11, 6, 0], ['snow', 11, 5, 0], ['snow', -9, -3, 0], ['snow', 10, -2, 0]]
TOWN_PROPS = [['house', -10, 14, 0, {'color': '#f0d8c0', 'roof': '#c05050', 'w': 12}], ['house', 10, 15, 0, {'color': '#cfe0f0', 'roof': '#4a6a9a', 'w': 12}],
              ['tree', -12, 6, 0, {'s': 1.2}], ['tree', 12, 7, 0], ['lamp_post', -8, 3.5, 0], ['lamp_post', 8, 3.5, 0],
              ['snowman', 9.5, 1.5, -20], ['bench', -10, 2.5, 30]] + SNOWY
SCHOOL_PROPS = [['house', 0, 12, 0, {'color': '#d6dbe4', 'roof': '#3f5a7a', 'w': 26}], ['lockers', -11, 5, 0], ['tree', 12, 6, 0]] + SNOWY
ROOM = dict(wall='#f3e4c8', lower='#b8855a', floor='wood', light='warm', windows=[-6, 6], props=[
    ['armchair', 0.0, 1.0, 0, {'color': '#8e4a6a', 'in_clear': True}], T('knitting', 2.0, 0.4), ['rug', 0, 0, 0, {'color': '#c05050', 'w': 8, 'd': 5}],
    ['floor_lamp', -4.5, 4.5, 0], ['clock', 0, 7.9, 0, {'z': 8}], ['picture', -6, 7.9, 0, {'color': '#8ab0d0'}], ['picture', 6, 7.9, 0, {'color': '#e0a060'}],
    ['bookshelf', 11.5, 5, -90], ['plant', -11, 5, 0]])
DOOR_PROPS = [['house', 0, 7.5, 0, {'color': '#a08870', 'roof': '#4a3030', 'w': 16}], ['lamp_post', -6, 3.5, 0], ['tree', 10, 6, 0]] + SNOWY

PLACES = {
    'Town': dict(kind='outdoor', ground='pavers', backdrop='houses', props=TOWN_PROPS),
    'TownDog': dict(kind='outdoor', ground='pavers', backdrop='houses', props=TOWN_PROPS + [T('dog_sweater', 0.0, 0.0)]),
    'School': dict(kind='outdoor', ground='asphalt', backdrop='city', props=SCHOOL_PROPS),
    'SchoolCup': dict(kind='outdoor', ground='asphalt', backdrop='city', props=SCHOOL_PROPS + [T('cupcake', 0.0, 0.5)]),
    'SchoolPile': dict(kind='outdoor', ground='asphalt', backdrop='city', props=SCHOOL_PROPS + [T('pile_big', 0.0, 0.5)]),
    'GrandmaRoom': dict(ROOM),
    'MyRoom': dict(wall='#cfe0ff', lower='#5a7ab0', floor='carpet', floor_color='#4a6a9a', light='warm', windows=[0], props=[
        ['bed', -10, 4, 0, {'color': '#ff8f6a'}], ['desk', 9, 6, 0], ['poster', -3, 7.95, 0, {'color': '#ffd54a'}],
        T('piggy', 1.6, 0.2)]),
    'Shop': dict(base='Store', props=[T('sweater_rack', 0.0, 4.5)]),
    'Park': dict(kind='outdoor', ground='grass', backdrop='trees', props=[['bench', 0, 1.6, 0, {'in_clear': True}], ['lamp_post', 5, 2.5, 0],
                                                                         ['tree', -9, 6, 0], ['tree', 10, 7, 0], ['snowman', -7, 1, 25]] + SNOWY),
    'ParkGive': dict(kind='outdoor', ground='grass', backdrop='trees', props=[['bench', 3.2, 2.6, 0], ['lamp_post', 6, 2.5, 0],
        ['tree', -9, 6, 0], ['tree', 10, 7, 0], ['snowman', -7, 1, 25], T('gift_sweater', -0.15, 0.3)] + SNOWY),
    'Door': dict(kind='outdoor', ground='pavers', backdrop='houses', props=DOOR_PROPS),
    'DoorCup': dict(kind='outdoor', ground='pavers', backdrop='houses', props=DOOR_PROPS + [T('cupcake', 0.0, 0.5)]),
    'DoorPile': dict(kind='outdoor', ground='pavers', backdrop='houses', props=DOOR_PROPS + [T('pile_big', 2.6, 1.0)]),
    'Collar': dict(kind='outdoor', ground='pavers', backdrop='houses', props=DOOR_PROPS + [T('heart_sweater', 0.0, 0.0)]),
}

def A(who, at, **kw): return dict(who=who, at=at, **kw)
def S(t0, t1, text, cam, subject, actors, place, mood='sunny', **kw):
    return dict(t0=t0, t1=t1, text=text, set=place, cam=cam, subject=subject, mood=mood, actors=actors, **kw)

COUPLES = [A('Boy1', [-4.5, 1.2], anim='point', face='smile', yaw=60), A('Girl1', [-1.8, 1.4], anim='cheer', face='laugh', yaw=-50),
           A('Boy2', [2.2, 1.8], anim='wave', face='grin', yaw=45), A('Girl2', [4.8, 1.6], anim='cheer', face='laugh', yaw=-45),
           A('Girl3', [0.3, -1.6], anim='wave', face='smile', yaw=10)]
DANCE_TOWN = [A('Girl1', [-3.2, 0.8], anim='dance', face='laugh', yaw=15), A('Heather', [0, 0.2], anim='dance', face='grin', yaw=0),
              A('Girl2', [3.2, 0.8], anim='dance', face='laugh', yaw=-15)]

shots = [
    # ---- the rule
    S(0.00, 1.32, 'In this town,', 'ws', 'Girl3', COUPLES, 'Town', move='push'),
    S(1.32, 2.70, 'December 3rd is Heather Day.', 'two', 'Girl1',
      [A('Boy1', [-1.6, 0.6], anim='point', face='smile', yaw=55), A('Girl1', [1.2, 0.6], anim='cheer', face='laugh', yaw=-50)], 'Town', move='creep'),
    S(2.70, 4.22, 'You give your sweater to the one you love,', 'mcu', 'Girl1',
      [A('Girl1', [0, 0.4], anim='idle', face='shock', yaw=-10, faceAt=[[0.5, 'laugh']], animAt=[[0.5, 'cheer']])], 'Town', move='creep'),
    S(4.22, 5.34, 'but there is one rule.', 'cu', 'Me', [A('Me', [0, 0], anim='scared', face='worried', yaw=10)], 'Town', move='lock', side=-1),
    S(5.34, 6.64, 'A sweater only keeps you warm', 'ms', 'Girl2', [A('Girl2', [0, 0], anim='cheer', face='laugh', yaw=-15)], 'Town', move='push'),
    S(6.64, 8.34, 'if someone gave it to you with love.', 'two', 'Girl3',
      [A('Boy3', [-1.5, 0.5], anim='point', face='smile', yaw=50), A('Girl3', [1.3, 0.5], anim='idle', face='smile', yaw=-45,
                                                                   animAt=[[0.6, 'cheer']], faceAt=[[0.6, 'laugh']])], 'Town', move='creep'),
    # ---- huss 1: dance on the beats (bursts at +0.05 and +1.0)
    S(8.34, 9.34, '(huss)', 'ws', 'Heather', DANCE_TOWN, 'Town', move='crash_in'),
    S(9.34, 9.95, '(huss)', 'mcu', 'Heather', [A('Heather', [0, 0.2], anim='disco', face='laugh', yaw=0)], 'Town', move='crash_in'),
    S(9.95, 10.64, '(huss)', 'two', 'Girl1',
      [A('Girl1', [-1.4, 0.4], anim='disco', face='laugh', yaw=20), A('Girl2', [1.4, 0.4], anim='dance', face='grin', yaw=-20)], 'Town', move='push'),
    # ---- the town
    S(10.64, 12.84, 'So on Heather Day, everybody gives sweaters.', 'ews', 'Girl3', COUPLES, 'Town', move='drift'),
    S(12.84, 13.96, 'Couples, best friends,', 'two', 'Girl2',
      [A('Girl2', [-1.3, 0.4], anim='wave', face='laugh', yaw=25), A('Girl3', [1.3, 0.4], anim='cheer', face='laugh', yaw=-25)], 'Town', move='push'),
    S(13.96, 15.72, 'even dogs get tiny ones.', 'ins', 'Girl3', [A('Girl3', [-4.0, 1.5], anim='wave', face='smile', yaw=30)], 'TownDog',
      focus='dog_sweater', move='creep'),
    S(15.72, 17.56, 'And every boy in school gives his sweater', 'ws', 'Boy2',
      [A('Boy1', [-5.5, -1.0], walkTo=[-3.0, 0.4], anim='walk', face='smile', yaw=60), A('Boy2', [-2.4, -2.4], walkTo=[-0.9, 0.2], anim='walk', face='grin', yaw=30),
       A('Boy3', [6.0, -0.8], walkTo=[3.4, 0.8], anim='walk', face='smile', yaw=-50), A('Boy4', [4.6, -3.4], walkTo=[2.4, -1.6], anim='walk', face='smug', yaw=-30)],
      'School', move='drift'),
    S(17.56, 18.94, 'to the same girl, Heather.', 'cu', 'Heather', [A('Heather', [0, 0.5], anim='idle', face='smile', yaw=0, faceAt=[[0.4, 'grin']])],
      'School', move='crash_in'),
    S(18.94, 20.56, 'She has forty-seven sweaters.', 'ins', 'Heather', [A('Heather', [-3.5, 0.8], anim='idle', face='smug', yaw=30)], 'SchoolPile',
      focus='pile_big', move='reveal_push'),
    S(20.56, 22.46, 'She wears all of them at once.', 'ws', 'Heather', [A('Heather', [0, 0.5], anim='idle', face='grin', yaw=0)], 'SchoolCup',
      move='creep', aimUp=True),
    S(22.46, 23.84, 'She looks like a cupcake,', 'mcu', 'Heather', [A('Heather', [0, 0.5], anim='idle', face='laugh', yaw=-10)], 'SchoolCup',
      move='push', aimUp=True),
    S(23.84, 25.33, 'but she is still cold.', 'ms', 'Heather', [A('Heather', [0, 0.5], anim='scared', face='scared', yaw=10)], 'SchoolCup',
      move='lock', aimUp=True),
    # ---- me and grandma
    S(25.33, 25.95, 'Me?', 'cu', 'Me', [A('Me', [0, 0], anim='idle', face='worried', yaw=0)], 'Town', move='crash_in'),
    S(25.95, 27.91, 'I never got a sweater. Not one.', 'ms', 'Me',
      [A('Me', [-1.0, 0], anim='shrug', face='sad', yaw=15), A('Girl1', [3.6, 2.4], anim='cheer', face='laugh', yaw=-30),
       A('Boy1', [5.8, 2.6], anim='wave', face='grin', yaw=-40)], 'Town', move='creep'),
    S(27.91, 29.73, 'I am cold all winter.', 'ws', 'Me', [A('Me', [0, 0], anim='scared', face='scared', yaw=0)], 'Town', move='drift'),
    S(29.73, 31.49, 'My grandma makes one sweater every year,', 'ws', 'Grandma', [A('Grandma', [0, 1.0], anim='sit', face='smile', yaw=0)],
      'GrandmaRoom', move='creep'),
    S(31.49, 32.93, 'just one.', 'ins', 'Grandma', [A('Grandma', [0, 1.0], anim='sit', face='smile', yaw=0)], 'GrandmaRoom',
      focus='knitting', move='push'),
    S(32.93, 34.53, 'She always sews a tiny red heart inside.', 'ins', 'Grandma', [A('Grandma', [-4, 1.0], anim='idle', face='smile', yaw=0)], 'Collar',
      focus='heart_sweater', move='crash_in'),
    S(34.53, 36.35, 'She never keeps it.', 'cu', 'Grandma', [A('Grandma', [0, 1.0], anim='sit', face='smile', yaw=0, faceAt=[[0.5, 'grin']])],
      'GrandmaRoom', move='creep'),
    S(36.35, 38.21, 'She gives it to a stranger who looks cold.', 'two', 'KidHeather',
      [A('Grandma', [-1.3, 0.4], anim='point', face='smile', yaw=55), A('KidHeather', [1.0, 0.6], anim='scared', face='sad', yaw=-40,
                                                                       animAt=[[1.0, 'cheer']], faceAt=[[1.0, 'laugh']])], 'Park', move='creep'),
    # ---- huss 2: Grandma and me dance
    S(38.21, 39.21, '(huss)', 'ms', 'Grandma', [A('Grandma', [0, 0.5], anim='dance', face='laugh', yaw=0)], 'GrandmaRoom', move='crash_in'),
    S(39.21, 39.82, '(huss)', 'mcu', 'Me', [A('Me', [0, 0.5], anim='disco', face='grin', yaw=0)], 'GrandmaRoom', move='crash_in'),
    S(39.82, 40.51, '(huss)', 'two', 'Me',
      [A('Grandma', [-1.4, 0.4], anim='disco', face='laugh', yaw=20), A('Me', [1.3, 0.4], anim='dance', face='laugh', yaw=-20)], 'GrandmaRoom', move='push'),
    # ---- the plan
    S(40.51, 42.75, 'This year I saved all my money.', 'ms', 'Me', [A('Me', [-1.2, 0.2], anim='cheer', face='grin', yaw=20)], 'MyRoom', move='creep'),
    S(42.75, 45.19, 'I bought the softest sweater in the shop.', 'ws', 'Me',
      [A('Me', [0, 0], anim='point', face='shock', yaw=180, faceAt=[[1.0, 'grin']], animAt=[[1.2, 'cheer']])], 'Shop', move='creep'),
    S(45.19, 45.95, 'For Heather.', 'cu', 'Me', [A('Me', [0, 0], anim='idle', face='smug', yaw=-10)], 'Shop', move='crash_in'),
    S(45.95, 47.59, 'I walked to her house in the snow.', 'ws', 'Me',
      [A('Me', [-5.5, -0.5], walkTo=[-0.5, 0.0], anim='walk', face='smile', yaw=90)], 'Town', move='drift'),
    S(47.59, 49.10, 'I practiced what to say.', 'mcu', 'Me', [A('Me', [0, 0], anim='talk', face='grin', yaw=-15, talk=[0, 99])], 'Town', move='creep'),
    S(49.10, 51.10, 'Then I saw an old man sitting on a bench.', 'ws', 'OldMan',
      [A('OldMan', [0, 1.6], anim='sit', face='sad', yaw=0), A('Me', [-4.5, -0.5], anim='idle', face='shock', yaw=50)], 'Park', move='creep'),
    S(51.10, 52.72, 'He was shaking. He had no jacket.', 'cu', 'OldMan', [A('OldMan', [0, 0.6], anim='scared', face='scared', yaw=0)], 'Park',
      move='lock', side=-1),
    S(52.72, 53.70, 'So I gave him the sweater.', 'two', 'Me',
      [A('Me', [-1.6, 0.2], anim='point', face='smile', yaw=60), A('OldMan', [1.4, 0.5], anim='point', face='shock', yaw=-55)], 'ParkGive', move='push'),
    S(53.70, 55.66, 'His face turned warm in two seconds.', 'cu', 'OldManWarm',
      [A('OldManWarm', [0, 0.6], anim='idle', face='shock', yaw=0, faceAt=[[0.6, 'smile']])], 'Park', move='crash_in'),
    S(55.66, 57.04, 'He smiled like a little kid.', 'ms', 'OldManWarm', [A('OldManWarm', [0, 0.6], anim='cheer', face='laugh', yaw=0)], 'Park',
      move='push'),
    S(57.04, 58.00, 'I walked home.', 'ws', 'Me', [A('Me', [0, -1.0], walkTo=[4.5, 1.2], anim='walk', face='sad', yaw=-60)], 'Town', move='drift'),
    S(58.00, 59.70, 'Cold. No sweater. No Heather.', 'cu', 'Me', [A('Me', [0, 0], anim='scared', face='sad', yaw=10)], 'Town', move='creep',
      mood='storm'),
    # ---- that night
    S(59.70, 61.36, 'That night, someone knocked on my door.', 'ms', 'Heather', [A('Heather', [0, 0.5], anim='point', face='worried', yaw=0)],
      'DoorCup', mood='night', move='creep', aimUp=True),
    S(61.36, 62.24, 'It was Heather.', 'cu', 'Heather', [A('Heather', [0, 0.5], anim='idle', face='smile', yaw=0)], 'DoorCup', mood='night',
      move='crash_in', aimUp=True),
    S(62.24, 63.46, 'She took off her sweaters.', 'ms', 'Heather', [A('Heather', [0, 0.5], anim='shrug', face='grin', yaw=0)], 'DoorCup',
      mood='night', move='push', aimUp=True),
    S(63.46, 64.20, 'One by one.', 'ins', 'Heather', [A('Heather', [-1.5, 0.5], anim='idle', face='grin', yaw=20)], 'DoorPile', mood='night',
      focus='pile_big', move='crash_in'),
    S(64.20, 65.43, 'All forty-seven.', 'ws', 'HeatherOld', [A('HeatherOld', [-1.0, 0.5], anim='cheer', face='laugh', yaw=15)], 'DoorPile',
      mood='night', move='drift'),
    S(65.43, 67.81, 'And under them was one small, ugly old sweater.', 'ms', 'HeatherOld',
      [A('HeatherOld', [0, 0.5], anim='shrug', face='smile', yaw=0)], 'Door', mood='night', move='creep'),
    S(67.81, 69.17, 'Too small for her.', 'mcu', 'HeatherOld', [A('HeatherOld', [0, 0.5], anim='idle', face='laugh', yaw=-10)], 'Door',
      mood='night', move='push'),
    S(69.17, 70.95, 'She said she wore it under everything since she was six.', 'two', 'HeatherOld',
      [A('Me', [-1.4, 0.2], anim='idle', face='shock', yaw=50), A('HeatherOld', [1.3, 0.4], anim='talk', face='smile', yaw=-40, talk=[0, 99])],
      'Door', mood='night', move='creep'),
    S(70.95, 72.91, 'It was the only one that ever kept her warm.', 'cu', 'HeatherOld', [A('HeatherOld', [0, 0.5], anim='idle', face='smile', yaw=0)],
      'Door', mood='night', move='creep'),
    # flashback: the stranger and little Heather on the bench
    S(72.91, 74.91, 'A stranger gave it to her on a cold day', 'cu', 'KidHeather',
      [A('KidHeather', [0, 0.6], anim='idle', face='sad', yaw=0, faceAt=[[0.9, 'laugh']], animAt=[[0.9, 'cheer']])], 'Park', move='push'),
    S(74.91, 76.77, 'and said to give it to someone who deserves it.', 'two', 'KidHeather',
      [A('Grandma', [-2.0, 0.6], anim='point', face='smile', yaw=150), A('KidHeather', [1.5, 0.2], anim='cheer', face='laugh', yaw=-40)],
      'Park', move='creep'),
    S(76.77, 77.77, 'Then she put it on me.', 'two', 'MeWarm',
      [A('MeWarm', [-1.4, 0.2], anim='shock', face='shock', yaw=40), A('Heather', [1.3, 0.4], anim='point', face='smile', yaw=-40)],
      'Door', mood='night', move='push'),
    S(77.77, 79.93, 'For the first time in my life, I was warm.', 'cu', 'MeWarm',
      [A('MeWarm', [0, 0.2], anim='idle', face='shock', yaw=0, faceAt=[[0.8, 'smile']])], 'Door', mood='night', move='creep'),
    S(79.93, 81.01, 'I looked inside the collar.', 'mcu', 'MeWarm', [A('MeWarm', [0, 0.2], anim='think', face='think', yaw=-15)], 'Door',
      mood='night', move='push'),
    S(81.01, 82.25, 'A tiny red heart.', 'ins', 'MeWarm', [A('MeWarm', [-4, 0.5], anim='idle', face='shock', yaw=30)], 'Collar', mood='night',
      focus='heart_sweater', move='crash_in'),
    S(82.25, 83.50, "It was my grandma's.", 'cu', 'MeWarm', [A('MeWarm', [0, 0.2], anim='idle', face='shock', yaw=0, faceAt=[[0.6, 'grin']])],
      'Door', mood='night', move='lock'),
    # ---- huss 3: warm dance with Heather
    S(83.50, 84.50, '(huss)', 'two', 'MeWarm',
      [A('MeWarm', [-1.4, 0.3], anim='dance', face='laugh', yaw=20), A('Heather', [1.4, 0.3], anim='dance', face='laugh', yaw=-20)], 'Door',
      mood='night', move='crash_in'),
    S(84.50, 85.10, '(huss)', 'mcu', 'Heather', [A('Heather', [0, 0.3], anim='disco', face='grin', yaw=0)], 'Door', mood='night', move='crash_in'),
    S(85.10, 86.20, '(huss)', 'ws', 'MeWarm',
      [A('MeWarm', [-1.4, 0.3], anim='cheer', face='laugh', yaw=15), A('Heather', [1.4, 0.3], anim='disco', face='laugh', yaw=-15)], 'Door',
      mood='night', move='drift'),
]

json.dump(dict(dur=86.2, keys=['sweater', 'heather', 'warm', 'cold', 'love', 'heart', 'grandma', 'huss', 'cupcake'],
               music=[[0, 'playful'], [0.57, 'suspense'], [0.69, 'playful']],
               cast=CAST, things=THINGS, places=PLACES, shots=shots),
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'timed.json'), 'w', encoding='utf8'), indent=1)
print('timed.json:', len(shots), 'shots, 86.2 s')
