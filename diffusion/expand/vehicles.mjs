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

// Open-seat training subjects. All graphics are independent training labels.
// The model combines their projections, it never receives a composed drawing.
const ride = (name, body, where = 'road', h = 0) => add(name, body, 'Travel & Places', where, 1, h)
const tire = (x, y = 58, radius = 10.6) =>
  d(x, y, radius, ink) + d(x, y, radius * 0.6, ice) + d(x, y, radius * 0.35, steel)
const glass = p(aqua, 22, 45, 32, 31, 36, 31, 34, 45) + l(ice, 3.5, 21, 45, 31, 32, 35, 32)
const steering = l(ink, 3.8, 35, 44, 42, 37) + l(night, 4, 38, 34, 45, 41)
const seat = p(night, 59, 46, 65, 33, 72, 33, 69, 46)
const roadster =
  seat +
  glass +
  steering +
  b(wine, 'M1 53Q4 43 23 42L94 40Q99 41 99 47L98 58L90 61H6Q1 60 1 53') +
  b(red, 'M1 53Q3 45 25 42L68 42Q76 37 97 39L99 50L69 53H5Z') +
  r(35, 44, 32, 11, red, 3) +
  l('ffa083', 2.4, 9, 47, 25, 44, 60, 44) +
  l(ice, 3.5, 31, 57, 69, 57) +
  l(wine, 2.6, 68, 44, 61, 54, 38, 54) +
  r(56, 45, 7, 2.7, white, 1) +
  r(88, 42, 10, 4, gold, 2) +
  r(2, 48, 10, 5, white, 2) +
  r(0, 55, 12, 4, chrome, 2) +
  r(89, 54, 11, 4, chrome, 1) +
  tire(21) +
  tire(80)
ride('convertible|open top car|cabriolet|open top convertible|convertible car', roadster)
const leafGreen = '50c56a',
  forestGreen = '228052',
  spring = 'a2e95a',
  belly = 'fff1a6'
const toad =
  m(b(forestGreen, 'M22 64Q3 70 4 85Q9 98 37 91L35 71Z')) +
  e(50, 72, 30, 25, leafGreen) +
  e(50, 77, 19, 17, belly) +
  m(d(27, 26, 20, forestGreen)) +
  e(50, 46, 46, 29, forestGreen) +
  m(d(27, 25, 19, leafGreen)) +
  e(50, 43, 45, 28, leafGreen) +
  e(50, 54, 39, 16, spring) +
  m(e(27, 27, 14, 16, white) + e(24, 28, 8, 10, ink) + d(22, 24, 3, white)) +
  m(d(44, 44, 2, forestGreen) + e(21, 51, 6, 4, forestGreen)) +
  b(ink, 'M27 51Q49 58 73 50Q68 65 50 66Q34 66 27 51') +
  b('ee6c62', 'M38 60Q50 56 62 60Q50 68 38 60') +
  m(
    b(leafGreen, 'M21 64Q13 72 16 86Q22 95 34 86L35 77L28 70Z') +
      d(19, 87, 5, spring) +
      d(26, 89, 5, spring) +
      d(33, 86, 5, spring),
  ) +
  m(d(12, 44, 3, spring) + d(17, 38, 2, spring))
add('toad|garden toad|happy toad|toad face', toad, 'Animals & Nature', 'lake', 1)

// Steering wheel and door-height coordinates intentionally align with the
// roadster. Keep the compact poses independent, so the passenger can vary.
ride(
  'open-racer|open wheel racer|open wheel race car|open cockpit racecar|formula race car',
  steering +
    seat +
    p(orange, 4, 54, 43, 41, 73, 41, 92, 52, 97, 62, 44, 62, 26, 57) +
    p(rose, 61, 44, 70, 35, 90, 40, 82, 55, 53, 60) +
    p(gold, 8, 54, 38, 45, 68, 45, 39, 56) +
    r(85, 35, 6, 19, ink) +
    r(80, 31, 19, 6, red, 1) +
    r(1, 57, 33, 6, ink, 1) +
    r(0, 52, 12, 8, rose, 2) +
    tire(23, 58, 9.8) +
    tire(81, 56, 13) +
    r(37, 58, 30, 5, night, 1) +
    d(52, 50, 7, white) +
    r(50, 45, 4, 10, ink),
)
ride(
  'open-truck|open pickup|open truck|open cab truck|open top truck|truck cab',
  glass +
    steering +
    seat +
    r(2, 42, 96, 17, sky, 3) +
    r(70, 34, 28, 10, sea, 2) +
    r(74, 36, 20, 5, sky, 1) +
    r(1, 44, 28, 13, sea, 2) +
    r(0, 53, 12, 5, chrome, 2) +
    r(4, 45, 10, 5, cream, 2) +
    r(31, 43, 35, 14, sky, 2) +
    r(23, 56, 61, 5, night) +
    r(36, 56, 27, 4, chrome, 1) +
    r(55, 45, 8, 3, ice, 1) +
    r(90, 45, 9, 8, red, 2) +
    tire(22, 58, 11.4) +
    tire(80, 58, 11.4),
)
ride(
  'open-motorboat|open boat|open motor boat|open motorboat|speed boat cockpit',
  glass +
    steering +
    seat +
    r(85, 40, 13, 22, steel, 3) +
    p(cream, 0, 38, 17, 41, 85, 41, 95, 54, 87, 65, 28, 65) +
    p(sky, 9, 47, 88, 47, 93, 56, 56, 56, 41, 62, 22, 61) +
    p(sea, 19, 55, 90, 55, 88, 64, 30, 67) +
    r(42, 45, 34, 4, orange, 2) +
    repeat(3, (i) => d(43 + i * 12, 56, 3, ice)) +
    t(aqua, 3, 'M20 64Q36 59 40 63T64 63T89 63L98 63'),
  'ocean',
  2,
)
ride(
  'open-motorcycle|open motorcycle|cruiser bike|motorbike seat',
  tire(14, 59, 13.4) +
    tire(86, 59, 13.4) +
    l(night, 5, 13, 58, 48, 55, 72, 43, 86, 59, 42, 59, 28, 37, 36, 30, 41, 32) +
    l(chrome, 4, 15, 57, 29, 34) +
    p(steel, 34, 44, 59, 47, 51, 62, 37, 58) +
    r(38, 43, 38, 8, ink, 4) +
    r(32, 40, 16, 9, red, 4) +
    e(34, 42, 10, 7, red) +
    r(64, 37, 18, 8, red, 4) +
    r(45, 57, 36, 5, chrome, 2) +
    d(23, 34, 7, gold) +
    d(21, 34, 4, cream) +
    l(ink, 4, 32, 30, 41, 31),
)
ride(
  'open-biplane|open cockpit plane|open plane|open airplane',
  seat +
    steering +
    r(12, 39, 73, 19, orange, 8) +
    p(orange, 73, 44, 89, 31, 99, 31, 99, 54, 72, 52) +
    r(84, 46, 16, 6, red, 2) +
    r(13, 33, 15, 27, red, 5) +
    t(ink, 4, 'M11 31L11 63') +
    e(11, 48, 5, 20, night) +
    d(8, 49, 7, steel) +
    p(cream, 24, 43, 62, 45, 81, 52, 66, 54, 28, 50) +
    r(29, 50, 47, 9, gold, 4) +
    l(steel, 4, 35, 57, 40, 67, 50, 59) +
    tire(40, 66, 6),
  'sky',
  1,
)
ride(
  'open-spaceship|open starship|open cockpit spaceship|hover car|hovercar',
  steering +
    seat +
    p(grape, 4, 45, 60, 42, 94, 30, 84, 53, 96, 69, 53, 59, 26, 62) +
    p(lilac, 1, 48, 15, 42, 75, 42, 82, 60, 32, 62, 6, 55) +
    p(white, 1, 48, 79, 47, 62, 53, 8, 55) +
    r(65, 47, 18, 13, grape, 3) +
    p(orange, 82, 45, 100, 50, 83, 57) +
    p(gold, 78, 49, 94, 52, 78, 54) +
    e(40, 62, 24, 4, aqua) +
    p(aqua, 18, 42, 30, 34, 36, 35, 37, 42),
  'space',
  1,
)
ride(
  'open-tractor|farm tractor|open tractor',
  steering +
    seat +
    r(10, 39, 77, 18, green, 3) +
    r(17, 32, 28, 13, green, 4) +
    r(13, 40, 10, 15, pine) +
    r(6, 49, 26, 8, gold) +
    r(26, 24, 6, 12, night, 2) +
    r(18, 23, 16, 5, steel, 2) +
    r(55, 54, 30, 8, pine) +
    tire(23, 67, 10.5) +
    tire(79, 57, 20.3) +
    d(79, 57, 12, gold) +
    d(79, 57, 6, rust),
  'farm',
)
ride(
  'open-tank|tank turret|open turret|battle vehicle',
  r(0, 36, 39, 6, steel, 3) +
    r(26, 32, 13, 12, pine, 4) +
    r(32, 41, 44, 11, green, 5) +
    p(pine, 12, 49, 85, 49, 99, 58, 13, 61) +
    r(14, 57, 82, 15, ink, 8) +
    repeat(5, (i) => wheel(26 + 15 * i, 64, 6, green, steel)) +
    s(45, 50, 6, cream),
)
ride(
  'open-rowboat|open rowboat|rowboat seat|wooden dinghy',
  p(wood, 0, 28, 24, 40, 82, 40, 99, 29, 91, 55, 79, 67, 24, 67, 8, 55) +
    p(sand, 1, 29, 25, 39, 81, 39, 98, 29, 90, 46, 11, 46) +
    p(earth, 10, 49, 91, 49, 79, 66, 65, 70, 30, 70) +
    r(20, 52, 62, 4, wood, 2) +
    l(cream, 4, 38, 33, 74, 64) +
    p(orange, 68, 61, 75, 56, 88, 67, 81, 72),
  'lake',
  2,
)
ride(
  'open-cart|shopping trolley|open cart|shopping cart ride',
  l(night, 5, 10, 38, 19, 57, 77, 57, 88, 27, 97, 27) +
    r(3, 34, 80, 5, chrome, 2) +
    r(11, 44, 66, 5, steel, 2) +
    repeat(6, (i) => r(14 + i * 12, 35, 5, 23, chrome, 1)) +
    r(79, 24, 19, 7, red, 2) +
    tire(24, 66, 7) +
    tire(72, 66, 7),
  'cafe',
)
ride(
  'open-sled|sleigh|open sleigh|open sled',
  p(red, 1, 28, 24, 39, 74, 39, 87, 23, 96, 23, 88, 57, 27, 57, 11, 47) +
    p(wine, 11, 40, 84, 47, 94, 34, 87, 57, 25, 57) +
    t(gold, 4, 'M11 61Q6 72 24 72H96M33 72V56M75 72V56') +
    s(55, 49, 9, cream),
  'snow',
)
