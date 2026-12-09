"""The fixed "In this town" cast. Every reel uses these exact looks so viewers recognise the same people.
Design reference: cast_lineup_forge.png (made with ForgeGUI, style "In This Town cast").

Use in a project's shots.py:
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'cast'))
    from in_this_town import cast
    CAST = cast('Me', 'Friend', 'Maya', 'Grandpa', 'TwinA', 'TwinB', 'Girl1')   # only the ones the reel needs
Story roles change per reel (Maya can be "the coolest girl", "the new girl", ...), the looks never do.
Outfit variants for one reel (a sweater, pyjamas) go through cast_variant(), so the face/hair/skin stay the same.
"""
import copy


def rgb(h):
    h = h.lstrip('#'); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


CAST = {
    # the narrator: navy cap, mustard hoodie, slate jeans, white sneakers
    'Me': dict(skin=rgb('#d9a37a'), shirt=rgb('#d9a035'), pants=rgb('#6f8299'), shoes=rgb('#f2f2f2'),
               hair='cap', cap_color=rgb('#25305a'), hair_color=rgb('#4a2c1a'), height=0.86, sleeves='long',
               extras=['hoodie', 'blush', 'sneakers']),
    # best friend: tall black spikes, green tee, navy pants
    'Friend': dict(skin=rgb('#b87850'), shirt=rgb('#2f9e48'), pants=rgb('#24306a'), shoes=rgb('#1a1a1e'),
                   hair='spiky_tall', hair_color=rgb('#121216'), height=0.9, sleeves='short',
                   extras=['blush', 'sneakers'], sole_color=rgb('#2a2a2e')),
    # Maya: long glossy blue-black hair, lavender knit with white collar, white pants, pink sneakers
    'Maya': dict(skin=rgb('#f4d2bc'), shirt=rgb('#c3a6ec'), pants=rgb('#f4f2f8'), shoes=rgb('#f2a6cf'),
                 hair='long_swept', hair_color=rgb('#18203a'), height=0.9, sleeves='long',
                 extras=['collar', 'blush', 'sneakers']),
    # the twins: auburn tied pigtails, yellow top, denim, coral shoes (identical on purpose)
    'TwinA': dict(skin=rgb('#f1c9a8'), shirt=rgb('#f6d64a'), pants=rgb('#3f6eb0'), shoes=rgb('#f06a52'),
                  hair='pigtails_tied', tie_hair=rgb('#6a5ad8'), hair_color=rgb('#9a4422'), height=0.84,
                  sleeves='short', extras=['blush', 'sneakers']),
    # Grandpa: full grey hair, round glasses, brown cardigan over a cream shirt, grey trousers
    'Grandpa': dict(skin=rgb('#e0b08c'), shirt=rgb('#7a4e30'), pants=rgb('#8a8680'), shoes=rgb('#3a2e26'),
                    hair='grey_full', hair_color=rgb('#c8c8c8'), height=0.96, sleeves='long',
                    inner_color=rgb('#f2e6c8'), extras=['glasses', 'cardigan', 'blush']),
    # recurring classmates / town people
    'Girl1': dict(skin=rgb('#e6b08c'), shirt=rgb('#ff6f61'), pants=rgb('#fff4e8'), shoes=rgb('#ffffff'),
                  hair='bun', hair_color=rgb('#1a1010'), height=0.88, sleeves='long', extras=['collar', 'blush', 'sneakers']),
    'Girl2': dict(skin=rgb('#ad7652'), shirt=rgb('#7fd6c2'), pants=rgb('#f6f6f6'), shoes=rgb('#ff8fb8'),
                  hair='long', hair_color=rgb('#2a1a10'), height=0.89, sleeves='long', extras=['blush', 'sneakers']),
    'Boy1': dict(skin=rgb('#8a5a3c'), shirt=rgb('#2e7dd1'), pants=rgb('#2a2a2a'), shoes=rgb('#ffcc33'),
                 hair='curly', hair_color=rgb('#120c08'), height=0.94, extras=['stripe', 'sneakers']),
    'Boy2': dict(skin=rgb('#f0c8a8'), shirt=rgb('#ffb03a'), pants=rgb('#3a3a5a'), shoes=rgb('#e0e0e0'),
                 hair='short', hair_color=rgb('#6a3a1a'), height=0.93, extras=['blush', 'sneakers']),
}
CAST['TwinB'] = copy.deepcopy(CAST['TwinA'])


def cast(*names):
    """the specs for these names (all of them when none are given), as fresh copies"""
    names = names or tuple(CAST)
    return {n: copy.deepcopy(CAST[n]) for n in names}


def cast_variant(name, new_name, **changes):
    """same person, different clothes for one reel: cast_variant('Me', 'MeSweater', shirt=rgb('#c0392b'))"""
    s = copy.deepcopy(CAST[name]); s.update(changes)
    return {new_name: s}
