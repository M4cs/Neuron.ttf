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

const food = (term, body, scene = 'kitchen', tier = 2) => add(term, body, 'Food & Drink', scene, tier)
const fruit = (term, body, rank = 2) => food(term, body, 'garden', rank)
const leaf = (x = 61, y = 14, c = green) => rot(-30, x, y, e(x, y, 16, 7, c))
const stem = l(wood, 6, 50, 34, 46, 9) + leaf()
const light = rot(23, 28, 44, e(28, 44, 4, 10, white))
const ball = (c, h = 33, w = 34) => e(50, 55, w, h, c)
const whole = (c, detail = '', extra = stem) => ball(c) + detail + extra + light
const seeds = (c = ink) => repeat(8, (i) => rot(i * 45, 50, 53, e(50, 36, 2, 4, c)))
const cut = (c, inner, core) => d(50, 50, 43, c) + d(50, 50, 35, inner) + d(50, 50, 14, core)
const citrus = (name, c, inner) =>
  fruit(
    name,
    cut(c, white, white) +
      repeat(8, (i) => rot(45 * i, 50, 50, p(inner, 50, 44, 39, 22, 45, 17, 55, 17, 61, 22))) +
      d(50, 50, 6, c),
  )
citrus('orange-slice|orange wedge|citrus slice', orange, gold)
citrus('grapefruit|blood orange', gold, pink)
citrus('lime-slice|slice of lime', pine, lime)
citrus('lemon-slice|slice of lemon', gold, cream)
fruit('apricot', whole(orange, t(rust, 3, 'M48 25Q64 47 53 86')))
fruit(
  'papaya',
  rot(
    23,
    50,
    50,
    e(50, 50, 30, 46, green) +
      e(50, 50, 25, 41, orange) +
      e(50, 50, 14, 31, gold) +
      repeat(5, (i) => m(d(45, 30 + i * 10, 4, earth))),
  ),
)
fruit(
  'fig|fresh fig',
  b(grape, 'M44 4Q42 22 19 54Q6 93 50 96Q96 91 80 53Q55 22 55 4Z') +
    e(49, 63, 23, 24, cream) +
    d(49, 64, 18, rose) +
    seeds(white),
)
fruit(
  'persimmon',
  e(50, 56, 40, 31, orange) +
    e(50, 39, 33, 19, gold) +
    s(50, 27, 23, pine, 5, 0.4) +
    l(wood, 5, 50, 26, 45, 9) +
    light,
)
fruit('plum-fruit|purple plum', whole(grape, e(48, 52, 26, 27, violet)))
fruit('nectarine', whole(red, e(42, 46, 25, 25, orange) + t(rust, 3, 'M49 24Q65 47 55 78')))
fruit('guava', whole(lime, e(53, 56, 28, 31, pink) + seeds(cream)))
fruit(
  'dragon-fruit|pitaya|pitahaya',
  s(47, 51, 45, green, 9, 0.65) +
    e(50, 53, 36, 41, rose) +
    e(49, 53, 28, 35, white) +
    seeds() +
    d(50, 52, 3, ink),
  1,
)
fruit(
  'star-fruit|carambola',
  s(50, 54, 48, lime, 5, 0.58) +
    s(50, 54, 39, gold, 5, 0.54) +
    s(50, 54, 23, cream, 5, 0.35) +
    d(50, 54, 5, wood),
)
fruit(
  'passion-fruit|passionfruit',
  cut(grape, gold, orange) + seeds(earth) + repeat(5, (i) => d(...polar(i * 72, 9), 3, earth)),
)
fruit(
  'pomegranate',
  p(red, 36, 28, 30, 5, 47, 14, 54, 2, 62, 15, 72, 7, 63, 30) +
    ball(rose, 38, 37) +
    d(50, 56, 29, cream) +
    repeat(10, (i) => d(...polar(i * 36, 21, 50, 56), 6, red)) +
    repeat(5, (i) => d(...polar(i * 72, 9, 50, 56), 6, wine)),
)
fruit(
  'lychee|litchi',
  d(39, 44, 26, rose) +
    repeat(9, (i) => d(...polar(i * 40, 17, 39, 44), 6, red)) +
    d(61, 64, 26, white) +
    d(62, 65, 13, wood) +
    leaf(),
)
fruit(
  'durian',
  s(50, 54, 45, pine, 16, 0.77) +
    s(50, 54, 36, lime, 16, 0.85) +
    m(e(37, 54, 11, 25, gold)) +
    l(wood, 6, 49, 20, 63, 5),
)
fruit(
  'jackfruit',
  e(50, 53, 30, 42, pine) +
    repeat(5, (i) => repeat(3, (j) => d(34 + j * 16, 26 + i * 14, 6, lime))) +
    l(earth, 7, 49, 18, 40, 4),
)
fruit('quince', whole(gold, e(50, 40, 28, 34, cream) + e(45, 63, 25, 21, gold)))
fruit('cantaloupe|muskmelon', cut(green, orange, cream) + repeat(5, (i) => e(50, 40 + i * 5, 4, 2, sand)))
fruit('honeydew|honeydew melon', cut(pine, lime, white) + seeds(sand))
fruit(
  'whole-watermelon|watermelon fruit',
  e(50, 50, 45, 33, green) + repeat(3, (i) => t(pine, 6, 'M' + (32 + i * 16) + ' 22q-13 30 0 56')) + light,
)
const berry = (c, q) =>
  b(green, 'M19 25L24 6L47 19L68 6L76 29') +
  repeat(4, (i) => repeat(4 - i, (j) => d(24 + i * 9 + j * 18, 34 + i * 17, 12, (i + j) % 3 === 2 ? q : c))) +
  e(22, 29, 4, 4, white)
fruit('raspberry', berry(rose, red), 1)
fruit('blackberry|blackberries', berry(night, grape))
fruit('mulberry', rot(25, 50, 50, berry(grape, wine)))
fruit(
  'cranberries|cranberry',
  d(33, 60, 23, red) +
    d(62, 35, 21, rose) +
    d(68, 69, 19, red) +
    d(29, 51, 5, white) +
    d(60, 29, 5, pink) +
    leaf(28, 25, pine),
)
fruit('gooseberry', whole(lime, m(t(green, 4, 'M46 27Q13 59 45 84')) + d(50, 89, 4, earth)))
fruit(
  'plantain',
  b(green, 'M6 24Q56 89 89 18L94 24Q77 105 6 43Z') +
    t(lime, 7, 'M15 40Q48 79 79 44') +
    r(85, 9, 10, 16, wood),
)
fruit(
  'banana-peel|banana skin',
  p(gold, 46, 17, 55, 19, 68, 56, 95, 76, 61, 65, 46, 92, 35, 68, 5, 78, 35, 53) +
    p(orange, 47, 32, 58, 61, 46, 88) +
    r(45, 9, 11, 13, earth),
)
fruit(
  'cocoa-pod|cacao pod|cacao',
  rot(
    33,
    50,
    50,
    e(50, 52, 30, 43, rust) + e(50, 54, 20, 40, orange) + e(50, 55, 6, 37, gold) + r(46, 4, 8, 18, earth),
  ),
)
const veg = (name, art) => food(name, art, 'farm')
const tops = m(rot(-45, 38, 20, e(38, 20, 7, 17, green))) + e(50, 17, 7, 15, pine)
const root = (c, k) => p(c, 23, 58, 77, 58, 50, 97) + ball(c, 30, 32) + e(50, 38, 27, 13, k) + tops + light
veg('radish', root(rose, red) + p(white, 40, 81, 59, 81, 50, 97))
veg('turnip', root(white, lilac))
veg('beetroot|beet|beets', root(wine, rose))
veg('parsnip', root(sand, cream) + p(cream, 17, 43, 82, 43, 49, 97))
veg('daikon|white radish', b(white, 'M20 28H77Q80 75 48 97Q20 66 20 28') + tops + l(sand, 4, 58, 62, 66, 62))
veg(
  'pumpkin|squash',
  m(e(32, 58, 27, 31, rust) + e(41, 58, 22, 34, orange)) +
    e(50, 58, 13, 37, gold) +
    t(pine, 8, 'M49 23Q42 7 65 9'),
)
veg(
  'butternut-squash|butternut',
  b(sand, 'M37 13Q21 23 31 39C-12 110 115 110 68 40Q76 10 37 13') +
    r(44, 5, 11, 14, pine) +
    e(43, 61, 14, 25, gold),
)
veg(
  'zucchini|courgette',
  rot(42, 50, 50, r(33, 8, 34, 84, pine, 15) + r(39, 15, 10, 72, green, 5) + r(43, 2, 15, 16, lime, 2)),
)
veg(
  'okra|lady finger',
  rot(
    30,
    50,
    50,
    p(green, 32, 15, 68, 15, 50, 97) +
      p(lime, 42, 17, 54, 17, 50, 83) +
      r(34, 10, 32, 14, pine, 3) +
      r(45, 5, 10, 11, lime),
  ),
)
veg(
  'leek',
  rot(
    29,
    50,
    50,
    r(37, 36, 26, 60, white, 12) + p(green, 37, 59, 18, 4, 52, 39, 62, 9, 64, 58) + r(44, 9, 11, 44, pine, 3),
  ),
)
veg(
  'scallion|spring onion|green onion',
  repeat(3, (i) =>
    rot(-24 + i * 24, 50, 80, r(42, 46, 16, 49, white, 8) + r(45, 6, 10, 61, i % 2 ? pine : green, 4)),
  ),
)
veg(
  'asparagus',
  repeat(3, (i) =>
    rot(
      i * 14 - 14,
      50,
      91,
      r(43, 19, 14, 73, green, 5) + e(50, 24, 9, 20, pine) + p(lime, 43, 22, 57, 22, 50, 8),
    ),
  ) + r(26, 63, 49, 8, rose, 4),
)
veg(
  'celery',
  m(rot(-18, 50, 88, r(40, 17, 20, 77, lime, 8) + s(50, 19, 14, green))) +
    r(40, 15, 20, 75, pine, 5) +
    s(50, 15, 15, green),
)
veg(
  'cabbage',
  ball(green, 38, 40) +
    e(50, 48, 29, 31, lime) +
    m(b(pine, 'M9 42Q39 55 50 92Q18 90 9 42') + l(mint, 3, 28, 59, 42, 80)),
)
veg(
  'lettuce|iceberg lettuce',
  repeat(5, (i) =>
    rot(-53 + i * 27, 50, 79, e(50, 44, 18, 29, i % 2 ? green : lime) + d(50, 26, 14, i % 2 ? green : lime)),
  ) + l(cream, 6, 50, 44, 50, 81),
)
veg(
  'kale',
  repeat(3, (i) =>
    rot(
      -28 + i * 28,
      50,
      85,
      e(50, 37, 15, 33, pine) + s(50, 37, 24, green, 9, 0.62) + l(lime, 4, 50, 28, 50, 88),
    ),
  ),
)
veg(
  'cauliflower',
  m(e(33, 55, 25, 24, green)) +
    e(50, 73, 27, 18, pine) +
    repeat(6, (i) => d(...polar(i * 60, 21, 50, 42), 16, cream)) +
    d(50, 39, 24, white),
)
veg(
  'artichoke',
  r(43, 54, 14, 42, pine) +
    e(50, 41, 30, 34, green) +
    repeat(3, (i) => m(rot(-27, 32, 32 + i * 14, e(32, 32 + i * 14, 10, 22, i % 2 ? pine : lime)))),
)
veg(
  'pea|green peas|peas',
  repeat(
    3,
    (i) => d(...polar(90 + i * 120, 23), 20, green) + d(...polar(90 + i * 120, 19, 45, 44), 10, lime),
  ),
)
veg(
  'bok-choy|pak choi',
  m(rot(-27, 50, 81, r(44, 26, 15, 58, white, 7) + e(50, 26, 16, 24, green))) +
    e(50, 31, 17, 28, pine) +
    r(41, 37, 18, 52, cream, 9),
)
veg(
  'jalapeno|jalapeno pepper',
  b(green, 'M10 80Q25 71 36 39Q49 13 77 39Q85 70 10 80') +
    t(lime, 4, 'M41 55L51 40') +
    l(pine, 7, 64, 32, 74, 16, 84, 20),
)
const bean = (x, y, a, c) =>
  rot(a, x, y, e(x, y, 14, 25, c) + t(cream, 4, 'M' + x + ' ' + (y - 15) + 'q-6 9 0 15t0 15'))
for (const [name, c, q] of [
  ['walnut', wood, earth],
  ['almond', sand, wood],
  ['pecan', earth, rust],
  ['pistachio', lime, sand],
  ['hazelnut', rust, earth],
  ['cashew', cream, sand],
  ['coffee-bean|coffee beans', earth, '482522'],
]) {
  const i = [wood, sand, earth, lime, rust, cream, '482522'].indexOf(c)
  food(name, bean(32, 43, 15 + i * 13, c) + bean(60, 59, 58 - i * 17, q) + bean(68, 32, 24, c))
}
const bakery = (name, x, k = 2) => food(name, x, 'cafe', k)
const cone = p(sand, 24, 46, 76, 46, 50, 98) + m(l(wood, 3, 36, 48, 58, 80) + l(wood, 3, 30, 59, 59, 59))
const scoop = (x, y, c) => d(x, y, 19, c) + e(x - 6, y - 8, 6, 4, white)
bakery(
  'ice-cream-cone|triple scoop ice cream',
  cone + scoop(32, 45, pink) + scoop(66, 45, mint) + scoop(50, 22, wood) + d(50, 6, 6, red),
  1,
)
bakery(
  'ice-pop|popsicle|ice lolly',
  r(44, 52, 12, 44, sand, 6) +
    r(23, 5, 54, 68, rose, 20) +
    r(23, 30, 54, 24, gold) +
    r(23, 52, 54, 24, aqua, 6) +
    r(30, 16, 7, 30, white, 3),
  1,
)
bakery(
  'chocolate-ice-cream|chocolate ice pop',
  r(44, 51, 12, 44, sand, 6) +
    r(22, 5, 56, 67, earth, 13) +
    r(29, 13, 8, 34, wood, 4) +
    repeat(7, (i) => d(31 + ((i * 11) % 40), 17 + ((i * 21) % 43), 3, cream)),
)
bakery(
  'sundae|ice cream sundae',
  p(chrome, 11, 47, 89, 47, 56, 81, 44, 81) +
    r(45, 73, 10, 20, sky) +
    e(50, 90, 24, 5, chrome) +
    scoop(32, 40, pink) +
    scoop(65, 40, cream) +
    scoop(50, 24, white) +
    d(51, 8, 6, red),
)
bakery(
  'banana-split',
  b(gold, 'M3 50Q53 73 96 42Q57 104 3 50') +
    scoop(22, 47, pink) +
    scoop(50, 39, white) +
    scoop(78, 47, wood) +
    d(50, 18, 6, red),
)
const slice = (a, c) =>
  p(sand, 8, 54, 91, 36, 91, 78, 8, 83) +
  p(a, 8, 58, 90, 49, 90, 65, 8, 73) +
  p(c, 8, 55, 74, 16, 92, 38, 35, 55) +
  e(52, 34, 12, 8, white)
bakery('cheesecake|cheese cake', slice(cream, white) + d(52, 28, 8, red))
bakery(
  'chocolate-cake|chocolate cake slice',
  slice(earth, wood) + r(19, 56, 61, 7, earth) + d(62, 26, 7, earth),
)
bakery(
  'tiramisu',
  r(8, 30, 84, 51, earth, 5) + r(8, 45, 84, 11, cream) + r(8, 67, 84, 8, cream) + e(50, 31, 42, 9, wood),
)
bakery(
  'brownie|chocolate brownie',
  r(13, 23, 74, 59, earth, 6) +
    p(wood, 13, 23, 79, 15, 95, 62, 21, 62) +
    repeat(8, (i) => d(25 + ((i * 31) % 61), 27 + ((i * 11) % 30), 4, cream)),
)
bakery(
  'muffin|blueberry muffin',
  p(wood, 14, 44, 86, 44, 73, 90, 27, 90) +
    repeat(5, (i) => r(26 + 11 * i, 51, 6, 35, sand, 3)) +
    e(50, 37, 41, 24, cream) +
    repeat(5, (i) => d(23 + i * 14, 31 + (i % 2) * 12, 6, sea)),
)
bakery(
  'cinnamon-roll|cinnamon bun',
  e(50, 54, 43, 32, wood) +
    e(50, 45, 41, 29, sand) +
    t(earth, 6, 'M89 49C96 14 20 10 17 43C14 74 84 77 76 45C76 27 36 21 34 44Q34 58 56 51') +
    l(white, 5, 31, 27, 37, 59, 60, 22, 63, 57),
)
bakery(
  'macaron|french macaron',
  repeat(
    3,
    (i) =>
      e(50, 72 - i * 23, 32, 14, [violet, green, rose][i]) +
      r(18, 69 - i * 23, 64, 6, white, 3) +
      e(50, 66 - i * 23, 30, 9, [lilac, mint, pink][i]),
  ),
)
bakery(
  'eclair',
  rot(
    -23,
    50,
    50,
    r(3, 30, 94, 40, wood, 20) +
      r(3, 39, 94, 17, cream, 9) +
      r(4, 25, 92, 22, earth, 11) +
      r(16, 30, 57, 6, sand, 3),
  ),
)
bakery(
  'churros|churro',
  repeat(3, (i) => rot(-20 + i * 20, 50, 79, r(40, 5, 20, 88, wood, 7) + r(45, 9, 6, 82, sand, 3))),
)
bakery(
  'marshmallows|marshmallow',
  r(10, 22, 42, 56, cream, 8) +
    r(10, 22, 42, 47, white, 8) +
    rot(-17, 63, 56, r(45, 30, 40, 54, pink, 10) + r(45, 31, 33, 48, white, 9)),
)
bakery(
  'gingerbread-man|gingerbread',
  d(50, 21, 18, wood) +
    r(32, 33, 36, 38, wood, 14) +
    m(l(wood, 16, 39, 42, 14, 33) + l(wood, 18, 43, 59, 30, 88) + l(cream, 4, 26, 78, 42, 85)) +
    pair(44, 18, 3) +
    t(white, 3, 'M44 26Q50 31 57 26') +
    d(50, 48, 5, red) +
    d(50, 60, 5, green),
  1,
)
bakery(
  'gummy-bear',
  m(d(28, 16, 12, red) + d(24, 57, 13, rose) + e(33, 80, 16, 14, red)) +
    e(50, 62, 24, 29, red) +
    e(50, 31, 31, 25, red) +
    pair(37, 28, 4, wine) +
    e(50, 39, 13, 9, pink) +
    d(50, 36, 5, wine),
)
bakery(
  'cotton-candy|candy floss|candyfloss',
  p(white, 35, 56, 65, 56, 50, 99) +
    repeat(5, (i) => d(...polar(i * 72, 18, 50, 38), 20, i % 2 ? lilac : pink)) +
    d(48, 35, 24, 'ffaccf'),
)
bakery(
  'candy-cane|peppermint cane',
  t(red, 15, 'M31 89V30Q31 5 55 11Q76 12 68 32') +
    repeat(4, (i) => l(white, 7, 26, 31 + i * 15, 36, 38 + i * 15)) +
    l(white, 7, 46, 6, 51, 15),
)
bakery(
  'wafer|wafer cookie',
  rot(
    31,
    50,
    50,
    r(25, 10, 51, 80, wood, 3) +
      r(25, 6, 47, 78, cream, 3) +
      repeat(4, (i) => r(27 + i * 11, 7, 3, 75, sand)) +
      repeat(6, (i) => r(26, 10 + i * 13, 44, 3, sand)),
  ),
)
bakery(
  'sourdough|bread loaf|loaf of bread',
  r(6, 25, 88, 52, wood, 25) +
    e(49, 42, 42, 22, sand) +
    repeat(4, (i) => rot(27, 24 + i * 16, 36, e(24 + i * 16, 36, 4, 13, cream))),
)
bakery(
  'toast|slice of bread',
  r(17, 21, 66, 68, wood, 6) +
    e(50, 28, 40, 18, wood) +
    r(24, 25, 52, 57, cream, 4) +
    e(50, 28, 32, 12, cream) +
    r(39, 39, 24, 20, gold, 3),
)
bakery(
  'brioche|bread bun|dinner roll',
  e(50, 60, 38, 24, wood) + d(50, 36, 21, sand) + m(e(32, 50, 20, 24, sand)) + e(42, 28, 9, 4, cream),
)
bakery(
  'pretzel-stick|breadsticks',
  repeat(4, (i) => rot(i * 12 - 18, 50, 83, r(44, 7, 12, 90, wood, 6) + r(47, 8, 4, 79, sand, 2))),
)
const tray = e(50, 58, 46, 32, chrome) + e(50, 54, 44, 30, white)
food(
  'omelette|omelet',
  tray +
    e(50, 54, 35, 20, gold) +
    p(cream, 15, 56, 68, 34, 85, 52, 48, 56) +
    repeat(5, (i) => d(29 + 9 * i, 57 + (i % 3) * 5, 3, green)),
)
food(
  'sunny-side-up|fried egg',
  e(41, 52, 39, 30, white) + e(63, 46, 29, 38, white) + d(51, 50, 21, gold) + d(45, 43, 7, cream),
)
food(
  'bacon-and-eggs|breakfast',
  tray +
    e(35, 50, 20, 16, cream) +
    d(32, 53, 9, gold) +
    repeat(2, (i) => t(rust, 8, 'M' + (55 + i * 12) + ' 33q10 12 0 21t1 18')),
)
food(
  'sushi-roll|maki|maki roll',
  d(50, 50, 42, pine) +
    d(50, 50, 32, white) +
    ng(50, 50, 20, orange) +
    r(43, 36, 10, 28, lime) +
    d(60, 58, 7, red),
  'cafe',
  1,
)
food(
  'nigiri|salmon sushi',
  rot(
    -21,
    50,
    50,
    r(10, 38, 80, 36, cream, 16) +
      r(6, 24, 88, 31, orange, 15) +
      repeat(4, (i) => l(white, 4, 16 + i * 18, 30, 26 + i * 18, 49)),
  ),
)
food(
  'onigiri|rice triangle',
  p(white, 50, 7, 96, 86, 4, 86) + r(26, 54, 48, 33, pine, 3) + e(50, 38, 9, 7, rose),
)
food(
  'sashimi',
  tray +
    repeat(4, (i) =>
      rot(
        -18,
        24 + i * 17,
        50,
        r(17 + i * 17, 37, 15, 36, orange, 3) + l(cream, 3, 18 + i * 17, 45, 30 + i * 17, 56),
      ),
    ),
)
food(
  'tempura',
  tray +
    repeat(3, (i) =>
      rot(i * 27 - 27, 50, 73, r(40, 28, 20, 49, gold, 9) + p(red, 50, 33, 36, 13, 49, 17, 63, 8)),
    ),
)
food(
  'paella',
  e(50, 56, 48, 32, night) +
    e(50, 51, 43, 27, orange) +
    repeat(7, (i) => d(...polar(i * 51, 19, 50, 51), 6, [red, lime, cream][i % 3])),
)
food(
  'meatballs',
  tray +
    repeat(
      7,
      (i) =>
        d(...polar(i * 52, 17, 50, 55), 12, i % 2 ? rust : earth) +
        d(...polar(i * 52, 16, 47, 50), 3, orange),
    ),
)
food(
  'tortellini',
  tray +
    repeat(5, (i) => e(...polar(i * 72, 19, 50, 54), 13, 9, gold) + d(...polar(i * 72, 19, 50, 53), 4, wood)),
)
food(
  'ravioli',
  tray +
    repeat(
      4,
      (i) =>
        ng(...polar(45 + i * 90, 18, 50, 54), 17, cream, 4, 45) +
        d(...polar(45 + i * 90, 18, 50, 54), 7, gold),
    ),
)
food(
  'lasagna|lasagne',
  r(9, 31, 82, 49, rust, 5) +
    repeat(3, (i) => r(11, 36 + i * 14, 79, 7, cream, 3)) +
    e(50, 31, 41, 11, gold) +
    repeat(4, (i) => d(20 + i * 18, 30, 4, red)),
)
food(
  'spaghetti-and-meatballs|meatball spaghetti',
  tray +
    repeat(6, (i) => e(...polar(i * 60, 15, 50, 55), 18, 10, gold)) +
    repeat(3, (i) => d(...polar(i * 120, 13, 50, 49), 9, earth)),
)
food(
  'tortilla|flour tortilla',
  e(50, 62, 43, 22, wood) +
    e(50, 52, 43, 22, sand) +
    e(50, 43, 43, 22, cream) +
    repeat(7, (i) => d(...polar(i * 51, 15, 50, 41), 3, sand)),
)
food(
  'nachos|tortilla chips',
  tray +
    repeat(5, (i) => ng(...polar(i * 72, 19, 50, 54), 16, i % 2 ? orange : gold, 3, i * 72)) +
    d(50, 54, 12, lime),
)
food(
  'guacamole',
  r(14, 47, 72, 35, earth, 16) +
    e(50, 48, 37, 17, pine) +
    e(50, 44, 31, 14, lime) +
    p(gold, 49, 42, 67, 8, 88, 29) +
    d(31, 41, 5, red),
)
food(
  'hot-sauce|chili sauce',
  r(28, 30, 44, 64, red, 8) +
    r(39, 12, 22, 31, rust, 4) +
    r(35, 4, 30, 13, pine) +
    r(28, 46, 44, 30, white) +
    s(50, 60, 13, orange),
)
food(
  'ketchup|tomato sauce',
  r(23, 25, 54, 70, red, 13) +
    r(32, 10, 36, 24, rust, 7) +
    r(29, 6, 42, 12, white, 3) +
    e(50, 59, 24, 20, cream) +
    d(50, 63, 10, red) +
    s(50, 53, 8, green),
)
food(
  'mustard',
  r(24, 26, 52, 68, gold, 12) +
    p(gold, 24, 33, 45, 7, 54, 7, 76, 33) +
    r(43, 3, 14, 17, red, 3) +
    e(50, 56, 20, 17, white) +
    r(28, 53, 44, 8, red),
)
food(
  'soda-can|drink can|pop can|can of soda',
  r(24, 8, 52, 84, red, 9) +
    m(r(29, 15, 5, 69, rose, 2)) +
    r(23, 6, 54, 10, chrome, 4) +
    r(23, 84, 54, 9, chrome, 4) +
    s(50, 50, 24, white, 6, 0.57) +
    d(50, 50, 10, gold),
  'cafe',
  1,
)
food(
  'water-bottle|bottle of water',
  r(29, 22, 42, 72, ice, 13) +
    r(34, 33, 32, 57, aqua, 8) +
    r(38, 13, 24, 17, ice) +
    r(36, 5, 28, 13, sea, 3) +
    r(29, 44, 42, 29, sky) +
    d(50, 58, 9, ice),
  'cafe',
)
food(
  'milk-carton|carton of milk',
  r(23, 28, 55, 64, white) +
    p(ice, 59, 30, 78, 27, 78, 88, 59, 92) +
    p(sky, 23, 28, 37, 12, 68, 12, 78, 28) +
    r(34, 5, 34, 9, sea) +
    r(23, 52, 36, 30, sky) +
    d(41, 66, 9, white),
)
const shake = (c, a) =>
  p(chrome, 20, 31, 80, 31, 66, 95, 34, 95) +
  p(c, 24, 34, 76, 34, 63, 88, 38, 88) +
  l(a, 5, 55, 38, 64, 6, 79, 6) +
  e(50, 32, 30, 9, a)
food(
  'milkshake|strawberry milkshake',
  shake(pink, white) + repeat(3, (i) => d(33 + i * 17, 27, 10, white)) + d(52, 13, 7, red),
  'cafe',
)
food('smoothie|fruit smoothie', shake(violet, pink) + d(36, 28, 8, rose) + leaf(39, 15), 'cafe')
food('lemonade|lemon juice', shake(gold, cream) + d(25, 31, 13, orange) + s(25, 31, 11, white, 7), 'cafe')
food('orange-juice|glass of orange juice', shake(orange, gold) + r(31, 40, 10, 19, cream, 3), 'cafe')
food(
  'iced-tea|iced coffee',
  shake(wood, cream) + r(35, 42, 14, 11, cream, 3) + r(51, 53, 13, 13, sand, 3),
  'cafe',
)
food(
  'latte|cappuccino|latte art',
  d(48, 50, 40, white) +
    r(79, 42, 17, 21, white, 5) +
    d(47, 50, 33, wood) +
    d(38, 45, 12, cream) +
    d(55, 45, 12, cream) +
    p(cream, 28, 50, 66, 50, 47, 68),
  'cafe',
  1,
)
food(
  'coffee-to-go|takeaway coffee|paper coffee cup',
  p(white, 17, 23, 83, 23, 71, 93, 29, 93) +
    p(wood, 21, 39, 79, 39, 74, 73, 26, 73) +
    r(10, 13, 80, 14, night, 4) +
    r(18, 6, 64, 13, steel, 5) +
    e(50, 56, 10, 14, cream) +
    l(earth, 3, 52, 44, 47, 66),
  'cafe',
  1,
)
food(
  'tea-bag|teabag',
  r(17, 29, 45, 60, cream, 8) +
    r(22, 55, 35, 30, wood, 5) +
    t(earth, 3, 'M40 34Q60 -12 79 26V53') +
    r(68, 49, 23, 24, green, 4),
)
food(
  'champagne-glass|flute glass',
  p(ice, 29, 6, 71, 6, 55, 67, 45, 67) +
    p(gold, 34, 25, 66, 25, 52, 63, 48, 63) +
    r(47, 63, 6, 29, chrome) +
    e(50, 91, 25, 4, ice) +
    d(44, 31, 4, white),
  'cafe',
)
food(
  'wine-bottle|bottle of wine',
  r(27, 31, 46, 65, pine, 8) +
    r(40, 4, 20, 38, pine, 3) +
    r(38, 4, 24, 12, wine, 3) +
    r(27, 48, 46, 31, cream) +
    e(50, 63, 12, 9, wine),
  'cafe',
)
food(
  'beer-bottle|bottled beer',
  r(30, 24, 40, 72, earth, 13) +
    r(40, 5, 20, 32, earth, 4) +
    r(37, 4, 26, 8, gold, 2) +
    r(30, 46, 40, 30, green) +
    s(50, 61, 14, white),
  'cafe',
)
food(
  'whiskey|whisky|bourbon',
  p(ice, 10, 16, 90, 16, 80, 86, 20, 86) +
    p(wood, 18, 41, 82, 41, 76, 78, 24, 78) +
    rot(22, 39, 49, r(25, 37, 27, 27, cream, 4)) +
    r(53, 29, 22, 22, white, 3),
  'cafe',
)
food('mojito', shake(lime, green) + leaf(32, 27) + r(41, 42, 13, 12, white, 2), 'cafe')
food(
  'margarita',
  p(ice, 7, 21, 93, 21, 50, 69) +
    p(lime, 17, 29, 83, 29, 50, 62) +
    r(47, 62, 6, 28, chrome) +
    e(50, 89, 25, 5, ice) +
    d(27, 21, 15, green) +
    s(27, 21, 12, cream, 6),
  'cafe',
)
food(
  'matcha|matcha bowl',
  e(50, 70, 30, 9, night) +
    r(10, 36, 80, 43, steel, 22) +
    e(50, 35, 40, 19, ice) +
    e(50, 37, 34, 13, green) +
    s(50, 36, 13, lime, 6),
  'cafe',
)
