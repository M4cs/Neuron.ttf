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

// Adventuring gear, protagonists, mythic creatures.
const loot = (term, x, rank = 2, where = 'castle') => add(term, x, 'Objects', where, rank)
const hero = (term, x, rank = 2, where = 'castle') => add(term, x, 'People & Body', where, rank)
const monster = (term, x, where = 'cave', rank = 2) => add(term, x, 'Animals & Nature', where, rank)
const diagonal = (x, angle = 40) => rot(angle, 50, 50, x)
const haft = (c = wood) => r(45, 10, 10, 85, c, 5) + r(45, 13, 4, 70, sand, 2) + r(41, 82, 18, 10, earth, 3)
const hilt =
  r(44, 66, 12, 30, earth, 4) + r(23, 58, 54, 11, gold, 4) + ng(50, 64, 10, red, 4) + d(50, 92, 7, gold)
const axeHead = m(p(chrome, 7, 5, 49, 20, 49, 38, 7, 55, 16, 30) + p(ice, 7, 5, 23, 29, 7, 55, 13, 28))
loot(
  'battle-axe|war axe|battleaxe|double axe',
  diagonal(haft() + axeHead + r(42, 10, 16, 48, night, 6) + ng(50, 28, 9, gold, 4), 28),
  1,
)
loot(
  'warhammer|war hammer|maul',
  diagonal(
    haft() +
      r(12, 10, 76, 30, steel, 4) +
      m(r(10, 5, 18, 40, chrome, 3)) +
      r(36, 7, 28, 37, night) +
      ng(50, 25, 13, gold, 4),
    30,
  ),
)
loot(
  'mace|morning star|spiked club',
  diagonal(
    haft() +
      s(50, 26, 28, chrome, 10, 0.66) +
      d(50, 26, 18, night) +
      s(50, 26, 15, steel, 6) +
      d(50, 26, 5, ice),
  ),
)
loot(
  'spear|lance|javelin',
  diagonal(
    haft() +
      p(ice, 50, 1, 66, 29, 51, 42, 34, 29) +
      p(steel, 50, 1, 66, 29, 50, 43) +
      r(39, 36, 21, 7, rust) +
      p(red, 51, 36, 83, 40, 90, 55, 52, 46),
  ),
)
loot(
  'trident|ocean trident',
  diagonal(
    haft(gold) +
      t(gold, 8, 'M22 21Q22 77 50 56Q78 77 78 21') +
      repeat(3, (i) => p(orange, 14 + i * 28, 28, 22 + i * 28, 4, 30 + i * 28, 28)),
    -26,
  ),
)
loot(
  'halberd|polearm',
  diagonal(
    haft() +
      p(chrome, 50, 2, 66, 28, 91, 17, 74, 44, 41, 54, 20, 19, 37, 25) +
      p(ice, 18, 19, 40, 35, 42, 54) +
      r(40, 45, 21, 9, earth),
  ),
)
loot(
  'katana|samurai sword|ninja sword',
  diagonal(
    b(ice, 'M45 69Q32 26 50 2Q43 34 57 69') +
      l(steel, 4, 43, 37, 48, 67) +
      r(32, 64, 36, 8, gold, 4) +
      r(44, 71, 12, 26, ink, 3) +
      repeat(3, (i) => l(red, 3, 45, 74 + i * 7, 55, 79 + i * 7)),
  ),
  1,
)
loot(
  'scimitar|saber|curved sword',
  diagonal(b(ice, 'M45 65Q13 33 62 2Q44 29 63 58') + p(chrome, 57, 6, 46, 43, 56, 55, 49, 63, 37, 38) + hilt),
)
loot(
  'rapier|fencing sword',
  diagonal(
    p(ice, 50, 2, 55, 70, 44, 70) +
      e(50, 65, 21, 10, gold) +
      t(gold, 4, 'M66 63Q80 100 49 90') +
      r(45, 67, 10, 26, earth, 3),
  ),
)
loot(
  'flaming-sword|fire sword',
  diagonal(b(orange, 'M39 70L27 29L40 37L55 2L62 32L75 20L60 67Z') + p(gold, 40, 63, 49, 19, 60, 63) + hilt),
)
loot(
  'ice-sword|crystal sword',
  diagonal(
    p(aqua, 49, 2, 65, 24, 59, 66, 39, 66, 32, 24) +
      p(ice, 49, 2, 50, 59, 33, 24) +
      hilt +
      ng(50, 64, 8, sea, 4) +
      s(64, 28, 14, white, 4),
  ),
)
loot(
  'magic-staff|wizard staff|staff|sorcerer staff',
  diagonal(
    haft() +
      t(wood, 7, 'M50 53Q6 23 34 11M51 53Q98 12 58 9') +
      ng(50, 24, 16, lilac) +
      ng(50, 24, 11, violet) +
      s(47, 19, 7, white, 4),
    21,
  ),
  1,
)
loot(
  'scepter|sceptre|royal staff',
  diagonal(
    haft(gold) +
      p(gold, 19, 17, 50, 34, 81, 17, 60, 49, 40, 49) +
      ng(50, 19, 17, red, 4) +
      s(42, 15, 11, white, 4),
    28,
  ),
)
loot(
  'scythe|reaper scythe',
  rot(
    10,
    50,
    50,
    r(18, 4, 9, 92, wood, 4) +
      b(chrome, 'M11 12Q66 0 93 57Q66 30 12 34Z') +
      t(white, 4, 'M20 30Q64 25 88 50') +
      r(16, 11, 15, 24, earth),
  ),
)
loot(
  'sling-shot|slingshot',
  t(wood, 12, 'M21 13Q23 58 50 55Q77 58 79 13M50 54V91') +
    l(gold, 7, 21, 18, 49, 33, 78, 18) +
    d(50, 31, 10, night),
)
loot(
  'crossbow',
  diagonal(
    haft() +
      t(earth, 8, 'M9 46Q50 -4 92 46') +
      l(chrome, 4, 8, 44, 50, 67, 92, 44) +
      p(ice, 39, 18, 50, 1, 61, 18) +
      r(45, 20, 10, 52, rust),
  ),
)
loot(
  'quiver|quiver of arrows',
  diagonal(
    repeat(3, (i) =>
      rot(
        -18 + i * 18,
        50,
        60,
        r(47, 7, 7, 61, sand) + p(i % 2 ? red : orange, 42, 4, 50, 11, 58, 4, 58, 23, 42, 23),
      ),
    ) +
      r(30, 36, 40, 58, wood, 8) +
      r(26, 33, 48, 10, rust) +
      r(34, 49, 32, 12, earth),
    15,
  ),
)
loot(
  'ninja-star|throwing star|shuriken',
  s(50, 50, 48, steel, 6, 0.46) + s(50, 50, 39, chrome, 6, 0.43) + d(50, 50, 13, ink) + d(50, 50, 6, ice),
)
loot(
  'knight-shield|royal shield|crest',
  p(gold, 9, 16, 50, 4, 91, 16, 84, 63, 50, 97, 16, 63) +
    p(rose, 18, 23, 50, 12, 82, 23, 77, 58, 50, 84, 23, 58) +
    p(wine, 50, 12, 82, 23, 77, 58, 50, 84) +
    s(50, 43, 25, gold) +
    s(50, 43, 15, cream),
  1,
)
loot(
  'wooden-shield|round shield|buckler',
  d(50, 50, 46, steel) +
    d(50, 50, 38, wood) +
    repeat(3, (i) => r(27 + i * 21, 19, 4, 62, earth)) +
    d(50, 50, 16, chrome) +
    repeat(8, (i) => d(...polar(45 * i, 42), 3, white)),
)
loot(
  'breastplate|chest armor|chestplate',
  p(steel, 4, 30, 20, 9, 37, 9, 51, 26, 64, 9, 81, 9, 96, 30, 83, 47, 78, 92, 23, 92, 16, 47) +
    m(e(28, 39, 18, 17, chrome) + l(ice, 6, 15, 31, 27, 19)) +
    r(24, 61, 52, 9, night) +
    r(24, 76, 52, 9, night) +
    ng(50, 46, 15, gold, 4),
)
loot(
  'gauntlet|armored glove',
  diagonal(
    r(20, 27, 58, 44, steel, 9) +
      repeat(4, (i) => r(20 + 15 * i, 11 - 3 * (i % 2), 13, 33, chrome, 5)) +
      r(57, 34, 29, 17, chrome, 8) +
      r(25, 63, 44, 27, night) +
      r(18, 62, 59, 12, gold, 2) +
      ng(49, 51, 13, aqua, 4),
    -14,
  ),
)
loot(
  'chainmail|chain mail',
  p(steel, 5, 40, 19, 12, 80, 12, 95, 40, 78, 50, 73, 88, 26, 88, 22, 50) +
    e(50, 12, 15, 14, night) +
    repeat(4, (i) =>
      repeat(4, (j) => d(33 + i * 11, 35 + j * 14, 6, chrome) + d(33 + i * 11, 35 + j * 14, 3, night)),
    ),
)
loot(
  'cloak|cape|magic cape',
  p(grape, 36, 18, 65, 18, 95, 92, 57, 82, 47, 93, 5, 91) +
    p(violet, 43, 17, 65, 14, 81, 89, 56, 70, 29, 90) +
    ng(50, 19, 17, gold, 4) +
    d(50, 19, 7, rose),
)
loot(
  'tiara|diadem|princess crown',
  p(gold, 4, 33, 25, 46, 34, 21, 45, 36, 50, 6, 55, 36, 66, 21, 75, 46, 96, 33, 84, 80, 16, 80) +
    m(d(25, 60, 9, aqua)) +
    ng(50, 48, 19, pink, 4) +
    r(13, 75, 74, 9, orange, 4),
)
loot(
  'amulet|pendant|talisman',
  t(gold, 6, 'M13 8Q50 85 87 8') +
    d(50, 48, 8, orange) +
    ng(50, 68, 29, gold) +
    ng(50, 68, 21, teal) +
    s(50, 68, 16, mint, 6) +
    d(46, 62, 5, white),
)
loot(
  'crystal-cluster|crystals|magic crystal|amethyst',
  repeat(3, (i) =>
    rot(
      -36 + i * 36,
      50,
      84,
      p([aqua, violet, lilac][i], 36, 81, 36, 36, 50, 7, 64, 36, 64, 81) + p(ice, 50, 7, 50, 70, 36, 36),
    ),
  ) + s(71, 45, 12, white, 4),
  1,
  'cave',
)
loot(
  'ruby|red gem',
  p(wine, 4, 36, 25, 10, 74, 10, 96, 36, 50, 91) +
    p(red, 5, 36, 25, 10, 74, 10, 95, 36) +
    p(rose, 30, 36, 50, 91, 70, 36) +
    p(pink, 31, 34, 50, 11, 69, 34) +
    s(30, 22, 14, white, 4),
)
loot(
  'emerald|green gem',
  ng(50, 50, 48, pine, 8, 22.5) +
    ng(50, 50, 38, green, 8, 22.5) +
    ng(50, 50, 27, mint, 8, 22.5) +
    p(teal, 6, 31, 50, 65, 94, 31, 94, 67, 50, 94, 6, 67) +
    s(27, 25, 12, white, 4),
)
loot(
  'sapphire|blue gem',
  ng(50, 50, 48, sea, 6, -90) +
    ng(50, 46, 32, sky, 6, -90) +
    p(aqua, 50, 2, 61, 31, 91, 26, 64, 51, 25, 38) +
    s(32, 31, 17, white, 4),
)
loot(
  'opal',
  e(50, 50, 35, 45, lilac) +
    e(48, 47, 30, 41, ice) +
    p(aqua, 22, 40, 52, 20, 79, 52, 44, 84) +
    p(pink, 22, 62, 28, 38, 56, 79) +
    s(32, 26, 13, white, 4),
)
loot(
  'diamond-ring|engagement ring',
  d(50, 60, 35, gold) +
    d(50, 60, 24, cream) +
    d(50, 60, 18, ice) +
    p(aqua, 27, 16, 36, 4, 64, 4, 73, 16, 50, 39) +
    p(white, 27, 16, 50, 4, 50, 39) +
    s(63, 17, 13, white, 4),
)
loot(
  'gold-bars|bullion|gold ingot',
  repeat(3, (i) =>
    at(
      28 + (i % 2) * 43 + (i === 2 ? 21 : 0),
      67 - Math.floor(i / 2) * 28,
      0.48,
      p(orange, 5, 78, 19, 25, 81, 25, 95, 78) + r(20, 22, 60, 32, gold, 4) + r(27, 26, 47, 6, white),
    ),
  ),
)
loot(
  'coin-stack|stack of coins|gold coins',
  repeat(4, (i) => e(40, 78 - i * 14, 33, 13, orange) + e(40, 73 - i * 14, 32, 10, gold)) +
    d(69, 65, 26, rust) +
    d(69, 65, 22, gold) +
    s(69, 65, 15, white),
)
loot(
  'treasure-map|pirate map|old map',
  p(sand, 6, 16, 40, 6, 64, 14, 93, 8, 88, 84, 53, 94, 27, 84, 5, 90) +
    e(40, 45, 24, 17, green) +
    e(69, 65, 17, 13, pine) +
    repeat(5, (i) => d(24 + i * 11, 38 + i * 5, 3, earth)) +
    l(red, 6, 60, 56, 80, 75) +
    l(red, 6, 80, 56, 60, 75),
)
loot(
  'magic-lamp|genie lamp|oil lamp',
  b(gold, 'M5 27Q50 44 78 40Q72 77 42 77Q22 74 19 46Z') +
    t(orange, 6, 'M75 44Q98 32 91 56L71 65') +
    e(50, 37, 24, 7, orange) +
    d(50, 30, 7, gold) +
    r(29, 74, 42, 7, rust, 4) +
    s(13, 13, 10, aqua, 4),
)
loot(
  'torch|flaming torch|fire torch',
  r(43, 41, 14, 54, wood, 3) +
    p(earth, 32, 36, 68, 36, 61, 60, 39, 60) +
    r(31, 48, 38, 8, steel) +
    b(orange, 'M29 49Q18 23 39 9L41 28L55 2Q87 37 70 49Z') +
    p(gold, 36, 49, 52, 21, 66, 49),
  1,
  'cave',
)
loot(
  'cauldron|witch cauldron',
  m(l(night, 8, 31, 76, 23, 92)) +
    e(50, 60, 43, 27, night) +
    r(16, 34, 68, 21, ink, 7) +
    e(50, 34, 40, 10, steel) +
    e(50, 34, 34, 7, lime) +
    d(29, 21, 8, green) +
    d(64, 9, 7, mint) +
    d(51, 26, 6, lime),
  1,
  'graveyard',
)
loot(
  'magic-mirror|enchanted mirror',
  e(50, 50, 36, 47, wood) +
    e(50, 50, 32, 43, gold) +
    e(50, 50, 26, 38, sky) +
    p(ice, 26, 41, 49, 13, 73, 38, 34, 73) +
    s(66, 59, 12, white, 4) +
    ng(50, 10, 9, red, 4),
)
loot(
  'dragon-scale|dragon scales',
  repeat(3, (i) =>
    repeat(3, (j) =>
      p(
        [teal, mint, pine][(i + j) % 3],
        8 + i * 27,
        8 + j * 22,
        34 + i * 27,
        8 + j * 22,
        34 + i * 27,
        27 + j * 22,
        21 + i * 27,
        47 + j * 22,
        8 + i * 27,
        27 + j * 22,
      ),
    ),
  ),
)
loot(
  'magic-portal|portal|wormhole portal',
  e(50, 50, 39, 47, grape) +
    e(50, 50, 33, 42, violet) +
    e(50, 50, 26, 35, lilac) +
    e(50, 50, 18, 25, aqua) +
    e(50, 50, 12, 20, ink) +
    repeat(8, (i) => s(...polar(i * 45, 33), 7, white, 4)),
  1,
  'space',
)
loot(
  'magic-orb|orb|energy ball',
  d(50, 50, 42, grape) +
    d(50, 50, 34, violet) +
    d(50, 50, 24, sky) +
    s(50, 50, 29, ice, 6, 0.49) +
    d(36, 27, 8, white),
)
loot(
  'lightning-bolt|bolt of lightning|thunderbolt',
  p(orange, 50, 2, 86, 3, 58, 36, 83, 36, 26, 98, 38, 60, 9, 60) +
    p(gold, 45, 5, 72, 5, 42, 44, 66, 44, 34, 81, 43, 53, 16, 53),
  2,
  'sky',
)
const shoulders = (c) => b(c, 'M8 96Q10 73 43 70L57 70Q90 73 92 96')
const head = (hair, skin = sand) =>
  shoulders(hair) +
  e(50, 42, 34, 36, hair) +
  e(50, 49, 28, 28, skin) +
  pair(39, 48, 4) +
  t(earth, 3, 'M44 60Q50 65 56 60')
const beard = (c) => b(c, 'M20 49Q50 76 80 49Q79 80 50 96Q21 80 20 49')
const crown = p(gold, 17, 30, 10, 6, 36, 19, 50, 1, 64, 19, 90, 6, 83, 30) + ng(50, 18, 9, red, 4)
hero('king|monarch|emperor', head(earth) + beard(wood) + crown, 1)
hero('queen|empress', head(gold, cream) + m(e(20, 52, 10, 36, gold) + d(24, 61, 6, rose)) + crown, 1)
hero(
  'pirate|buccaneer|corsair',
  head(earth) +
    beard(earth) +
    p(ink, 16, 32, 1, 9, 31, 14, 50, 3, 69, 14, 99, 9, 84, 32) +
    d(50, 16, 9, white) +
    m(d(46, 15, 3, night)) +
    l(ink, 4, 76, 32, 39, 47) +
    d(39, 47, 9, ink) +
    d(79, 62, 5, gold),
  1,
  'ocean',
)
hero(
  'samurai|samurai warrior',
  head(night) +
    p(red, 7, 67, 20, 25, 38, 9, 65, 9, 80, 25, 93, 67, 72, 53, 64, 35, 31, 35, 26, 57) +
    m(p(gold, 10, 5, 47, 23, 50, 40, 25, 32)) +
    d(50, 29, 10, gold) +
    r(29, 55, 42, 18, wine, 4),
  1,
  'temple',
)
hero(
  'viking|norse warrior',
  head(orange) +
    beard(rust) +
    m(b(cream, 'M27 39Q-3 38 9 5Q14 23 29 20Z')) +
    b(steel, 'M14 38Q19 3 50 7Q88 7 86 38Z') +
    r(13, 31, 74, 9, gold) +
    r(46, 7, 8, 38, chrome),
  1,
)
hero(
  'warrior|fighter',
  head(earth) + m(l(rose, 6, 23, 47, 34, 59)) + r(18, 26, 64, 12, red, 4) + ng(50, 32, 8, gold),
)
hero(
  'cowboy|rancher',
  head(wood) +
    r(21, 6, 58, 33, earth, 10) +
    e(50, 32, 48, 10, wood) +
    r(21, 20, 58, 8, sand) +
    s(50, 24, 10, gold) +
    p(red, 21, 75, 79, 75, 50, 99),
  1,
  'canyon',
)
hero(
  'sheriff',
  head(steel) +
    r(21, 8, 58, 26, sand, 9) +
    r(6, 25, 88, 10, wood, 4) +
    s(50, 18, 14, gold, 6) +
    m(r(25, 39, 23, 17, ink, 5)) +
    r(30, 57, 40, 8, earth, 5),
  2,
  'canyon',
)
hero(
  'pharaoh|egyptian king',
  p(gold, 9, 95, 17, 13, 81, 13, 91, 95) +
    repeat(5, (i) => r(16, 24 + i * 15, 68, 6, sea)) +
    e(50, 50, 25, 32, sand) +
    pair(39, 44, 5) +
    r(24, 13, 52, 18, sea) +
    d(50, 15, 9, gold) +
    r(44, 72, 12, 25, sea),
  1,
  'pyramids',
)
hero(
  'mummy|egyptian mummy',
  head(cream) +
    r(17, 36, 66, 18, night, 7) +
    pair(36, 45, 6, gold) +
    repeat(3, (i) => rot(-12 + i * 10, 50, 55, r(18, 53 + i * 11, 64, 9, white, 3))) +
    l(white, 8, 26, 17, 76, 31),
  2,
  'pyramids',
)
hero(
  'necromancer|dark wizard',
  shoulders(grape) +
    e(50, 47, 39, 44, violet) +
    e(50, 49, 27, 30, ink) +
    m(p(mint, 24, 43, 47, 48, 36, 55)) +
    ng(50, 20, 11, lilac, 4) +
    ng(50, 84, 10, mint, 4),
  1,
  'graveyard',
)
hero(
  'grim-reaper|reaper',
  shoulders(ink) +
    e(50, 47, 39, 44, night) +
    d(50, 48, 28, white) +
    m(d(38, 44, 9, ink)) +
    r(34, 62, 32, 11, chrome) +
    repeat(4, (i) => r(36 + i * 8, 62, 4, 9, white)),
  2,
  'graveyard',
)
hero(
  'druid|forest mage',
  head(pine) +
    beard(green) +
    repeat(6, (i) => ng(...polar(200 + i * 28, 30, 50, 45), 12, i % 2 ? lime : pine, 4, -75)) +
    ng(50, 28, 8, gold),
  1,
  'forest',
)
hero(
  'fairy-princess|fairy queen',
  m(rot(-30, 20, 50, e(20, 50, 17, 34, aqua))) +
    at(50, 51, 0.76, head(pink, cream) + crown) +
    s(16, 25, 12, white, 4),
  2,
  'garden',
)
hero(
  'mermaid|mermaid princess',
  head(red, cream) + m(e(19, 53, 9, 39, red)) + s(71, 26, 13, orange) + m(e(36, 86, 15, 10, mint)),
  2,
  'underwater',
)
hero(
  'archer|ranger',
  head(pine) +
    p(green, 5, 37, 43, 4, 91, 34) +
    p(red, 53, 24, 77, 3, 71, 25) +
    r(12, 29, 76, 8, lime, 2) +
    l(wood, 5, 24, 85, 76, 80),
)
hero(
  'bard|troubadour',
  head(earth) +
    p(grape, 5, 36, 29, 12, 85, 4, 95, 35) +
    r(11, 27, 79, 10, lilac) +
    p(gold, 67, 30, 79, 5, 91, 12) +
    m(e(39, 59, 12, 4, wood)),
  2,
  'stage',
)
hero(
  'monk',
  head(sand) +
    d(50, 28, 4, red) +
    m(l(earth, 4, 30, 45, 45, 45)) +
    p(orange, 9, 97, 26, 73, 53, 89, 74, 75, 92, 97) +
    m(d(34, 83, 6, earth)),
  2,
  'temple',
)
hero(
  'soldier|army soldier|army man',
  head(pine) +
    b(green, 'M13 35Q13 2 50 5Q86 2 87 35') +
    r(8, 29, 84, 10, pine, 4) +
    s(50, 23, 11, gold) +
    m(l(pine, 4, 26, 59, 37, 64)),
  2,
  'forest',
)
hero(
  'cyborg|half robot',
  head(night) +
    p(steel, 50, 11, 80, 25, 80, 64, 50, 78) +
    d(62, 45, 11, ink) +
    d(62, 45, 6, red) +
    l(aqua, 4, 55, 19, 55, 32, 67, 32),
  1,
  'lab',
)
hero(
  'caveman|cave man',
  head(earth) +
    beard(earth) +
    repeat(5, (i) => d(24 + i * 13, 22 - (i % 2) * 8, 12, earth)) +
    l(white, 8, 32, 18, 63, 9) +
    m(d(31, 14, 7, white)),
  2,
  'cave',
)
const fang = m(p(white, 31, 66, 40, 66, 36, 79))
const ears = (c) => m(p(c, 25, 33, 3, 11, 11, 50, 27, 66))
const angry = m(p(ink, 20, 32, 47, 48, 28, 47) + d(34, 48, 5, gold))
const beast = (c) => e(50, 54, 36, 37, c) + angry + r(30, 63, 40, 13, ink, 6) + fang
monster(
  'orc|orc warrior',
  ears(pine) + beast(green) + m(p(white, 29, 74, 30, 56, 40, 69)) + l(pine, 5, 50, 45, 50, 55),
  'castle',
  1,
)
monster(
  'yeti|abominable snowman',
  s(50, 51, 49, white, 13, 0.75) +
    e(50, 55, 30, 28, sky) +
    pair(38, 47, 5) +
    r(32, 61, 36, 12, sea, 4) +
    fang,
  'snow',
  1,
)
monster('bigfoot|sasquatch', s(50, 51, 49, earth, 13, 0.75) + beast(wood) + e(50, 55, 10, 7, earth), 'forest')
monster(
  'cyclops|one eyed monster',
  e(50, 53, 38, 39, violet) +
    m(p(lilac, 22, 35, 11, 4, 38, 21)) +
    d(50, 40, 22, white) +
    d(50, 40, 15, orange) +
    eye(50, 40, 8) +
    r(30, 67, 39, 9, grape, 4) +
    fang,
  'cave',
  1,
)
monster('imp|little devil', ears(wine) + beast(red) + m(p(night, 34, 27, 24, 3, 14, 25)), 'volcano')
monster(
  'minotaur|bull monster',
  m(b(white, 'M37 32Q-3 46 8 4Q16 26 35 13')) +
    beast(earth) +
    e(50, 67, 24, 18, sand) +
    m(d(42, 63, 5, earth)) +
    d(50, 80, 10, gold) +
    d(50, 80, 6, sand),
  'ruins',
  1,
)
monster(
  'werewolf|lycanthrope',
  ears(steel) +
    beast(night) +
    m(p(steel, 8, 31, 40, 50, 14, 67)) +
    p(chrome, 26, 60, 50, 51, 74, 60, 50, 81) +
    e(50, 61, 10, 6, ink) +
    fang,
  'forest',
  1,
)
monster(
  'gargoyle',
  ears(steel) + beast(steel) + m(p(chrome, 19, 41, 31, 3, 41, 22) + l(night, 6, 18, 27, 39, 44)),
  'castle',
)
monster(
  'kraken|sea monster',
  repeat(5, (i) => t(grape, 10, 'M' + (20 + 15 * i) + ' 45q-15 17 0 29t-8 16')) +
    e(50, 34, 32, 30, violet) +
    m(p(gold, 24, 33, 45, 39, 30, 45) + d(33, 38, 3, ink)),
  'ocean',
  1,
)
monster(
  'hydra|three headed dragon',
  repeat(3, (i) =>
    rot(
      -30 + i * 30,
      50,
      85,
      t(pine, 14, 'M50 90Q29 64 50 24') +
        e(50, 23, 16, 13, green) +
        p(lime, 60, 16, 73, 2, 65, 24) +
        eye(43, 20, 4) +
        p(white, 42, 32, 48, 32, 45, 40),
    ),
  ),
  'lake',
  1,
)
monster(
  'mushroom-monster|walking mushroom',
  m(e(33, 83, 14, 11, wood)) +
    r(22, 38, 56, 46, cream, 18) +
    b(red, 'M5 49Q13 2 50 4Q90 3 95 49Z') +
    d(42, 19, 10, white) +
    d(68, 35, 7, white) +
    pair(36, 61, 5) +
    l(earth, 3, 42, 72, 57, 72),
  'forest',
)
monster(
  'stone-golem|golem',
  m(ng(17, 62, 15, night) + ng(17, 36, 14, chrome)) +
    ng(50, 51, 35, steel) +
    r(27, 7, 46, 30, chrome, 8) +
    r(31, 18, 38, 12, night) +
    m(d(40, 24, 4, aqua) + r(29, 72, 16, 22, night, 4)) +
    ng(50, 53, 12, mint, 4),
)
monster(
  'sea-serpent|leviathan',
  t(teal, 16, 'M9 68Q25 38 43 68Q64 89 77 26') +
    e(66, 25, 23, 13, green) +
    p(lime, 75, 13, 93, 6, 84, 26) +
    eye(59, 21, 5) +
    p(cream, 45, 31, 53, 30, 53, 42) +
    l(aqua, 6, 4, 80, 96, 80),
  'ocean',
)
monster(
  'centaur',
  e(56, 57, 33, 19, wood) +
    m(r(28, 67, 8, 28, earth) + r(40, 67, 7, 27, wood)) +
    r(24, 25, 21, 34, sand, 6) +
    d(34, 17, 12, earth) +
    d(30, 20, 9, sand) +
    eye(27, 18, 3) +
    p(earth, 84, 44, 98, 74, 84, 60),
  'meadow',
)
monster(
  'pegasus|winged horse',
  e(51, 59, 29, 16, white) +
    m(l(white, 7, 30, 59, 19, 80) + l(chrome, 6, 41, 65, 35, 88)) +
    l(white, 16, 35, 56, 26, 28) +
    e(20, 28, 16, 10, white) +
    eye(20, 27, 4) +
    p(lilac, 44, 55, 64, 4, 68, 23, 94, 12, 70, 53) +
    t(violet, 7, 'M75 54Q93 47 94 69'),
  'sky',
  1,
)
monster(
  'griffin|gryphon',
  e(51, 56, 30, 17, sand) +
    m(r(31, 62, 8, 25, wood)) +
    d(28, 32, 17, white) +
    p(orange, 19, 27, 3, 34, 17, 43) +
    eye(23, 26, 5) +
    p(earth, 43, 58, 50, 11, 62, 25, 95, 3, 82, 37, 70, 51) +
    l(wood, 5, 68, 60, 95, 74),
  'mountains',
)
monster(
  'cerberus|three headed dog',
  repeat(3, (i) => at(19 + 31 * i, 32 + Math.abs(i - 1) * 21, 0.41, ears(wine) + beast(night))) +
    e(50, 70, 26, 16, night) +
    m(r(32, 70, 12, 24, wine, 4)),
  'volcano',
)
monster(
  'gorgon|medusa',
  repeat(7, (i) => rot(i * 36 - 108, 50, 55, t(pine, 8, 'M50 56Q31 40 49 13') + e(50, 11, 10, 5, green))) +
    e(50, 57, 26, 28, mint) +
    pair(39, 52, 5) +
    e(50, 70, 8, 4, rose),
  'ruins',
)
