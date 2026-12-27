import {
  add,
  range,
  repeat,
  rect as r,
  oval as e,
  dot as d,
  poly as p,
  path as b,
  trace as t,
  line as l,
  group,
  spin as rot,
  place as at,
  flip,
  both as m,
  star as s,
  ngon as ng,
  wheel,
  eye,
  pair,
  polar,
  ice,
  white,
  cream,
  gold,
  rust,
  orange,
  pink,
  rose,
  wine,
  red,
  ink,
  night,
  steel,
  chrome,
  aqua,
  sky,
  sea,
  teal,
  lime,
  green,
  pine,
  mint,
  earth,
  wood,
  sand,
  violet,
  lilac,
  grape,
} from './studio.mjs'

// Machines, consumer electronics, astronomy and science.
const tech = (name, x, tier = 2, scene = 'lab') => add(name, x, 'Objects', scene, tier)
const music = (name, x, tier = 2) => tech(name, x, tier, 'stage')
const cosmos = (name, x, tier = 2) => add(name, x, 'Travel & Places', 'space', tier, 1)
const ring = (x, y, r1, r2, c, a) => d(x, y, r1, c) + d(x, y, r2, a)
const grid = (x, y, size, n, h, a, q = 2) =>
  repeat(n, (i) =>
    repeat(h, (j) =>
      r(x + i * size, y + j * size, size - q, size - q, Array.isArray(a) ? a[(i + j) % a.length] : a, 1),
    ),
  )
const pins = repeat(4, (i) =>
  rot(
    90 * i,
    50,
    50,
    repeat(6, (j) => r(23 + j * 10, 5, 5, 19, gold, 1)),
  ),
)
const chip = pins + r(16, 16, 68, 68, night, 7) + r(26, 26, 48, 48, steel, 3)
tech(
  'microchip|chip|processor|cpu|computer chip|integrated circuit',
  chip + r(32, 32, 36, 36, chrome, 4) + d(40, 40, 4, white),
  1,
)
tech(
  'ai-chip|neural processor|ai processor',
  chip +
    r(28, 28, 44, 44, grape) +
    m(l(lilac, 3, 34, 35, 50, 51) + l(lilac, 3, 34, 65, 50, 51) + d(34, 35, 5, mint) + d(34, 65, 5, mint)) +
    d(50, 50, 8, aqua),
  1,
)
tech(
  'motherboard|circuit board|pcb',
  r(7, 5, 86, 90, pine, 4) +
    at(38, 36, 0.5, chip) +
    grid(13, 68, 12, 4, 1, night) +
    repeat(3, (i) => r(64 + i * 8, 16, 5, 57, gold)) +
    r(7, 13, 10, 39, chrome) +
    r(60, 80, 29, 10, steel),
)
tech(
  'graphics-card|gpu|video card',
  r(5, 23, 90, 49, night, 6) +
    r(16, 69, 55, 8, gold) +
    r(3, 18, 7, 62, steel) +
    m(ring(31, 47, 20, 17, chrome, ink) + s(31, 47, 16, steel, 7) + d(31, 47, 6, night)),
)
tech(
  'memory-stick|ram|computer memory',
  rot(
    -17,
    50,
    50,
    r(5, 29, 90, 42, pine, 3) +
      grid(12, 39, 12, 6, 2, night, 1) +
      repeat(18, (i) => r(6 + i * 5, 65, 3, 7, gold)),
  ),
)
tech(
  'hard-drive|hard disk|hdd',
  r(14, 5, 72, 90, night, 7) +
    r(18, 9, 64, 70, steel, 5) +
    ring(49, 39, 27, 8, ice, night) +
    l(chrome, 9, 69, 69, 46, 56) +
    d(69, 69, 8, white) +
    r(26, 84, 31, 6, gold),
)
tech(
  'ssd|solid state drive',
  r(15, 4, 70, 92, night, 6) +
    r(19, 10, 62, 68, steel, 3) +
    grid(23, 22, 20, 3, 2, ink) +
    r(22, 82, 38, 7, gold),
)
tech(
  'usb-stick|flash drive|thumb drive|usb drive|usb',
  rot(
    34,
    50,
    50,
    r(29, 32, 42, 63, sky, 7) +
      r(35, 6, 30, 30, chrome, 3) +
      m(r(40, 13, 6, 9, night)) +
      r(36, 53, 7, 29, aqua, 3) +
      d(52, 81, 6, ink),
  ),
)
tech(
  'sd-card|memory card|sd memory card',
  p(night, 17, 95, 17, 24, 39, 4, 82, 4, 82, 95) +
    repeat(5, (i) => r(37 + 8 * i, 8, 6, 21, gold)) +
    r(23, 35, 53, 50, red, 4) +
    r(23, 56, 53, 29, white),
)
tech(
  'sim-card|sim',
  p(chrome, 14, 97, 14, 3, 62, 3, 86, 27, 86, 97) +
    r(26, 28, 48, 56, gold, 8) +
    grid(29, 33, 15, 3, 3, cream, 3),
)
tech(
  'server|server rack|data center',
  r(14, 6, 72, 88, night, 6) +
    repeat(
      3,
      (i) =>
        r(20, 13 + i * 26, 60, 22, steel, 4) +
        r(25, 20 + i * 26, 26, 8, ink, 2) +
        d(62, 24 + i * 26, 4, mint) +
        d(73, 24 + i * 26, 4, gold),
    ),
  1,
)
tech(
  'pc-tower|computer tower|gaming pc',
  r(21, 4, 58, 92, night, 6) +
    r(25, 8, 50, 83, ink, 4) +
    repeat(
      2,
      (i) => ring(50, 29 + 37 * i, 17, 12, i ? pink : aqua, night) + s(50, 29 + 37 * i, 10, violet, 7),
    ) +
    r(67, 13, 4, 69, lilac, 2),
  1,
)
tech(
  'router|wifi router|modem',
  m(l(steel, 7, 25, 65, 18, 13)) +
    r(5, 50, 90, 31, night, 8) +
    r(8, 47, 84, 18, chrome, 5) +
    repeat(4, (i) => d(21 + 13 * i, 72, 3, mint)) +
    r(69, 69, 16, 6, ink, 2),
)
tech(
  'computer-fan|cooling fan',
  r(6, 6, 88, 88, night, 6) +
    d(50, 50, 36, ink) +
    repeat(8, (i) => rot(45 * i, 50, 50, e(57, 31, 8, 15, steel))) +
    ring(50, 50, 11, 6, chrome, night) +
    repeat(4, (i) => rot(90 * i, 50, 50, d(15, 15, 4, white))),
)
tech(
  'heatsink|heat sink',
  r(11, 56, 78, 22, steel, 3) +
    repeat(7, (i) => r(12 + i * 11, 22, 8, 47, chrome) + r(12 + i * 11, 22, 4, 54, ice)) +
    r(17, 76, 66, 5, wood),
)
tech(
  'tablet|tablet computer|drawing tablet',
  r(7, 16, 86, 68, night, 4) +
    r(13, 20, 71, 59, sky, 3) +
    p(lilac, 14, 73, 47, 38, 63, 58, 82, 42, 82, 79, 14, 79) +
    d(32, 34, 9, gold) +
    d(88, 50, 3, white),
)
tech(
  'smartwatch|digital watch|fitness tracker',
  r(34, 1, 32, 98, steel, 8) +
    r(14, 21, 72, 60, night, 16) +
    r(22, 27, 56, 48, ink, 11) +
    t(mint, 4, 'M26 51H37L44 40L57 63L61 48H73') +
    r(85, 38, 8, 13, chrome, 2),
)
tech(
  'flip-phone|folding phone',
  rot(
    -14,
    50,
    50,
    r(23, 2, 54, 45, sky, 8) +
      r(29, 7, 42, 33, ice, 3) +
      r(23, 49, 54, 49, steel, 8) +
      r(27, 46, 46, 8, night, 3) +
      grid(35, 58, 11, 3, 3, white),
  ),
)
tech(
  'old-phone|brick phone|mobile handset',
  r(22, 11, 56, 85, sea, 11) +
    r(27, 2, 9, 24, night, 3) +
    r(31, 21, 38, 28, lime, 5) +
    grid(31, 56, 13, 3, 3, ice) +
    r(39, 15, 22, 4, chrome),
)
tech(
  'earbuds|wireless earbuds|earphones',
  m(
    rot(
      -15,
      27,
      50,
      r(24, 24, 14, 61, ice, 6) +
        e(23, 30, 18, 15, white) +
        e(12, 30, 6, 10, steel) +
        d(30, 28, 4, night) +
        r(27, 73, 8, 7, chrome, 3),
    ),
  ),
)
tech(
  'vr-headset|virtual reality headset|vr goggles|virtual reality|vr',
  r(10, 22, 80, 45, night, 16) +
    r(30, 13, 40, 17, steel, 5) +
    b(white, 'M3 46Q3 28 17 28H83Q97 28 97 46V69Q95 84 70 80L50 65L30 80Q3 86 3 69Z') +
    m(r(13, 41, 27, 25, ink, 9) + d(27, 53, 7, aqua)),
  1,
)
tech(
  'smart-speaker|voice assistant',
  r(19, 13, 62, 76, steel, 11) +
    e(50, 87, 31, 8, night) +
    e(50, 14, 31, 9, aqua) +
    e(50, 14, 24, 5, night) +
    grid(27, 37, 8, 6, 5, night, 5),
)
tech(
  'power-bank|portable charger',
  r(21, 10, 58, 80, chrome, 6) +
    r(27, 4, 47, 13, night, 3) +
    r(34, 7, 21, 6, white) +
    p(gold, 54, 24, 28, 55, 47, 55, 39, 76, 70, 43, 51, 43),
)
tech(
  'charger|wall adapter',
  m(r(33, 6, 7, 30, steel, 2)) +
    r(21, 28, 58, 52, white, 11) +
    r(26, 52, 48, 27, chrome, 5) +
    r(37, 59, 26, 9, ink, 3) +
    r(43, 74, 14, 20, white),
)
tech(
  'solar-panel|solar cell',
  r(45, 53, 10, 37, steel) +
    r(27, 85, 46, 8, chrome, 4) +
    r(6, 20, 88, 61, ice, 3) +
    grid(9, 25, 17, 5, 3, [sea, sky]),
)
tech(
  'webcam|web camera',
  r(20, 70, 60, 13, night, 4) +
    r(42, 51, 16, 25, steel) +
    r(6, 20, 88, 40, night, 17) +
    ring(50, 40, 25, 19, steel, ink) +
    ring(50, 40, 13, 8, sky, sea) +
    d(45, 35, 5, ice) +
    d(81, 38, 4, red),
)
tech(
  'security-camera|surveillance camera|cctv',
  l(steel, 9, 49, 47, 68, 81, 88, 81) +
    r(80, 66, 11, 28, night) +
    rot(
      -22,
      50,
      35,
      r(12, 18, 75, 37, chrome, 4) +
        r(7, 24, 27, 32, night, 5) +
        ring(18, 39, 12, 7, ink, aqua) +
        r(6, 14, 85, 12, white, 4),
    ),
)
tech(
  'dslr-camera|dslr|dslr camera',
  r(7, 25, 86, 58, ink, 9) +
    r(23, 13, 32, 20, steel, 5) +
    r(69, 17, 16, 11, night) +
    ring(48, 53, 27, 21, chrome, night) +
    ring(48, 53, 16, 11, sea, ink) +
    d(41, 46, 6, aqua) +
    r(78, 33, 9, 37, steel, 4),
)
tech(
  'binoculars|field glasses',
  m(p(night, 7, 71, 17, 16, 38, 16, 44, 66) + ring(25, 65, 22, 16, steel, sea) + d(21, 59, 7, ice)) +
    r(34, 32, 32, 14, night, 4) +
    r(44, 24, 12, 21, chrome, 3),
)
tech(
  'vintage-tv|old tv|retro tv|crt television',
  m(l(steel, 5, 50, 29, 30, 6) + r(21, 79, 10, 13, night, 2)) +
    r(5, 24, 90, 60, wood, 7) +
    r(11, 30, 56, 49, ink, 9) +
    r(16, 34, 47, 40, teal, 8) +
    repeat(4, (i) => r(24, 39 + i * 6, 5, 31 - i * 7, cream)) +
    d(80, 41, 9, night) +
    d(80, 63, 8, steel),
  1,
  'room',
)
tech(
  'remote-control|tv remote|remote',
  rot(
    17,
    50,
    50,
    r(31, 3, 37, 94, night, 7) +
      d(41, 14, 6, red) +
      ring(50, 35, 13, 6, chrome, ink) +
      grid(36, 54, 10, 3, 4, white, 4),
  ),
)
tech(
  'game-cartridge|video game cartridge|cartridge',
  r(13, 8, 74, 85, steel, 4) +
    r(18, 16, 64, 46, chrome, 4) +
    r(27, 21, 46, 37, sea, 2) +
    s(50, 39, 17, gold) +
    r(21, 66, 58, 27, night) +
    repeat(9, (i) => r(24 + 6 * i, 76, 3, 16, gold)),
  1,
)
tech(
  'game-console|video game console|console',
  r(6, 23, 88, 58, steel, 5) +
    r(11, 27, 78, 39, chrome, 3) +
    r(26, 31, 48, 19, night, 2) +
    r(32, 36, 36, 6, ink) +
    d(17, 72, 4, red) +
    r(47, 69, 32, 8, ink, 2),
)
tech(
  'game-controller|console controller|gaming pad',
  m(rot(24, 25, 58, r(10, 21, 31, 62, night, 13))) +
    r(14, 25, 72, 37, steel, 11) +
    r(19, 38, 24, 8, ink) +
    r(27, 30, 8, 24, ink) +
    d(67, 45, 7, red) +
    d(79, 36, 6, gold) +
    m(d(39, 56, 6, ink)),
  1,
)
tech(
  'arcade-stick|arcade joystick',
  p(steel, 8, 60, 20, 45, 84, 45, 94, 63, 92, 86, 6, 86) +
    r(6, 65, 88, 21, night, 3) +
    r(26, 22, 9, 40, chrome) +
    d(30, 24, 15, red) +
    d(25, 20, 5, pink) +
    e(63, 56, 9, 6, gold) +
    e(79, 55, 7, 6, rose),
)
tech(
  'camera-film|film roll|roll of film',
  r(8, 20, 44, 65, gold, 4) +
    r(6, 16, 48, 12, night, 3) +
    r(6, 78, 48, 10, night, 3) +
    r(39, 32, 56, 45, earth, 5) +
    repeat(5, (i) => r(44 + i * 10, 36, 6, 5, cream) + r(44 + i * 10, 67, 6, 5, cream)) +
    r(52, 45, 29, 18, night),
)
tech(
  'film-reel|movie reel',
  ring(48, 47, 43, 35, steel, chrome) +
    repeat(5, (i) => d(...polar(i * 72, 22, 48, 47), 10, night)) +
    d(48, 47, 7, ink) +
    l(steel, 6, 49, 87, 96, 87),
)
tech(
  'camcorder|video camcorder',
  r(21, 27, 65, 44, steel, 5) +
    r(9, 34, 22, 34, night, 4) +
    e(10, 50, 7, 18, sky) +
    r(38, 33, 40, 30, ice, 4) +
    d(50, 42, 5, red) +
    r(40, 18, 41, 12, night, 4),
)
music(
  'turntable|record player|dj deck',
  r(5, 16, 90, 68, wood, 7) +
    r(8, 16, 84, 60, steel, 4) +
    ring(44, 46, 28, 20, ink, night) +
    ring(44, 46, 11, 5, red, cream) +
    l(white, 4, 81, 28, 76, 60, 62, 68) +
    d(81, 28, 6, ink),
  1,
)
music(
  'vinyl-record|record|lp|vinyl',
  ring(50, 50, 46, 38, ink, night) +
    ring(50, 50, 30, 26, ink, night) +
    ring(50, 50, 18, 5, red, white) +
    p(steel, 13, 35, 25, 18, 38, 35),
)
music(
  'boombox|boom box|ghetto blaster',
  r(23, 9, 54, 27, ink, 4) +
    r(31, 16, 38, 11, cream) +
    r(4, 26, 92, 59, steel, 6) +
    m(ring(26, 57, 18, 13, night, ink) + d(26, 57, 7, chrome)) +
    r(39, 30, 22, 8, aqua) +
    r(40, 49, 20, 22, cream, 3) +
    r(43, 58, 14, 5, red),
  1,
)
music(
  'cassette-player|portable cassette player|tape player',
  r(18, 8, 64, 84, gold, 6) +
    r(24, 17, 52, 49, night, 5) +
    r(30, 22, 41, 37, steel, 3) +
    m(wheel(40, 39, 7, white, ink)) +
    grid(26, 71, 13, 4, 1, [red, white]),
)
music(
  'mixing-console|audio mixer|mixer board|mixing desk',
  r(5, 14, 90, 73, night, 4) +
    grid(12, 21, 13, 6, 2, [chrome, red, gold]) +
    repeat(6, (i) => r(15 + i * 13, 49, 5, 33, ink) + r(12 + i * 13, 52 + ((i * 13) % 25), 11, 7, ice, 2)),
)
music(
  'synthesizer|synth|synth keyboard',
  r(4, 22, 92, 58, grape, 5) +
    r(9, 29, 29, 11, aqua) +
    grid(44, 28, 12, 4, 1, [pink, gold]) +
    repeat(10, (i) => r(10 + i * 8, 46, 7, 29, white) + r(15 + i * 8, 46, 4, i % 3 ? 15 : 3, night)),
)
music(
  'grand-piano|piano',
  m(l(ink, 7, 24, 63, 22, 92)) +
    b(night, 'M5 67V40Q20 21 54 15L88 5Q73 37 95 45V67') +
    repeat(10, (i) => r(10 + i * 8, 55, 7, 13, white) + r(15 + i * 8, 55, 4, i % 3 ? 8 : 3, ink)),
  1,
)
music(
  'electric-guitar|rock guitar',
  rot(
    36,
    50,
    50,
    p(red, 15, 90, 30, 45, 50, 60, 69, 43, 84, 87, 51, 78) +
      r(44, 11, 12, 63, wood) +
      r(42, 2, 15, 19, sand) +
      l(cream, 3, 49, 16, 49, 74) +
      r(34, 65, 29, 9, white),
  ),
  1,
)
music(
  'acoustic-guitar|classical guitar',
  rot(
    36,
    50,
    50,
    d(50, 75, 23, wood) +
      e(50, 52, 19, 17, sand) +
      r(45, 8, 10, 48, earth) +
      d(50, 62, 10, ink) +
      r(41, 5, 18, 16, wood, 2) +
      l(cream, 3, 50, 16, 50, 84),
  ),
)
music(
  'bass-guitar|bass instrument',
  rot(
    33,
    50,
    50,
    b(sky, 'M30 42Q51 61 65 45Q87 79 66 94Q11 98 30 42') +
      r(44, 8, 12, 66, wood) +
      r(43, 3, 16, 13, sand) +
      r(32, 66, 35, 8, white) +
      l(cream, 3, 50, 11, 50, 84),
  ),
)
music(
  'ukulele|uke',
  rot(
    31,
    50,
    50,
    d(50, 73, 22, orange) +
      d(50, 49, 16, gold) +
      r(45, 15, 10, 39, wood) +
      r(43, 4, 14, 17, sand, 3) +
      d(50, 59, 10, earth) +
      l(white, 3, 50, 11, 50, 83),
  ),
)
music(
  'cello|double bass',
  m(e(35, 72, 13, 19, rust) + e(38, 43, 12, 13, wood)) +
    e(50, 66, 12, 24, wood) +
    r(46, 5, 8, 68, earth) +
    d(50, 8, 8, rust) +
    l(cream, 2, 50, 12, 50, 95),
)
music(
  'harp',
  p(gold, 9, 12, 55, 25, 88, 11, 75, 89, 42, 94) +
    p(night, 21, 24, 54, 33, 75, 23, 66, 80, 46, 82) +
    repeat(5, (i) => r(39 + i * 7, 26, 3, 49, cream)),
)
music(
  'trombone',
  rot(
    -27,
    50,
    50,
    t(gold, 8, 'M11 38H85Q94 49 84 55H21Q5 66 22 71H75') +
      p(orange, 62, 57, 94, 44, 94, 90, 62, 76) +
      r(16, 48, 9, 23, chrome),
  ),
)
music(
  'clarinet|oboe',
  rot(
    38,
    50,
    50,
    r(43, 5, 14, 80, night, 5) +
      repeat(5, (i) => d(47, 20 + i * 11, 4, cream)) +
      p(ink, 42, 77, 58, 77, 68, 95, 32, 95) +
      r(33, 89, 33, 5, chrome),
  ),
)
music(
  'harmonica',
  rot(
    -25,
    50,
    50,
    r(6, 30, 88, 41, steel, 7) +
      r(10, 34, 80, 13, ice, 4) +
      r(6, 48, 88, 16, earth) +
      repeat(8, (i) => r(11 + i * 10, 51, 5, 9, night)),
  ),
)
music(
  'drum-set|drum kit|drums',
  m(l(steel, 3, 15, 19, 15, 82) + e(15, 18, 14, 7, gold) + r(8, 40, 30, 23, red, 4)) +
    ring(50, 59, 31, 25, rose, white) +
    d(50, 59, 10, steel),
)
music(
  'tambourine',
  ring(50, 50, 43, 32, rust, cream) +
    repeat(9, (i) => d(...polar(40 * i, 38), 7, chrome)) +
    d(50, 50, 24, white),
)
music(
  'bongo-drums|bongos',
  m(
    p(wood, 4, 31, 48, 31, 40, 78, 15, 78) +
      e(26, 29, 22, 10, cream) +
      r(7, 42, 38, 7, rust) +
      l(gold, 3, 16, 48, 25, 74, 35, 48),
  ),
)
music(
  'music-box|musical box',
  p(wood, 12, 42, 86, 42, 78, 88, 22, 88) +
    r(8, 16, 84, 26, sand, 4) +
    r(17, 21, 66, 15, earth) +
    r(40, 60, 20, 14, gold) +
    r(53, 5, 6, 34, night) +
    e(46, 32, 10, 7, ink),
)
music(
  'stage-speaker|subwoofer|speaker box|loudspeaker cabinet',
  r(19, 5, 62, 90, night, 5) +
    ring(50, 28, 15, 10, steel, ink) +
    ring(50, 65, 24, 18, chrome, ink) +
    d(50, 65, 10, violet),
)
music(
  'gramophone|phonograph',
  r(16, 69, 65, 23, wood, 4) +
    r(12, 63, 73, 8, earth, 3) +
    t(gold, 7, 'M65 64V45Q45 50 48 27') +
    rot(22, 47, 32, e(46, 32, 37, 24, orange) + e(46, 31, 29, 17, gold) + e(51, 33, 11, 7, earth)),
)
const globe = (c, q) => d(50, 50, 43, c) + b(q, 'M16 25Q13 86 82 72Q56 105 24 82Q-3 65 16 25')
cosmos(
  'jupiter|gas giant',
  globe(sand, wood) +
    r(11, 25, 78, 9, cream, 5) +
    r(8, 42, 84, 13, rust, 5) +
    r(13, 62, 74, 10, cream, 5) +
    e(64, 60, 15, 9, orange) +
    r(27, 77, 46, 6, white, 3),
  1,
)
cosmos('neptune', globe(sky, sea) + e(49, 40, 38, 4, aqua) + e(64, 63, 20, 6, sea) + e(31, 29, 13, 5, ice))
cosmos('uranus', globe(aqua, teal) + rot(64, 50, 50, e(50, 50, 49, 13, ice) + e(50, 51, 41, 7, mint)))
cosmos(
  'mercury-planet|planet mercury',
  globe(chrome, steel) +
    d(36, 34, 11, steel) +
    d(62, 58, 14, night) +
    d(68, 54, 8, steel) +
    d(48, 79, 5, night),
)
cosmos(
  'venus-planet|planet venus|venus',
  globe(gold, orange) +
    t(cream, 8, 'M16 32Q27 52 81 25M13 63Q40 41 81 68') +
    t(rust, 5, 'M24 76Q53 70 61 82'),
)
cosmos(
  'planet-mars|mars planet',
  globe(orange, rust) +
    e(50, 13, 21, 7, white) +
    d(30, 42, 9, rust) +
    p(rust, 50, 40, 90, 55, 70, 55, 78, 70, 44, 56),
)
cosmos(
  'pluto|dwarf planet',
  globe(sand, wood) +
    e(44, 48, 14, 19, cream) +
    e(67, 48, 16, 19, cream) +
    p(cream, 33, 55, 56, 75, 80, 56) +
    d(36, 23, 8, earth),
)
cosmos('europa|europa moon', globe(cream, sand) + t(rust, 3, 'M26 16Q74 30 70 85M11 55L78 20M17 67L39 83'))
cosmos(
  'asteroid|meteorite|space rock',
  ng(49, 49, 45, steel, 7, -79) +
    ng(42, 45, 34, chrome, 8, -30) +
    d(32, 28, 11, steel) +
    d(61, 58, 15, night) +
    d(59, 61, 10, steel) +
    d(29, 59, 7, steel),
)
cosmos(
  'black-hole|blackhole|singularity',
  d(50, 50, 34, gold) +
    d(50, 50, 28, ink) +
    rot(-16, 50, 52, e(50, 52, 49, 10, orange) + e(50, 51, 48, 5, cream)) +
    e(50, 41, 23, 13, ink),
  1,
)
cosmos(
  'spiral-galaxy|galaxy spiral',
  rot(
    -26,
    50,
    50,
    e(50, 50, 47, 23, grape) +
      t(lilac, 7, 'M8 57C39 92 119 38 66 34C34 26 15 58 44 58C60 63 75 42 54 45') +
      e(50, 51, 11, 8, cream),
  ) +
    s(20, 18, 12, aqua, 4) +
    s(75, 73, 8, white, 4),
  1,
)
cosmos(
  'supernova|exploding star',
  s(50, 50, 49, red, 13, 0.38) +
    s(50, 50, 41, orange, 8, 0.55) +
    s(50, 50, 36, gold, 6, 0.49) +
    d(50, 50, 14, white),
)
cosmos(
  'pulsar|neutron star',
  s(50, 50, 48, sky, 4, 0.16, 41) + d(50, 50, 26, sea) + d(50, 50, 19, aqua) + s(50, 50, 21, white, 7),
)
cosmos(
  'sunspot|solar flare',
  s(50, 50, 48, rust, 13, 0.79) +
    d(50, 50, 39, orange) +
    d(45, 45, 31, gold) +
    d(49, 29, 9, rust) +
    d(64, 51, 6, orange),
)
cosmos(
  'space-station|orbital station|orbital platform',
  rot(
    -19,
    50,
    50,
    m(r(6, 12, 28, 77, sea) + grid(9, 15, 12, 2, 6, sky, 2)) +
      r(9, 45, 82, 10, steel) +
      r(39, 13, 22, 67, ice, 7) +
      r(33, 35, 34, 28, chrome, 5) +
      d(50, 48, 9, sea) +
      r(45, 5, 10, 14, gold),
  ),
  1,
)
cosmos(
  'lunar-rover|moon rover|mars rover|rover',
  r(10, 49, 78, 23, chrome, 4) +
    repeat(3, (i) => wheel(20 + i * 30, 75, 12)) +
    r(20, 15, 7, 39, steel) +
    r(13, 9, 33, 17, cream) +
    d(33, 16, 7, night) +
    r(48, 35, 44, 10, sea, 2) +
    r(42, 43, 18, 8, gold),
  1,
)
cosmos(
  'space-capsule|crew capsule',
  p(ice, 12, 66, 35, 16, 65, 16, 88, 66) +
    r(10, 62, 80, 17, steel, 4) +
    r(29, 9, 42, 13, chrome, 4) +
    ring(50, 42, 17, 12, night, sky) +
    p(orange, 25, 79, 75, 79, 50, 95),
)
cosmos(
  'lander|moon lander|lunar lander',
  m(l(steel, 5, 33, 56, 15, 87, 4, 87) + r(23, 36, 12, 29, gold)) +
    ng(50, 36, 31, chrome, 8) +
    r(28, 54, 44, 19, orange) +
    m(windowL(31, 23)) +
    r(40, 44, 20, 10, steel),
)
function windowL(x, y) {
  return p(sea, x, y, x + 14, y + 9, x, y + 16)
}
cosmos(
  'telescope-satellite|space telescope',
  rot(
    35,
    50,
    50,
    m(r(4, 42, 30, 34, sea) + grid(7, 45, 12, 2, 2, sky)) +
      r(32, 16, 36, 74, steel, 9) +
      r(32, 46, 36, 19, chrome) +
      e(50, 16, 18, 9, ice) +
      e(50, 16, 13, 6, night) +
      r(43, 72, 14, 18, gold),
  ),
)
cosmos(
  'rocket-engine|thruster',
  p(chrome, 38, 28, 62, 28, 87, 59, 13, 59) +
    r(27, 11, 46, 24, steel, 3) +
    r(17, 51, 66, 11, night, 3) +
    p(orange, 24, 62, 76, 62, 50, 98) +
    p(gold, 37, 62, 63, 62, 50, 83),
)
cosmos(
  'space-probe|explorer probe',
  m(r(4, 39, 27, 29, sky) + grid(6, 41, 12, 2, 2, sea)) +
    r(26, 49, 47, 8, steel) +
    ng(50, 53, 23, gold, 6) +
    r(45, 12, 10, 28, chrome) +
    b(ice, 'M29 16Q50 51 71 16') +
    d(50, 14, 5, red),
)
cosmos(
  'space-fighter|starfighter',
  m(p(steel, 7, 85, 20, 11, 28, 54, 50, 66, 43, 88) + r(12, 46, 8, 30, red, 3)) +
    p(ice, 34, 77, 50, 2, 66, 77) +
    p(sea, 43, 46, 50, 23, 57, 46) +
    p(orange, 41, 76, 59, 76, 50, 98),
  1,
)
cosmos(
  'space-suit|spacesuit',
  m(r(10, 38, 20, 36, chrome, 6) + r(25, 67, 21, 28, white, 6) + r(22, 83, 24, 12, steel, 4)) +
    r(22, 29, 56, 41, ice, 10) +
    d(50, 24, 23, white) +
    r(32, 11, 36, 23, night, 10) +
    r(36, 14, 26, 6, sky, 3) +
    r(37, 50, 26, 16, steel, 3) +
    d(45, 58, 4, orange),
)
