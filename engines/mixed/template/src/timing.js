// Written by tools/make_timing.py from the voice-over (audio/mix.wav). Hand-made here for the demo, which has no voice.
// CAPS: [caption text, start s, end s, 1 = big highlighted word]. ENV: mouth openness 0..1, one value per 1/30 s.
export const DUR = 8.0;
export const CAPS = [["In this town,", 0.2, 1.2, 0], ["your shoes", 1.2, 1.8, 0], ["GLOW", 1.8, 2.5, 1], ["I did my", 2.7, 3.6, 0], ["homework!", 3.6, 4.6, 0], ["...nothing.", 4.6, 5.2, 0], ["I ate", 5.3, 5.8, 0], ["your CAKE.", 5.8, 7.6, 1]];
export const ENV = Array.from({ length: 241 }, (_, i) => { const t = i / 30; return (t > 2.7 && t < 4.6) || (t > 5.3 && t < 6.4) ? Math.abs(Math.sin(t * 13)) * .8 : 0; });
