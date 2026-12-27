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

// Transport, monuments and architecture.
const travel = (term, obj, scene = 'road', rank = 2, h = 0) =>
  add(term, obj, 'Travel & Places', scene, rank, h)
const car = (term, obj, rank = 2) => travel(term, obj, 'road', rank)
const tires = (n = 11, y = 68, x = 24) => m(wheel(x, y, n))
const low = (c, a) =>
  r(3, 48, 94, 20, c, 8) + r(8, 60, 84, 8, a, 3) + r(6, 52, 10, 7, red, 2) + r(84, 51, 12, 6, white, 2)
const cabin = (x, y, w, c = sea) => p(c, x, y, x + w * 0.62, y, x + w, 48, x - 9, 48)
const sports = (c, a, roof) =>
  low(c, a) + roof + p(c, 64, 43, 92, 49, 19, 54, 12, 45) + p(a, 25, 62, 72, 55, 61, 62) + tires(12)
car(
  'sports-car|supercar|fast car|sports coupe',
  sports(
    red,
    wine,
    cabin(32, 31, 41) + p(ice, 51, 33, 57, 33, 72, 46, 54, 46) + l(red, 4, 22, 45, 31, 30, 54, 30, 72, 45),
  ),
  1,
)
car(
  'roadster|speedster',
  sports(sky, sea, r(24, 34, 10, 16, ink, 4) + r(43, 33, 10, 16, ink, 4) + l(aqua, 5, 61, 32, 74, 47)),
  1,
)
car(
  'muscle-car|muscle coupe',
  low(orange, rust) +
    cabin(30, 29, 47, night) +
    l(orange, 5, 16, 46, 29, 28, 60, 28, 74, 45) +
    r(76, 39, 14, 8, steel, 2) +
    p(ink, 7, 47, 69, 53, 47, 57, 8, 53) +
    tires(12),
)
car(
  'hatchback',
  low(green, pine) + r(8, 27, 50, 29, green, 6) + cabin(19, 31, 54, ice) + r(38, 30, 6, 23, pine) + tires(),
)
car(
  'station-wagon|estate car',
  low(teal, pine) +
    r(7, 25, 56, 27, teal, 3) +
    cabin(20, 29, 55, ice) +
    repeat(2, (i) => r(29 + 17 * i, 28, 5, 24, pine)) +
    r(13, 20, 44, 5, night, 2) +
    tires(),
)
car(
  'sedan|saloon car',
  low(steel, night) +
    cabin(31, 27, 47, ice) +
    l(steel, 5, 16, 46, 29, 26, 55, 26, 74, 46) +
    r(42, 26, 5, 21, night) +
    r(7, 51, 83, 4, chrome) +
    tires(),
)
car(
  'classic-car|vintage car|antique car',
  r(6, 45, 84, 24, wine, 6) +
    r(18, 18, 42, 40, night, 6) +
    r(23, 25, 32, 24, cream, 3) +
    r(35, 25, 4, 28, night) +
    r(79, 42, 11, 22, chrome, 2) +
    d(89, 50, 6, gold) +
    tires(14),
)
car(
  'limousine|limo',
  r(2, 47, 96, 15, ink, 4) +
    p(night, 7, 47, 18, 33, 72, 33, 87, 49) +
    repeat(5, (i) => r(17 + 12 * i, 36, 10, 11, chrome, 2)) +
    r(3, 57, 94, 4, steel) +
    tires(8, 61, 14),
)
car(
  'electric-car|ev|electric vehicle',
  sports(white, aqua, cabin(35, 28, 44, night) + r(14, 37, 15, 8, chrome)) +
    p(lime, 40, 20, 51, 1, 60, 1, 55, 11, 64, 11, 48, 27, 51, 19),
)
car(
  'rally-car|rally',
  low(gold, rust) +
    cabin(31, 25, 48) +
    r(4, 33, 16, 15, night, 3) +
    d(49, 56, 10, white) +
    r(45, 48, 5, 15, ink) +
    tires(13),
)
car(
  'offroad-truck|offroad|jeep|four wheel drive',
  r(10, 43, 84, 25, pine, 5) +
    r(12, 21, 52, 29, green, 5) +
    r(19, 27, 39, 17, ice) +
    r(36, 27, 5, 19, pine) +
    r(3, 37, 12, 28, ink, 4) +
    r(80, 45, 13, 11, gold) +
    tires(15),
  1,
)
car(
  'monster-truck|monster pickup',
  r(5, 34, 90, 25, orange, 4) +
    r(38, 14, 35, 29, orange, 5) +
    r(44, 18, 22, 16, ice, 2) +
    l(ink, 7, 26, 75, 67, 55) +
    l(night, 7, 34, 55, 73, 75) +
    tires(22, 72, 25),
  1,
)
car(
  'go-kart|kart|gokart',
  r(8, 56, 84, 12, red, 4) +
    p(rose, 25, 60, 77, 59, 69, 45) +
    l(steel, 5, 24, 30, 34, 55) +
    l(ink, 6, 55, 43, 66, 31) +
    d(44, 28, 13, gold) +
    r(44, 24, 15, 7, ink) +
    r(34, 39, 19, 20, sky, 4) +
    tires(10),
)
const van = (c, a) =>
  r(5, 22, 90, 50, c, 10) + r(5, 43, 90, 27, a, 5) + r(63, 27, 27, 17, ice, 3) + r(4, 64, 94, 6, steel, 3)
car(
  'van|cargo van|panel van',
  van(white, chrome) + r(15, 30, 31, 9, steel, 3) + r(55, 44, 4, 20, night) + tires(),
)
car(
  'camper-van|campervan|camper|hippie van',
  van(cream, sky) +
    r(12, 29, 43, 15, sea, 2) +
    r(32, 29, 4, 15, white) +
    r(14, 13, 53, 9, wood, 4) +
    s(65, 54, 9, white) +
    tires(),
  1,
)
car(
  'motorhome|rv|recreational vehicle',
  r(4, 13, 88, 28, chrome, 5) +
    van(white, ice) +
    r(11, 30, 31, 17, steel, 2) +
    r(45, 27, 13, 36, chrome, 2) +
    r(10, 52, 79, 6, red) +
    tires(),
)
car(
  'caravan|travel trailer',
  r(4, 20, 76, 54, cream, 19) +
    r(12, 30, 37, 20, ice, 4) +
    r(57, 28, 15, 41, wood, 4) +
    r(5, 55, 51, 7, orange) +
    l(steel, 6, 78, 65, 94, 69) +
    wheel(37, 72, 11),
)
car(
  'school-bus|yellow bus',
  van(gold, orange) +
    repeat(4, (i) => r(10 + 13 * i, 28, 11, 17, night, 2)) +
    r(9, 48, 81, 6, ink) +
    r(65, 47, 12, 19, steel) +
    tires(),
  1,
)
car(
  'double-decker|double decker bus|london bus',
  r(5, 9, 90, 66, red, 10) +
    repeat(2, (j) => repeat(5, (i) => r(10 + 16 * i, 16 + j * 24, 13, 16, night, 2))) +
    r(9, 54, 53, 9, cream) +
    r(70, 40, 16, 30, steel) +
    tires(11, 75),
)
car(
  'food-truck|taco truck|coffee truck',
  van(white, teal) +
    r(6, 17, 52, 43, gold, 4) +
    r(12, 25, 42, 23, earth, 2) +
    repeat(6, (i) => r(6 + i * 9, 19, 9, 12, i % 2 ? red : white, 3)) +
    r(12, 46, 43, 5, cream) +
    tires(),
)
car(
  'ice-cream-truck|ice cream van',
  van(ice, pink) +
    r(11, 28, 41, 20, sea) +
    p(sand, 27, 12, 49, 12, 38, 30) +
    d(38, 12, 10, pink) +
    r(5, 50, 54, 6, white) +
    tires(),
)
const rig = (c = orange) =>
  r(4, 59, 93, 12, night, 3) +
  r(65, 26, 29, 40, c, 6) +
  r(69, 31, 20, 16, ice, 3) +
  wheel(80, 70, 10) +
  wheel(18, 69, 11) +
  wheel(38, 69, 11)
car(
  'dump-truck|tipper|dumper truck',
  rig(gold) + p(orange, 4, 19, 64, 19, 58, 58, 15, 58) + repeat(3, (i) => r(18 + i * 13, 26, 6, 26, gold, 2)),
  1,
)
car(
  'garbage-truck|trash truck|refuse truck',
  rig(white) +
    p(pine, 9, 20, 61, 20, 61, 59, 1, 59) +
    ng(33, 39, 14, white, 3, -90) +
    ng(33, 39, 7, green, 3, -90),
)
car(
  'cement-mixer|concrete mixer',
  rig(sky) + rot(27, 32, 38, e(32, 38, 28, 20, white) + r(23, 17, 16, 41, sky, 4) + r(7, 26, 8, 25, chrome)),
)
car(
  'tanker-truck|fuel truck',
  rig(red) + r(2, 23, 59, 35, chrome, 14) + r(7, 33, 50, 10, white, 4) + e(34, 39, 6, 10, red),
)
car(
  'tow-truck|recovery truck',
  rig(orange) +
    l(orange, 9, 55, 60, 35, 22, 10, 24) +
    t(steel, 4, 'M11 27V49Q23 54 22 42') +
    r(71, 17, 14, 8, red, 2),
)
car('flatbed-truck|flatbed', rig(steel) + r(3, 54, 59, 5, rust) + m(r(5, 51, 8, 8, gold)))
const tracked = r(14, 67, 69, 22, night, 10) + repeat(4, (i) => wheel(25 + i * 15, 77, 8, steel, ink))
car(
  'bulldozer|dozer',
  tracked +
    r(12, 38, 62, 29, gold, 3) +
    r(15, 14, 31, 37, orange, 4) +
    r(20, 20, 20, 19, ice) +
    l(steel, 6, 61, 62, 85, 70) +
    p(wood, 75, 45, 84, 45, 96, 83, 74, 82),
)
car(
  'excavator|digger|backhoe',
  tracked +
    r(15, 50, 49, 18, orange, 4) +
    r(19, 26, 31, 32, gold, 4) +
    r(26, 32, 18, 20, night, 2) +
    l(gold, 9, 52, 55, 68, 9, 90, 39) +
    p(steel, 87, 34, 97, 42, 91, 61, 72, 57),
  1,
)
car(
  'tank|battle tank|armored vehicle',
  tracked +
    r(9, 48, 72, 20, pine, 8) +
    r(23, 26, 41, 24, green, 10) +
    l(pine, 8, 61, 34, 94, 23) +
    s(43, 38, 9, cream),
)
car(
  'forklift',
  r(8, 47, 55, 28, gold, 7) +
    l(steel, 6, 15, 53, 15, 21, 52, 21, 52, 58) +
    l(night, 7, 64, 16, 64, 77, 94, 77) +
    wheel(22, 75, 10) +
    wheel(52, 75, 13) +
    r(32, 37, 16, 12, ink),
)
car(
  'steamroller|road roller',
  r(10, 40, 58, 25, orange, 6) +
    r(8, 19, 38, 22, gold, 6) +
    r(14, 22, 26, 15, night) +
    wheel(22, 67, 17) +
    r(55, 46, 40, 37, steel, 16) +
    d(78, 65, 17, chrome) +
    d(78, 65, 5, night),
)
car(
  'traffic-cone|road cone|construction cone',
  p(orange, 13, 82, 44, 8, 56, 8, 87, 82) +
    p(white, 35, 30, 65, 30, 71, 45, 29, 45) +
    p(white, 23, 58, 77, 58, 83, 70, 17, 70) +
    r(5, 79, 90, 13, rust, 4),
)
car(
  'streetlight|lamp post|street lamp|lamppost',
  r(42, 31, 8, 59, night) +
    r(32, 87, 28, 9, steel) +
    t(ink, 7, 'M45 43V22Q44 7 67 8V29') +
    r(55, 22, 26, 25, gold, 6) +
    r(53, 22, 30, 9, night),
)
car(
  'parking-meter|parking meter',
  r(44, 44, 12, 49, steel) +
    r(25, 4, 50, 55, chrome, 9) +
    d(50, 23, 15, ice) +
    l(red, 4, 50, 28, 57, 17) +
    r(39, 44, 22, 6, ink),
)
car(
  'traffic-barrier|barricade',
  m(r(19, 38, 12, 49, steel, 3) + r(10, 79, 28, 10, night, 3)) +
    r(2, 27, 96, 30, white, 3) +
    repeat(4, (i) => p(orange, 17 + i * 21, 27, 29 + i * 21, 27, 15 + i * 21, 57, 3 + i * 21, 57)),
)
car(
  'racing-helmet|motorcycle helmet',
  b(red, 'M10 71Q-1 19 48 11Q89 9 94 66L88 88H23Z') +
    p(night, 45, 33, 86, 33, 95, 61, 58, 61) +
    p(chrome, 55, 38, 87, 38, 89, 48, 64, 48) +
    d(44, 36, 6, steel) +
    l(white, 6, 14, 60, 52, 73, 88, 73),
)
const skyTrip = (name, obj, rank = 2) => travel(name, obj, 'sky', rank, 1)
skyTrip(
  'glider|sailplane',
  rot(
    37,
    50,
    50,
    p(
      ice,
      50,
      94,
      42,
      77,
      44,
      57,
      3,
      53,
      4,
      44,
      45,
      32,
      48,
      2,
      52,
      2,
      55,
      32,
      96,
      44,
      97,
      53,
      56,
      57,
      58,
      77,
    ) +
      e(50, 20, 6, 13, sea) +
      m(r(6, 42, 8, 12, orange)) +
      r(37, 79, 26, 8, chrome),
  ),
)
skyTrip(
  'seaplane|float plane',
  e(39, 47, 36, 13, orange) +
    p(orange, 60, 43, 81, 16, 94, 16, 88, 53) +
    r(19, 29, 32, 14, ice, 6) +
    r(20, 45, 65, 8, gold, 4) +
    m(l(steel, 6, 36, 57, 34, 76)) +
    r(7, 74, 79, 9, white, 5) +
    e(8, 49, 4, 24, steel),
)
skyTrip(
  'drone|quadcopter|quad copter',
  m(
    l(night, 6, 50, 42, 17, 24) +
      l(night, 6, 50, 43, 17, 63) +
      e(17, 21, 16, 5, aqua) +
      e(17, 60, 16, 5, sky) +
      d(17, 21, 6, steel) +
      d(17, 60, 6, steel),
  ) +
    r(35, 29, 30, 28, white, 8) +
    r(39, 49, 22, 20, night, 6) +
    d(50, 59, 6, aqua),
  1,
)
skyTrip(
  'hang-glider|hang glider',
  p(red, 3, 39, 50, 12, 97, 39, 50, 47) +
    p(gold, 23, 38, 50, 12, 77, 38, 50, 47) +
    m(l(steel, 3, 30, 40, 50, 72)) +
    d(43, 62, 8, wood) +
    l(ink, 7, 49, 70, 63, 75, 70, 89),
)
skyTrip(
  'paraglider|paragliding',
  b(orange, 'M4 43Q7 5 50 4Q96 5 97 43Q53 17 4 43') +
    b(red, 'M4 43Q44 11 97 43Q42 25 4 43') +
    m(l(steel, 3, 8, 43, 50, 77) + l(steel, 3, 35, 31, 50, 77)) +
    d(50, 73, 7, earth) +
    r(44, 79, 13, 15, sky, 4),
)
skyTrip(
  'radar|radar screen',
  d(50, 50, 46, night) +
    d(50, 50, 40, pine) +
    d(50, 50, 30, green) +
    d(50, 50, 26, pine) +
    p(green, 51, 50, 47, 11, 78, 24) +
    l(mint, 4, 50, 50, 77, 23) +
    d(68, 36, 5, lime) +
    d(31, 66, 4, lime),
)
const marine = (name, body, rank = 2) => travel(name, body, 'ocean', rank, 2)
const hull = p(sea, 3, 57, 97, 57, 75, 83, 20, 83) + r(7, 57, 86, 6, red)
marine(
  'cruise-ship|ocean liner|cruise liner',
  hull +
    r(15, 35, 64, 21, white) +
    r(20, 23, 49, 15, ice) +
    repeat(6, (i) => r(20 + i * 10, 42, 6, 8, sea)) +
    m(r(28, 9, 14, 15, red) + r(28, 8, 14, 6, ink)),
)
marine(
  'fishing-boat|trawler',
  hull +
    r(17, 29, 36, 27, cream) +
    r(20, 36, 26, 11, aqua) +
    r(47, 12, 5, 43, earth) +
    l(steel, 4, 48, 15, 86, 32, 86, 47) +
    d(77, 50, 8, red),
)
marine(
  'tugboat|tug boat',
  hull +
    r(24, 37, 54, 22, gold, 4) +
    r(34, 23, 29, 19, cream) +
    r(39, 27, 17, 9, sky) +
    r(22, 12, 11, 26, red) +
    repeat(3, (i) => wheel(29 + i * 19, 65, 8)),
)
marine(
  'viking-ship|longship|longboat',
  p(wood, 5, 47, 21, 63, 79, 63, 96, 39, 83, 84, 19, 84) +
    r(48, 7, 6, 55, earth) +
    r(21, 15, 57, 39, cream, 3) +
    repeat(3, (i) => r(25 + i * 18, 16, 7, 38, red)) +
    repeat(4, (i) => wheel(26 + 16 * i, 68, 8, orange, earth)),
)
marine(
  'cargo-ship|container ship|freighter',
  hull +
    r(69, 19, 19, 39, white) +
    r(74, 24, 10, 9, sky) +
    repeat(3, (i) => r(8 + i * 20, 43, 18, 13, orange) + r(8 + i * 20, 28, 18, 13, i % 2 ? teal : rust)),
)
marine(
  'sail-catamaran|catamaran',
  m(p(white, 10, 75, 43, 75, 37, 88, 15, 88)) +
    r(12, 69, 76, 9, wood) +
    r(47, 7, 5, 65, steel) +
    p(aqua, 11, 62, 42, 11, 42, 62) +
    p(gold, 55, 12, 87, 60, 55, 62),
)
marine(
  'yacht|luxury yacht',
  p(white, 3, 58, 95, 50, 77, 77, 19, 77) +
    p(chrome, 14, 54, 32, 29, 57, 29, 79, 53) +
    p(sea, 20, 50, 37, 37, 56, 37, 67, 47) +
    r(18, 66, 60, 5, sky) +
    r(26, 26, 41, 6, white) +
    l(steel, 4, 39, 28, 32, 14),
)
marine(
  'kayak|kayaker',
  rot(
    -29,
    50,
    50,
    e(50, 50, 18, 48, red) + e(50, 50, 13, 24, orange) + e(50, 50, 9, 17, night) + r(42, 9, 16, 8, gold, 3),
  ) + rot(34, 50, 50, r(48, 11, 4, 76, wood) + m(e(50, 17, 8, 11, cream)) + e(50, 82, 8, 11, cream)),
)
marine(
  'rowboat|dinghy',
  e(50, 55, 44, 24, wood) +
    e(50, 50, 42, 18, sand) +
    e(50, 48, 34, 12, earth) +
    r(41, 32, 15, 33, sand) +
    m(rot(-37, 26, 57, r(24, 27, 5, 49, wood) + r(20, 70, 13, 21, cream, 3))),
)
marine(
  'surfboard|surf board',
  rot(
    26,
    50,
    50,
    e(50, 49, 18, 48, orange) +
      e(50, 48, 10, 46, gold) +
      l(white, 4, 50, 7, 50, 92) +
      p(rose, 36, 74, 50, 61, 64, 74, 60, 83, 50, 72, 40, 83),
  ),
)
marine(
  'buoy|navigation buoy',
  r(46, 7, 8, 65, red) +
    p(red, 20, 47, 80, 47, 93, 80, 10, 80) +
    r(17, 56, 66, 12, white) +
    d(50, 14, 9, gold) +
    r(7, 78, 86, 9, sea),
)
marine(
  'wooden-raft|raft',
  repeat(5, (i) => r(6 + i * 18, 52, 17, 30, wood, 6) + d(14 + i * 18, 75, 7, sand)) +
    r(47, 8, 6, 50, earth) +
    p(cream, 52, 8, 84, 44, 52, 42),
)
marine(
  'sextant',
  p(gold, 50, 6, 9, 78, 91, 78) +
    p(night, 50, 27, 22, 70, 78, 70) +
    l(orange, 6, 50, 11, 64, 84) +
    r(11, 46, 62, 8, chrome) +
    d(51, 10, 7, steel),
)
const land = (term, art, loc = 'village', tier = 2) => travel(term, art, loc, tier)
const window = (x, y, w = 10, h = 14, c = sky) =>
  r(x, y, w, h, c, 2) + r(x + 2, y + 2, w * 0.45, h * 0.43, ice, 1)
const windows = (x, y, w, h, cols, rows, c = sea) =>
  repeat(cols, (i) => repeat(rows, (j) => window(x + i * w, y + j * h, w * 0.64, h * 0.62, c)))
const door = (x, y, c = wood) => r(x, y, 16, 23, c, 3) + d(x + 12, y + 13, 2, gold)
const house = (roof, walls, extra = '') =>
  r(16, 38, 68, 49, walls, 2) +
  p(roof, 4, 43, 50, 6, 96, 43) +
  door(42, 64) +
  window(23, 56, 11, 14) +
  window(65, 56, 11, 14) +
  extra
land(
  'cottage|country cottage',
  house(rust, cream, d(50, 28, 7, gold) + m(d(12, 79, 10, green))) + r(7, 86, 87, 6, pine),
  'forest',
  1,
)
land(
  'bungalow',
  r(10, 42, 80, 41, white) +
    p(orange, 3, 44, 24, 17, 77, 17, 97, 44) +
    door(42, 60) +
    m(window(19, 52, 18, 17, teal)),
)
land(
  'mansion|manor house|manor',
  r(6, 29, 88, 60, cream) +
    windows(13, 35, 15, 21, 5, 2) +
    p(grape, 2, 31, 22, 13, 78, 13, 98, 31) +
    m(r(31, 32, 7, 55, white)) +
    door(42, 66, earth) +
    p(white, 23, 34, 50, 8, 77, 34),
  'village',
  1,
)
land(
  'villa',
  r(9, 35, 82, 51, white) +
    m(r(13, 25, 22, 62, cream) + p(rust, 7, 30, 24, 8, 41, 30) + window(18, 39, 12, 20)) +
    r(31, 30, 38, 10, orange) +
    door(42, 63),
)
land(
  'treehouse|tree house',
  d(50, 35, 38, green) +
    r(42, 43, 16, 53, wood) +
    at(50, 38, 0.59, house(earth, sand)) +
    r(10, 59, 80, 7, earth) +
    m(r(23, 61, 5, 35, wood)) +
    repeat(3, (i) => r(22, 69 + i * 9, 26, 3, sand)),
  'forest',
  1,
)
land(
  'barn|farm barn',
  r(15, 33, 70, 56, red) +
    p(rust, 3, 42, 22, 12, 72, 12, 97, 42) +
    r(32, 54, 36, 35, earth) +
    m(l(cream, 4, 34, 55, 66, 87)) +
    r(39, 24, 21, 15, cream) +
    r(42, 26, 15, 11, night),
  'farm',
  1,
)
land(
  'farmhouse',
  house(green, white, r(66, 14, 11, 22, earth)) +
    r(7, 74, 86, 7, wood) +
    repeat(5, (i) => r(12 + i * 17, 66, 4, 27, sand)),
  'farm',
)
land(
  'log-cabin-house|wood cabin',
  house(
    earth,
    sand,
    repeat(4, (i) => r(13, 45 + i * 11, 74, 4, wood, 2)),
  ) + door(42, 64),
  'cabin',
)
land(
  'chalet-house|alpine chalet',
  house(
    wood,
    cream,
    m(l(white, 7, 5, 43, 50, 7)) +
      r(12, 63, 76, 5, earth) +
      repeat(7, (i) => r(15 + i * 11, 57, 5, 13, wood)),
  ),
  'mountains',
)
land(
  'igloo|snow house',
  b(ice, 'M4 78Q3 13 50 13Q91 13 93 78') +
    repeat(3, (i) => r(11, 32 + i * 16, 78, 4, chrome)) +
    r(49, 45, 45, 39, white, 18) +
    r(56, 54, 31, 30, sea, 14) +
    r(56, 68, 31, 16, sea),
  'snow',
  1,
)
land(
  'teepee|tipi',
  p(cream, 7, 89, 50, 11, 93, 89) +
    m(l(wood, 5, 35, 6, 87, 88)) +
    p(earth, 34, 90, 50, 58, 66, 90) +
    repeat(3, (i) => ng(34 + i * 16, 48, 8, rust, 3, -90)),
  'camp',
)
land(
  'yurt',
  r(9, 41, 82, 43, white, 6) +
    p(cream, 4, 45, 50, 13, 96, 45) +
    r(8, 44, 84, 7, red) +
    door(42, 61) +
    m(s(25, 65, 9, sky, 6)),
  'camp',
)
land(
  'skyscraper|high rise|tower block',
  r(25, 19, 49, 76, steel) +
    r(34, 10, 31, 19, night) +
    r(47, 2, 6, 17, ink) +
    windows(30, 28, 14, 14, 3, 5, ice) +
    r(62, 21, 13, 73, night),
  'city',
  1,
)
land(
  'apartment|apartment building|flats',
  r(14, 8, 72, 85, sand) + r(6, 6, 88, 9, rust) + windows(21, 19, 16, 16, 4, 4) + door(42, 69),
  'city',
)
land(
  'skyscraper-office|office tower',
  p(sea, 14, 15, 61, 3, 61, 94, 14, 91) +
    p(steel, 61, 3, 88, 17, 88, 94, 61, 94) +
    windows(21, 19, 13, 15, 3, 5, aqua) +
    repeat(4, (i) => r(68, 27 + i * 17, 13, 6, chrome)),
  'city',
)
land(
  'clock-tower|clocktower|big ben',
  r(31, 27, 38, 68, sand) +
    p(earth, 27, 30, 50, 2, 73, 30) +
    r(26, 27, 48, 40, wood) +
    d(50, 46, 16, white) +
    l(ink, 4, 50, 35, 50, 46, 59, 50) +
    windows(37, 73, 11, 19, 3, 1),
  'city',
  1,
)
land(
  'eiffel-tower|paris tower',
  m(b(wood, 'M45 10Q45 57 7 92H27Q36 69 50 71V10') + p(sand, 45, 53, 33, 72, 46, 62)) +
    r(21, 62, 58, 8, earth) +
    r(33, 38, 34, 6, rust) +
    r(47, 1, 6, 20, steel),
  'city',
  1,
)
land(
  'pagoda|temple tower',
  r(43, 4, 14, 88, wood) +
    repeat(
      3,
      (i) =>
        r(29 - 6 * i, 25 + i * 24, 42 + i * 12, 16, red) +
        p(pine, 21 - 7 * i, 30 + i * 24, 50, 9 + i * 24, 79 + 7 * i, 30 + i * 24) +
        r(29 - 6 * i, 28 + i * 24, 42 + i * 12, 5, gold),
    ),
  'temple',
  1,
)
land(
  'torii-gate|torii|shrine gate',
  m(r(24, 19, 10, 71, red) + r(21, 77, 16, 15, ink)) +
    r(10, 38, 80, 8, rust) +
    r(9, 20, 82, 12, red) +
    b(ink, 'M3 8Q50 23 97 8L90 21H10Z') +
    r(44, 26, 12, 20, gold),
  'temple',
)
land(
  'cathedral',
  m(r(9, 32, 24, 58, wood) + p(steel, 6, 33, 21, 4, 36, 33) + window(15, 43, 11, 26)) +
    r(32, 40, 36, 50, sand) +
    p(rust, 27, 42, 50, 20, 73, 42) +
    d(50, 49, 10, violet) +
    door(42, 67),
  'city',
)
land(
  'chapel',
  house(steel, white) + r(42, 6, 16, 34, cream) + r(47, 1, 6, 21, earth) + r(40, 6, 20, 5, earth),
)
land(
  'haunted-house|spooky mansion',
  m(r(10, 39, 25, 50, grape) + p(night, 6, 40, 21, 12, 37, 40) + window(17, 50, 11, 17, gold)) +
    r(31, 28, 40, 61, violet) +
    p(ink, 25, 30, 50, 3, 75, 30) +
    d(50, 44, 10, gold) +
    door(42, 67, ink),
  'graveyard',
  1,
)
land(
  'watchtower|guard tower',
  m(l(earth, 6, 34, 49, 18, 93) + l(wood, 4, 25, 77, 72, 58)) +
    r(13, 24, 74, 31, wood) +
    r(17, 29, 66, 12, night) +
    p(rust, 5, 25, 50, 3, 95, 25),
  'forest',
)
land(
  'water-tower',
  m(l(steel, 5, 35, 51, 25, 94) + l(night, 4, 31, 79, 64, 60)) +
    r(15, 21, 70, 43, sky, 12) +
    r(12, 29, 76, 5, chrome) +
    p(sea, 9, 21, 50, 4, 91, 21),
  'village',
)
land(
  'water-wheel|watermill wheel',
  d(50, 50, 43, wood) +
    d(50, 50, 32, cream) +
    repeat(8, (i) => rot(i * 45, 50, 50, r(48, 4, 6, 47, earth) + r(38, 3, 24, 9, sand))) +
    d(50, 50, 10, rust),
  'lake',
)
land(
  'roller-rink|skating rink',
  e(50, 55, 46, 37, steel) +
    e(50, 51, 46, 33, red) +
    e(50, 50, 40, 27, ice) +
    e(50, 50, 15, 15, sky) +
    e(50, 50, 11, 11, ice) +
    r(48, 22, 4, 54, rose),
  'stadium',
)
land(
  'shopfront|storefront|small shop',
  r(11, 31, 78, 58, cream) +
    window(19, 46, 32, 30, aqua) +
    r(59, 44, 22, 44, wood) +
    repeat(7, (i) => r(5 + i * 13, 13, 13, 28, i % 2 ? white : red, 4)),
  'street',
)
land(
  'cinema-building|movie theater|movie theatre',
  r(12, 12, 76, 77, rose) +
    windows(18, 54, 18, 38, 4, 1) +
    r(3, 24, 94, 25, cream, 3) +
    repeat(5, (i) => s(16 + 17 * i, 36, 8, red)),
  'city',
)
land(
  'greenhouse|glasshouse',
  p(aqua, 8, 88, 8, 40, 50, 9, 92, 40, 92, 88) +
    r(6, 38, 88, 6, chrome) +
    repeat(4, (i) => r(11 + 24 * i, 41, 5, 48, white)) +
    m(d(29, 66, 12, green)) +
    door(42, 65),
  'garden',
)
land(
  'factory-chimney|smokestack',
  p(rust, 26, 94, 38, 16, 62, 16, 74, 94) +
    r(34, 32, 32, 13, white) +
    r(31, 59, 38, 13, white) +
    r(35, 12, 30, 9, night) +
    e(54, 6, 14, 5, chrome) +
    e(73, 12, 18, 8, chrome),
  'factory',
)
land(
  'wind-turbine|wind generator',
  r(45, 39, 10, 55, steel) +
    repeat(3, (i) => rot(120 * i, 50, 43, p(white, 49, 44, 37, 19, 51, 1, 55, 42))) +
    d(50, 43, 8, chrome),
  'farm',
)
land(
  'oil-well|oil rig',
  m(l(steel, 9, 43, 18, 18, 88) + l(night, 6, 36, 37, 66, 63)) +
    r(26, 10, 48, 10, gold) +
    r(12, 77, 76, 12, rust) +
    r(42, 19, 16, 55, wood),
  'desert',
)
land(
  'observatory|telescope dome',
  d(50, 43, 37, ice) +
    r(13, 43, 74, 42, steel) +
    r(10, 41, 80, 8, night) +
    l(steel, 13, 50, 40, 70, 14) +
    l(night, 9, 56, 33, 78, 6) +
    windows(20, 56, 17, 24, 4, 1, gold),
  'mountains',
)
land(
  'great-pyramid|pyramid monument',
  p(sand, 3, 85, 57, 12, 97, 83) +
    p(wood, 57, 12, 97, 83, 63, 87) +
    repeat(4, (i) => r(36 - i * 6, 46 + i * 10, 17 + i * 5, 3, cream)),
  'pyramids',
)
