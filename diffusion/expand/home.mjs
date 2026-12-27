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

// Small props with clean negative space help at strongly reduced sizes.
const head = (term, body, rank = 1) => add(term, body, 'Objects', 'room', rank)
const held = (term, body, where = 'room', rank = 1) => add(term, body, 'Objects', where, rank)
head(
  'chef-hat|chefs hat|chef s hat|chef cap|toque|cook hat|baker hat|cooking hat',
  r(19, 27, 62, 57, chrome, 10) +
    r(21, 27, 56, 54, white, 8) +
    d(23, 37, 20, ice) +
    d(77, 37, 20, ice) +
    d(50, 27, 23, white) +
    m(r(32, 42, 6, 24, chrome, 3)) +
    r(13, 67, 74, 18, ice, 5) +
    r(18, 69, 58, 6, white, 2),
)
head(
  'cowboy-hat|western hat|cowgirl hat|ranch hat',
  b(wood, 'M20 60L29 26Q32 17 49 25Q65 17 71 26L80 59Z') +
    b(sand, 'M24 49L31 26Q40 22 50 30L67 25L73 47Z') +
    r(21, 46, 58, 15, earth, 5) +
    ng(50, 53, 8, gold, 4) +
    b(wood, 'M2 46Q50 67 98 46Q89 78 50 76Q8 77 2 46') +
    b(earth, 'M4 51Q45 68 96 51Q87 70 50 70Q15 70 4 51'),
)
head(
  'pirate-hat|tricorn|tricorn hat|buccaneer hat',
  b(night, 'M3 31Q20 40 29 27Q50 2 71 27Q80 40 97 31L88 67H12Z') +
    r(12, 63, 76, 9, gold, 4) +
    m(l(white, 4, 34, 45, 66, 56)) +
    d(50, 36, 13, white) +
    r(43, 43, 14, 10, white, 2) +
    m(d(45, 36, 4, ink)),
)
head(
  'beanie|knit hat|winter hat|bobble hat|wool hat',
  d(50, 14, 13, white) +
    b(rose, 'M12 67Q13 22 50 22Q88 22 88 67Z') +
    m(t(red, 6, 'M32 63Q29 37 47 24')) +
    r(7, 58, 86, 20, red, 6) +
    r(25, 60, 24, 15, cream, 2),
)
head(
  'party-hat|birthday hat|party cap',
  p(violet, 11, 90, 50, 10, 89, 90) +
    p(pink, 32, 46, 41, 27, 66, 44, 75, 61) +
    p(aqua, 18, 75, 27, 57, 74, 90, 43, 90) +
    s(50, 13, 13, gold, 8) +
    r(8, 86, 84, 10, cream, 5),
)
head(
  'santa-hat|christmas hat|elf hat|holiday hat',
  b(red, 'M7 65Q22 5 59 16Q89 16 93 54L68 39L79 70Z') +
    p(rose, 66, 26, 72, 66, 53, 65) +
    r(4, 58, 79, 21, white, 8) +
    d(88, 57, 11, white),
)
head(
  'fedora|detective hat|trilby',
  p(steel, 18, 65, 28, 25, 72, 25, 82, 65) +
    r(23, 39, 54, 17, night) +
    r(19, 50, 62, 12, rust, 2) +
    e(50, 66, 48, 11, night),
)
head(
  'beret|artist hat|french beret',
  rot(
    -14,
    50,
    52,
    r(48, 13, 7, 19, rose, 4) + e(50, 45, 45, 23, rose) + e(40, 38, 33, 17, red) + r(17, 55, 64, 11, wine, 5),
  ),
)
head(
  'hard-hat|construction helmet|safety helmet|yellow helmet',
  b(gold, 'M9 69Q9 21 50 21Q91 21 91 69') +
    r(40, 17, 20, 43, orange, 6) +
    r(4, 59, 92, 15, orange, 5) +
    r(6, 60, 85, 7, gold, 3) +
    l(white, 5, 21, 49, 26, 39),
)
head(
  'straw-hat|sun hat|garden hat',
  e(50, 61, 49, 15, sand) +
    e(50, 56, 49, 14, cream) +
    b(gold, 'M23 51Q25 12 50 16Q75 11 77 53Z') +
    r(22, 44, 56, 12, wood, 5) +
    d(71, 48, 9, red) +
    d(71, 48, 4, cream),
)
head(
  'bow-tie|bowtie|tuxedo bow',
  m(p(wine, 5, 20, 48, 39, 47, 61, 5, 80) + p(red, 5, 20, 50, 40, 48, 49, 5, 66)) +
    r(39, 35, 22, 30, rose, 6) +
    r(43, 36, 13, 9, pink, 3),
)
head(
  'mustache|moustache|handlebar mustache|handlebar moustache',
  m(
    b(earth, 'M50 29Q35 21 23 42Q8 61 3 36Q-1 64 26 66Q46 66 51 49Z') +
      b(wood, 'M48 31Q29 26 18 50Q32 56 48 31'),
  ),
)
head(
  'pixel-shades|pixel sunglasses|black sunglasses|shades|cool shades',
  r(2, 34, 96, 9, ink) +
    m(
      p(ink, 9, 40, 45, 40, 45, 59, 37, 59, 37, 66, 17, 66, 17, 59, 10, 59) +
        r(13, 41, 7, 7, ice) +
        r(20, 48, 7, 7, ice) +
        r(27, 55, 7, 7, ice) +
        r(26, 41, 7, 7, ice) +
        r(33, 48, 7, 7, ice),
    ),
)
head(
  'aviator-sunglasses|aviators|aviator glasses',
  m(
    b(gold, 'M2 32Q19 18 49 33Q44 72 21 71Q1 71 2 32') +
      b(sea, 'M7 35Q20 26 44 36Q40 67 21 65Q7 66 7 35') +
      l(aqua, 6, 13, 51, 25, 34),
  ) + r(40, 32, 20, 6, gold, 2),
)
head(
  'monocle|eye glass|eyeglass',
  t(wood, 5, 'M68 46Q86 65 65 91') + d(42, 37, 33, gold) + d(42, 37, 26, ice) + l(white, 6, 25, 42, 47, 19),
  2,
)
held(
  'coffee-mug|cup of coffee|coffee cup|mug|tea mug|hot cocoa|hot chocolate',
  t(rose, 12, 'M64 43Q94 32 94 56Q93 70 69 73') +
    r(7, 34, 66, 54, red, 14) +
    e(40, 36, 33, 8, cream) +
    e(40, 38, 27, 5, earth) +
    r(16, 48, 7, 28, pink, 3) +
    s(45, 62, 13, white) +
    m(t(white, 4, 'M28 23Q34 17 28 8')) +
    t(chrome, 5, 'M48 22Q40 15 48 4'),
  'cafe',
)
held(
  'takeaway-cup|to go cup|takeout drink',
  p(cream, 13, 26, 87, 26, 71, 93, 29, 93) +
    r(13, 26, 74, 12, white, 4) +
    l(red, 7, 48, 26, 56, 7, 78, 7) +
    r(21, 43, 58, 31, red, 3) +
    s(50, 58, 14, white),
  'cafe',
  2,
)
held(
  'cocktail-shaker|shaker',
  p(chrome, 21, 37, 79, 37, 65, 95, 35, 95) +
    r(19, 22, 62, 14, steel, 7) +
    r(32, 7, 36, 18, chrome, 4) +
    l(ice, 6, 35, 44, 42, 81),
  'cafe',
  2,
)
held(
  'handheld-microphone|stage mic|handheld mic',
  rot(
    30,
    50,
    50,
    p(night, 35, 36, 65, 36, 57, 95, 43, 95) +
      d(50, 27, 23, chrome) +
      r(26, 25, 48, 7, steel, 3) +
      r(44, 57, 12, 8, red, 2),
  ),
  'stage',
)
held(
  'tennis-racket|tennis racquet|racket|racquet',
  rot(
    32,
    50,
    50,
    r(44, 34, 12, 61, night, 4) +
      e(50, 29, 23, 30, red) +
      e(50, 29, 18, 24, white) +
      repeat(4, (i) => r(37 + 8 * i, 14, 2, 30, steel) + r(37, 17 + 8 * i, 26, 2, steel)) +
      r(44, 72, 12, 19, sky),
  ),
  'stadium',
)
held(
  'baseball-bat|wooden bat|baseball club',
  rot(
    42,
    50,
    50,
    r(45, 9, 10, 87, wood, 5) +
      r(38, 2, 24, 55, sand, 12) +
      r(44, 74, 12, 18, rust, 4) +
      r(40, 89, 20, 7, earth, 3),
  ),
  'stadium',
)
held(
  'football-helmet|gridiron helmet',
  b(sky, 'M7 63Q-1 15 48 6Q86 5 94 43L54 45L77 85L46 91Q11 80 7 63') +
    l(steel, 6, 44, 55, 89, 51, 90, 74, 62, 82) +
    s(35, 38, 19, white),
  'stadium',
)
held(
  'rose-stem|single rose|long stem rose|red rose flower',
  t(pine, 6, 'M43 94Q68 67 46 29') +
    rot(-28, 40, 64, e(40, 64, 10, 20, green)) +
    rot(37, 66, 58, e(66, 58, 9, 17, lime)) +
    e(44, 25, 26, 21, rose) +
    e(35, 21, 16, 17, red) +
    e(58, 23, 14, 17, red) +
    e(44, 16, 12, 10, wine),
  'garden',
)
held(
  'fork|dinner fork',
  rot(
    17,
    50,
    50,
    r(45, 20, 10, 75, chrome, 5) +
      r(31, 27, 38, 17, steel, 7) +
      repeat(4, (i) => r(31 + 10 * i, 3, 7, 31, ice, 3)),
  ),
  'kitchen',
)
held(
  'frying-pan|skillet|pan',
  rot(
    32,
    50,
    50,
    r(43, 38, 14, 60, night, 6) +
      d(50, 32, 31, steel) +
      d(50, 32, 24, ink) +
      e(48, 31, 17, 14, white) +
      d(47, 30, 8, gold),
  ),
  'kitchen',
)
