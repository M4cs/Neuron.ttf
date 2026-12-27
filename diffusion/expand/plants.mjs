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

const plant = (name, body, where = 'garden', rank = 2) => add(name, body, 'Animals & Nature', where, rank)
const f = (name, body, rank = 2) => plant(name, body, 'garden', rank)
const leaf = (x, y, a = 0, c = green, k = 1) =>
  rot(a, x, y, e(x, y, k * 8, k * 18, c) + l(pine, 2, x, y - 7 * k, x, y + 17 * k))
const stem = l(pine, 6, 50, 37, 50, 93) + leaf(36, 74, -48) + leaf(63, 79, 48, lime)
const bud = (c, n, w = 11, h = 20, k = 15, angle = 0) =>
  repeat(n, (i) => rot(angle + (i * 360) / n, 50, 37, e(50, 37 - k, w, h, c)))
const center = (c, q = 10, k = white) =>
  d(50, 37, q, c) + repeat(6, (i) => d(...polar(i * 60, q * 0.62, 50, 37), 2, k))
const bloom = (c, n, w, h, k, mid, g = gold) => stem + bud(c, n, w, h, k) + center(g, mid)
f('daisy|daisies|oxeye daisy', bloom(white, 10, 6, 15, 19, 10, orange), 1)
f(
  'dandelion',
  stem +
    repeat(13, (i) => rot((i * 360) / 13, 50, 37, l(white, 3, 50, 37, 50, 11) + d(50, 11, 6, ice))) +
    d(50, 37, 7, cream) +
    s(87, 11, 9, white, 6, 0.32),
  1,
)
f('poppy|red poppy', stem + bud(red, 4, 20, 20, 14, 45) + center(ink, 12, gold), 1)
f('marigold', stem + bud(orange, 9, 12, 14, 19) + bud(gold, 8, 10, 12, 11, 23) + center(rust, 7))
f('cosmos-flower', bloom(pink, 8, 9, 16, 18, 8))
f(
  'gerbera|gerbera daisy',
  stem + bud(rose, 14, 7, 14, 19) + bud(pink, 12, 6, 14, 14, 13) + center(earth, 10, gold),
)
f(
  'dahlia',
  stem + bud(wine, 10, 10, 18, 17) + bud(rose, 10, 9, 16, 12, 18) + bud(pink, 7, 6, 10, 8) + center(cream, 7),
)
f(
  'chrysanthemum|mum flower',
  stem + bud(orange, 16, 5, 20, 15) + bud(cream, 12, 5, 14, 11, 11) + center(rust),
)
f(
  'peony',
  stem +
    bud(rose, 6, 19, 21, 14) +
    bud(pink, 6, 15, 16, 11, 30) +
    bud('ffbada', 5, 10, 12, 7) +
    center(gold, 6),
)
f('carnation', stem + bud(rose, 8, 14, 15, 17) + bud(white, 7, 12, 11, 14, 24) + bud(red, 6, 10, 13, 8))
f('buttercup', bloom(gold, 5, 15, 19, 16, 9, orange))
f('forget-me-not|forget me not flower', bloom(sky, 5, 16, 17, 17, 9))
f('primrose', stem + bud(gold, 5, 17, 15, 16) + s(50, 37, 20, orange, 5, 0.44) + center(white, 7))
f(
  'plumeria|frangipani',
  stem +
    repeat(5, (i) => rot(i * 72, 50, 37, b(white, 'M50 37Q24 21 45 4Q61 2 50 37'))) +
    s(50, 37, 18, gold, 5, 0.41) +
    d(50, 37, 5, orange),
)
f('anemone-flower', stem + bud(lilac, 7, 14, 19, 15) + center(grape, 14, ice))
f('cornflower', stem + s(50, 37, 36, sky, 12, 0.71) + bud(sea, 7, 7, 11, 13) + center(night, 8, white))
f('gardenia', stem + bud(cream, 6, 16, 20, 14) + bud(white, 6, 15, 13, 12, 24) + bud(cream, 4, 8, 10, 8))
f('zinnia', stem + bud(red, 10, 11, 15, 19) + bud(orange, 10, 8, 14, 13, 20) + center(earth, 11, gold))
f('aster|aster flower', stem + bud(violet, 14, 7, 17, 18) + center(gold, 12))
f(
  'orchid|moth orchid',
  stem +
    bud(lilac, 3, 14, 19, 16) +
    m(rot(-53, 30, 30, e(31, 35, 15, 22, pink))) +
    p(rose, 28, 34, 50, 42, 72, 34, 50, 65) +
    center(cream, 8),
  1,
)
f(
  'daffodil|narcissus',
  stem + bud(cream, 6, 10, 20, 15) + ng(50, 36, 18, gold, 8) + d(50, 36, 11, orange) + d(47, 32, 6, white),
)
f('jasmine', stem + bud(white, 5, 10, 19, 16, 35) + center(cream, 7))
f(
  'violet-flower|wild violet',
  stem +
    bud(grape, 2, 16, 22, 13, 30) +
    bud(violet, 5, 15, 16, 14, 23) +
    s(50, 39, 15, lilac, 5, 0.45) +
    d(50, 38, 6, cream),
)
f(
  'pansy',
  stem + bud(violet, 5, 18, 17, 17, 34) + bud(grape, 4, 10, 12, 10, 45) + s(50, 37, 12, gold, 5, 0.42),
)
f('black-eyed-susan', stem + bud(gold, 11, 8, 16, 18) + center(earth, 14, ink))
f(
  'camellia',
  stem + bud(red, 7, 18, 18, 15) + bud(rose, 7, 13, 13, 13, 22) + bud(pink, 5, 11, 12, 8) + center(cream, 8),
)
f(
  'water-lily|lily pad',
  e(50, 71, 47, 16, pine) +
    e(50, 66, 45, 14, green) +
    m(rot(-57, 28, 52, e(28, 52, 11, 25, 'ff99ce')) + rot(-27, 38, 44, e(38, 44, 10, 24, white))) +
    e(50, 41, 9, 24, cream) +
    e(50, 62, 18, 7, pink),
)
f(
  'lily|tiger lily',
  stem +
    bud(orange, 6, 11, 21, 15, 30) +
    s(50, 37, 24, rust, 6, 0.35, 0) +
    m(l(white, 3, 50, 41, 40, 24) + d(40, 24, 4, earth)) +
    d(50, 39, 6, cream),
)
f(
  'crocus',
  stem + m(rot(-24, 38, 37, e(38, 37, 15, 28, violet))) + e(50, 36, 13, 31, lilac) + e(50, 31, 5, 12, gold),
)
f(
  'bleeding-heart-flower',
  stem + m(e(36, 31, 19, 18, pink)) + p(pink, 19, 38, 81, 38, 50, 67) + p(white, 43, 59, 50, 32, 57, 59),
)
f(
  'bluebell',
  t(green, 6, 'M63 94Q65 0 36 18L29 34') +
    leaf(51, 77, -33) +
    b(sky, 'M8 60L17 30Q32 13 47 31L54 60Q29 47 8 60') +
    e(31, 56, 21, 6, sea) +
    d(31, 59, 6, cream),
)
f(
  'lily-of-the-valley',
  t(green, 6, 'M68 94Q69 -9 29 13') +
    leaf(55, 77, -39) +
    repeat(3, (i) => r(18 + 6 * i, 12 + 21 * i, 27, 18, white, 9) + e(31 + 6 * i, 28 + 21 * i, 13, 4, cream)),
)
f(
  'lavender-flower|lavender sprig',
  m(rot(-20, 50, 95, l(pine, 4, 50, 21, 50, 95) + repeat(5, (i) => e(50, 25 + i * 9, 9, 7, violet)))) +
    l(green, 5, 50, 15, 50, 95) +
    repeat(6, (i) => e(50, 10 + i * 8, 9, 7, lilac)),
)
f(
  'iris|iris flower',
  stem +
    e(50, 28, 14, 24, lilac) +
    m(rot(-43, 31, 34, e(31, 34, 13, 21, violet)) + e(34, 53, 14, 16, grape) + l(gold, 4, 34, 51, 45, 41)),
)
f(
  'magnolia',
  p(wood, 15, 97, 50, 44, 57, 49, 25, 97) +
    m(rot(-42, 33, 39, e(33, 39, 14, 24, 'ffb6c9'))) +
    e(50, 30, 14, 26, white) +
    m(rot(-55, 36, 50, e(36, 50, 12, 25, pink))),
)
f(
  'thistle',
  stem +
    s(50, 44, 28, pine, 10, 0.58) +
    d(50, 44, 20, green) +
    p(violet, 27, 36, 25, 15, 75, 15, 73, 36) +
    s(50, 20, 18, lilac, 10, 0.52),
)
f(
  'hydrangea',
  stem +
    repeat(12, (i) => rot(i * 30, 50, 37, d(50, 15, 12, [aqua, sky, lilac][i % 3]) + d(50, 15, 3, white))) +
    bud(lilac, 5, 10, 10, 9) +
    center(white, 5),
)
f(
  'cherry-blossom-branch|sakura branch',
  l(earth, 6, 6, 88, 45, 40, 89, 13) +
    l(wood, 5, 32, 56, 79, 60) +
    at(33, 38, 0.59, bud(pink, 5, 15, 16, 16) + center(white)) +
    at(74, 62, 0.65, bud('ffb6cc', 5, 16, 16, 15) + center(rose)) +
    d(78, 23, 9, pink),
)
f(
  'bamboo|bamboo stalk',
  repeat(
    3,
    (i) =>
      r(20 + i * 25, 8 + 10 * (i % 2), 13, 84, green, 5) +
      r(25 + i * 25, 10 + 10 * (i % 2), 4, 80, lime) +
      repeat(3, (j) => r(17 + i * 25, 23 + 24 * j, 19, 5, pine, 2)),
  ) +
    leaf(33, 35, 55) +
    leaf(72, 15, 60, lime),
)
f(
  'fern|fern leaf',
  l(pine, 4, 50, 11, 50, 96) +
    repeat(6, (i) => m(rot(-44, 37, 22 + 11 * i, e(37, 22 + 11 * i, 6, 14 + i, i % 2 ? green : pine)))) +
    leaf(50, 16, 0, lime, 0.8),
)
const pot = r(25, 66, 50, 30, rust, 8) + r(20, 59, 60, 12, orange, 4) + r(34, 74, 22, 5, sand, 2)
f(
  'bonsai|bonsai tree',
  t(earth, 11, 'M49 75Q66 50 37 47Q30 35 54 26') +
    l(wood, 6, 48, 56, 74, 39) +
    e(34, 20, 25, 12, pine) +
    e(64, 24, 28, 13, green) +
    e(25, 42, 23, 10, green) +
    e(76, 44, 20, 10, pine) +
    e(45, 14, 22, 9, lime) +
    p(wood, 15, 70, 85, 70, 73, 87, 27, 87) +
    r(13, 68, 74, 5, rust),
  1,
)
f(
  'aloe|aloe vera|succulent',
  m(p(green, 50, 67, 9, 27, 31, 63) + p(pine, 50, 63, 29, 6, 56, 46)) + p(lime, 42, 61, 53, 9, 62, 61) + pot,
)
f('agave', repeat(7, (i) => rot(-70 + i * 23, 50, 57, p(i % 2 ? mint : teal, 38, 57, 50, 10, 61, 57))) + pot)
f(
  'monstera|swiss cheese plant',
  t(pine, 5, 'M50 65Q30 13 23 17') +
    m(e(34, 32, 24, 28, green) + e(28, 25, 4, 10, pine) + l(lime, 3, 25, 42, 48, 20)) +
    pot,
)
f(
  'snake-plant|sansevieria',
  repeat(
    5,
    (i) =>
      r(22 + 12 * i, 7 + 8 * Math.abs(i - 2), 10, 60, i % 2 ? pine : green, 5) +
      l(lime, 2, 24 + i * 12, 27, 24 + i * 12, 57),
  ) + pot,
)
f(
  'money-tree|rubber plant',
  l(earth, 6, 50, 13, 50, 85) + m(leaf(35, 44, -52) + leaf(37, 24, -32, lime)) + pot,
)
f(
  'venus-flytrap|carnivorous plant',
  t(green, 7, 'M50 64Q27 39 51 25') +
    p(green, 13, 10, 51, 17, 86, 7, 69, 33, 33, 40) +
    p(rose, 20, 13, 50, 24, 81, 12, 60, 31, 36, 34) +
    repeat(6, (i) => p(cream, 20 + 9 * i, 15, 25 + 9 * i, 25, 29 + 9 * i, 15)) +
    leaf(64, 53, 65) +
    pot,
)
f(
  'climbing-vine|vine|ivy',
  t(pine, 5, 'M53 4Q17 31 51 49T48 95') +
    repeat(5, (i) => leaf(50 + 17 * (i % 2 ? 1 : -1), 15 + i * 17, i % 2 ? -53 : 51, i % 2 ? pine : green)),
)
for (const [name, c, a, n, k] of [
  ['basil|basil plant', green, pine, 3, 1],
  ['mint-leaf|mint leaves', mint, pine, 2, 1.22],
  ['spinach', pine, green, 4, 0.85],
  ['sage|sage leaves', '77a581', pine, 3, 0.76],
  ['cilantro|coriander', green, lime, 5, 0.71],
  ['parsley', pine, lime, 6, 0.55],
]) {
  f(
    name,
    l(pine, 4, 50, 24, 50, 94) +
      repeat(n, (i) => m(leaf(34, 24 + (55 * i) / n, -50, c, k))) +
      leaf(50, 25, 0, a, k),
  )
}
f(
  'rosemary',
  l(earth, 4, 45, 16, 53, 93) +
    repeat(8, (i) => m(l(i % 2 ? pine : green, 5, 50, 31 + i * 8, 31 + (i % 3) * 4, 11 + i * 8))),
)
f(
  'lavender-bouquet|dried flowers',
  repeat(5, (i) =>
    rot(
      -32 + i * 16,
      50,
      80,
      l(pine, 3, 50, 18, 50, 93) + repeat(4, (j) => e(50, 11 + j * 8, 7, 6, i % 2 ? violet : lilac)),
    ),
  ) + r(34, 71, 32, 8, pink, 4),
)
f(
  'cactus-flower|flowering cactus',
  r(27, 22, 46, 49, green, 20) +
    r(40, 23, 8, 46, lime, 5) +
    r(55, 23, 8, 46, pine, 5) +
    s(42, 16, 14, pink, 7, 0.66) +
    d(42, 16, 5, gold) +
    pot,
)
f(
  'prickly-pear-cactus|prickly pear',
  e(51, 67, 20, 30, green) +
    e(31, 33, 15, 24, pine) +
    e(71, 40, 15, 21, lime) +
    d(25, 12, 8, pink) +
    d(74, 20, 7, rose) +
    repeat(7, (i) => d(...polar(51 * i, 13, 52, 66), 2, white)),
)
f(
  'desert-flower|desert rose',
  m(leaf(32, 68, -45, mint)) + bud(pink, 5, 15, 21, 16) + s(50, 37, 19, white) + center(gold),
)
const trunk = p(earth, 41, 92, 47, 23, 54, 24, 58, 92) + m(l(wood, 7, 49, 73, 26, 43))
const tree = (name, canopy, where = 'forest', tier = 2) => plant(name, trunk + canopy, where, tier)
const full = (a, q, z) =>
  e(31, 40, 28, 23, a) + e(65, 42, 30, 23, q) + d(47, 24, 23, z) + e(56, 43, 26, 13, a)
const crop = (c, N = 7) => repeat(N, (i) => d(...polar((360 * i) / N, 22, 48, 37), 5, c))
tree(
  'oak|oak tree',
  full(pine, green, lime) + l(earth, 5, 50, 62, 50, 34) + m(l(earth, 4, 50, 49, 28, 39)),
  'park',
  1,
)
tree(
  'maple-tree|maple',
  s(50, 38, 43, red, 11, 0.71) + s(44, 32, 34, orange, 9, 0.69) + d(44, 29, 18, gold),
  'forest',
  1,
)
tree('apple-tree|apple orchard', full(pine, green, lime) + crop(red), 'garden', 1)
tree('orange-tree|citrus tree', full(green, pine, lime) + crop(orange, 9), 'garden')
tree('lemon-tree', full(green, pine, green) + crop(gold, 6), 'garden')
tree(
  'cherry-tree|sakura tree|flowering cherry|cherry blossom tree',
  full(rose, pink, 'ffbdcf') + crop(white, 8),
  'garden',
  1,
)
tree(
  'willow|weeping willow',
  e(50, 28, 39, 24, pine) +
    repeat(10, (i) => r(9 + 8 * i, 24, 10, 41 + 12 * Math.sin(i * 1.5), i % 2 ? green : pine, 5)),
  'lake',
  1,
)
tree(
  'birch|birch tree',
  e(50, 33, 26, 29, lime) +
    r(45, 28, 11, 64, white) +
    repeat(5, (i) => r(45 + (i % 2) * 4, 37 + i * 11, 6, 4, night)),
)
tree(
  'aspen|aspen tree',
  e(50, 35, 24, 33, gold) +
    e(42, 37, 14, 26, cream) +
    r(45, 44, 10, 48, white) +
    repeat(4, (i) => r(45 + (i % 2) * 4, 52 + i * 11, 6, 4, night)),
)
tree('cypress|cypress tree', e(50, 43, 16, 41, pine) + e(44, 43, 8, 33, green), 'village')
tree(
  'redwood|sequoia',
  p(wood, 33, 93, 47, 16, 54, 16, 66, 93) +
    repeat(4, (i) =>
      p(i % 2 ? pine : green, 50, 4 + i * 10, 23 - i * 4, 24 + i * 13, 77 + i * 4, 24 + i * 13),
    ),
)
tree(
  'fir|fir tree',
  repeat(4, (i) => p(i % 2 ? pine : green, 50, 3 + i * 13, 29 - i * 6, 30 + i * 17, 71 + i * 6, 30 + i * 17)),
)
tree(
  'spruce|spruce tree',
  repeat(4, (i) =>
    p(i % 2 ? '3b9699' : teal, 50, 2 + i * 13, 31 - i * 4, 27 + i * 17, 69 + i * 4, 27 + i * 17),
  ) + repeat(3, (i) => p(ice, 50, 3 + i * 13, 38 - i * 4, 15 + i * 18, 62 + i * 4, 15 + i * 18)),
  'snow',
)
tree(
  'acacia|acacia tree',
  e(25, 32, 23, 10, pine) +
    e(54, 21, 31, 13, green) +
    e(76, 35, 22, 12, pine) +
    l(wood, 5, 29, 47, 16, 33) +
    l(wood, 5, 68, 50, 77, 37),
  'savanna',
)
tree(
  'baobab',
  p(wood, 29, 92, 38, 59, 36, 31, 66, 32, 64, 62, 71, 92) +
    m(l(earth, 7, 44, 45, 22, 23, 13, 25) + d(24, 20, 15, green)) +
    e(52, 14, 24, 10, lime),
  'savanna',
)
tree(
  'bonsai-pine|japanese pine',
  e(68, 52, 24, 9, green) + e(34, 32, 30, 9, pine) + e(60, 21, 22, 9, green),
  'temple',
)
tree('jacaranda|purple tree', full(grape, violet, lilac), 'park')
f(
  'acorn|oak acorn',
  l(earth, 8, 52, 27, 63, 6) +
    e(50, 53, 28, 37, wood) +
    p(wood, 39, 86, 60, 86, 50, 96) +
    r(18, 18, 64, 29, earth, 13) +
    e(39, 60, 5, 11, sand),
)
f(
  'pine-cone|pinecone',
  e(50, 51, 30, 43, earth) +
    repeat(5, (i) =>
      repeat(3, (j) =>
        p(i % 2 ? wood : sand, 23 + j * 18, 19 + i * 14, 39 + j * 18, 19 + i * 14, 31 + j * 18, 36 + i * 14),
      ),
    ),
)
f(
  'pine-branch|pine needles',
  l(earth, 5, 11, 91, 86, 11) +
    repeat(6, (i) => rot(40, 50, 50, m(l(pine, 5, 50, 26 + i * 10, 32, 9 + i * 10)))),
)
f(
  'ginkgo|ginkgo leaf',
  l(wood, 5, 50, 49, 50, 95) +
    b(gold, 'M50 68L3 22Q20 4 43 6L50 32L57 6Q80 4 97 22Z') +
    m(l(orange, 3, 50, 62, 23, 24)),
)
f(
  'autumn-leaf|fall leaf',
  s(50, 42, 44, orange, 9, 0.67) + l(wood, 5, 50, 30, 50, 94) + m(l(rust, 3, 50, 54, 23, 32)),
)
const cap = (name, c, shade, deco) =>
  plant(
    name,
    r(36, 38, 28, 55, cream, 12) +
      r(48, 38, 15, 55, sand, 8) +
      b(c, 'M5 55Q9 7 49 7Q92 7 95 55Q46 65 5 55') +
      e(50, 55, 44, 7, shade) +
      deco,
    'forest',
  )
cap(
  'magic-mushroom|glowing mushroom|fairy mushroom',
  violet,
  grape,
  d(46, 22, 11, lilac) + d(23, 38, 6, white) + d(73, 33, 7, mint) + s(84, 14, 12, gold, 4),
)
cap('shiitake|shiitake mushroom', wood, earth, s(50, 31, 21, cream, 4, 0.19))
cap('porcini|bolete', rust, wood, e(34, 26, 12, 7, sand))
cap(
  'morel|morel mushroom',
  sand,
  earth,
  repeat(4, (i) => repeat(2, (j) => e(29 + i * 14, 22 + j * 14, 5, 7, wood))),
)
f(
  'chanterelle',
  b(orange, 'M41 93L33 55L4 28L94 22L58 59L55 95') + e(50, 25, 46, 14, gold) + m(l(cream, 4, 44, 72, 30, 40)),
)
f(
  'mushroom-cluster|forest mushrooms',
  repeat(3, (i) =>
    rot(
      i * 26 - 26,
      50,
      89,
      r(44, 30 + i * 10, 12, 62 - i * 10, cream, 4) +
        e(50, 28 + i * 10, 22, 15, [red, wood, orange][i]) +
        d(45, 20 + i * 10, 4, white),
    ),
  ),
)
