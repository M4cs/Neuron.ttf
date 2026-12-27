/**
 * Original interaction props for the subject training set. Each 100-unit
 * drawing leaves a deliberate opening for a separately sampled partner.
 * Nothing here is linked into the font or run in the browser.
 */
import {
  add,
  repeat,
  rect as r,
  oval as o,
  dot as d,
  poly as p,
  path as b,
  trace as t,
  line as l,
  both as mirror,
  spin,
  star,
  ngon,
  wheel,
  group,
  place,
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
} from '../../expand/studio.mjs'
import { poses } from './poses.mjs'
export { poses }
let order = 0
const sports = 'Activities',
  kitchen = 'Food & Drink',
  music = 'Objects'
function prop(id, body, category = 'Objects') {
  const pose = poses[order++]
  if (pose?.name !== 'action-' + id) throw Error('Wrong prop order ' + id)
  add([pose.name, ...pose.aliases].join('|'), body, category, pose.scene, 1)
}
const glint = (x, y, z = 1, c = white) => star(x, y, 9 * z, c, 4, 0.38)
const rivet = (x, y, c = white) => d(x, y, 2, c)
const clouds = (x, y, c = white) => t(c, 3.2, `M${x} ${y}q5 -3 0 -8t0 -9`)
const feet = (x, y, len, c = wood) => l(c, 6, x, y, x - len * 0.21, y + len)
const plank = (x, y, w, c = sand) => r(x, y, w, 11, earth, 3) + r(x, y, w, 6, c, 2)
const groundShadow = (x, y, w) => o(x, y, w, 3.2, '25253b')

// Fry an egg. The handle points toward the actor's right shoulder.
prop(
  'frying-pan',
  r(8, 65, 68, 12, ink, 5) +
    r(10, 65, 64, 8, red, 4) +
    r(17, 71, 38, 3, cream, 1.5) +
    d(64, 70, 4, ink) +
    d(64, 69, 2, white) +
    p(gold, 17, 67, 22, 55, 29, 62, 33, 52, 42, 60, 52, 51, 54, 61, 64, 54, 68, 67) +
    l(ink, 9, 65, 51, 94, 32) +
    l(red, 10, 75, 44, 94, 31) +
    l(white, 2.5, 77, 41, 91, 31) +
    d(94, 31, 2, ink) +
    b(ink, 'M1 47Q3 67 35 67Q72 67 77 47Z') +
    o(39, 47, 38, 12, steel) +
    o(39, 46, 34, 9, night) +
    b(white, 'M10 46Q13 39 25 40Q34 34 44 40Q59 38 65 46Q64 53 43 52Q24 56 10 46Z') +
    o(36, 44, 11, 6, orange) +
    o(36, 42, 10, 5, gold) +
    o(32, 40, 4, 1.9, white) +
    l(chrome, 2.7, 6, 56, 17, 60, 27, 61) +
    clouds(14, 33, ice) +
    clouds(25, 29, ice),
  kitchen,
)

// A painting in progress, with a wet brush extended toward its painter.
prop(
  'easel',
  l(earth, 7, 33, 9, 33, 92) +
    l(wood, 7, 29, 25, 6, 96) +
    l(wood, 7, 38, 25, 62, 96) +
    r(26, 1, 14, 16, wood, 3) +
    r(2, 13, 64, 55, earth, 2) +
    r(2, 10, 63, 54, white, 2) +
    r(6, 14, 55, 46, orange) +
    r(6, 14, 55, 9, rose) +
    d(43, 31, 10, white) +
    p(sea, 6, 44, 20, 25, 32, 41, 44, 35, 61, 50, 61, 60, 6, 60) +
    p(white, 14, 33, 20, 25, 26, 33, 20, 31) +
    p(teal, 6, 39, 19, 43, 30, 52, 45, 43, 61, 48, 61, 60, 6, 60) +
    p(ice, 33, 47, 39, 47, 30, 52, 42, 55, 49, 60, 36, 60, 24, 54) +
    plank(1, 65, 66) +
    r(27, 7, 14, 7, gold, 1) +
    rivet(34, 10, earth) +
    l(ink, 8, 57, 39, 95, 65) +
    l(red, 5, 74, 51, 95, 65) +
    l(chrome, 8, 59, 40, 70, 48) +
    b(ink, 'M43 33Q48 39 50 45Q59 49 65 43Q59 34 43 33Z') +
    p(ice, 43, 33, 55, 34, 51, 40),
)

// The long rod bends toward the catch. The taut line has a two-tone bobber.
prop(
  'fishing-rod',
  t(ice, 3, 'M12 22L14 66') +
    t(ink, 6.5, 'M13 22Q38 -3 77 49L97 66') +
    t(orange, 4, 'M13 20Q38 -5 77 47') +
    l(wood, 9, 81, 51, 96, 64) +
    l(cream, 3, 82, 49, 94, 60) +
    d(73, 55, 10, ink) +
    d(73, 55, 7, steel) +
    d(73, 55, 3, ice) +
    l(gold, 3, 73, 55, 66, 63) +
    d(65, 64, 3, gold) +
    d(14, 44, 6.7, red) +
    b(white, 'M7 44H21Q20 51 14 51Q8 51 7 44Z') +
    p(teal, 19, 85, 11, 94, 26, 93, 32, 98, 33, 82) +
    b(sky, 'M14 58Q-6 74 16 89Q30 92 30 75Q28 61 14 58Z') +
    b(aqua, 'M14 58Q8 78 24 88Q34 73 14 58Z') +
    d(15, 67, 4.2, white) +
    d(14, 67, 2.3, ink) +
    p(teal, 18, 75, 30, 70, 27, 81) +
    l(ice, 3, 4, 84, 1, 79) +
    l(ice, 3, 37, 81, 42, 74) +
    o(47, 91, 5, 2, ice),
  sports,
)

// Bowed pages, stitched red covers, page ribbons and a small illustration.
prop(
  'open-book',
  mirror(
    b(wine, 'M2 27Q29 23 50 37V80Q25 68 2 73Z') +
      b(red, 'M1 25Q26 20 50 34V76Q30 65 1 69Z') +
      b(sand, 'M5 22Q29 19 50 31V73Q30 61 5 66Z') +
      b(white, 'M7 19Q33 16 50 30V70Q32 56 7 62Z') +
      b(cream, 'M39 23L50 30V70Q44 65 39 64Z') +
      t(wood, 2.8, 'M13 51Q26 49 37 53M13 56Q20 55 30 57'),
  ) +
    l(wood, 2.8, 50, 31, 50, 69) +
    r(12, 27, 22, 17, sky, 2) +
    d(27, 33, 4, white) +
    p(teal, 12, 43, 19, 33, 27, 41, 32, 39, 34, 44) +
    repeat(4, (i) => l(steel, 2.8, 63, 33 + i * 5, 84, 30 + i * 5)) +
    p(red, 76, 59, 85, 58, 85, 80, 80, 75, 76, 81),
)

// Press camera with a flash burst outside the face area and a reflected lens.
prop(
  'camera',
  r(13, 39, 79, 13, ink, 4) +
    r(19, 34, 17, 10, white, 3) +
    p(steel, 31, 44, 38, 31, 59, 31, 65, 44) +
    r(42, 35, 14, 7, ink, 1) +
    r(4, 42, 94, 42, ink, 6) +
    r(4, 42, 94, 13, chrome, 4) +
    r(6, 49, 90, 6, white) +
    r(78, 52, 16, 31, night, 3) +
    r(80, 55, 5, 24, steel, 2) +
    r(11, 60, 14, 9, steel, 1) +
    r(13, 62, 10, 4, gold, 1) +
    d(84, 47, 3, red) +
    d(53, 64, 24, ink) +
    d(53, 64, 21, chrome) +
    d(53, 64, 18, night) +
    d(53, 64, 14, ink) +
    d(53, 64, 11, sea) +
    d(56, 66, 7, sky) +
    d(48, 59, 4.5, ice) +
    d(59, 70, 2.7, white) +
    star(13, 26, 15, gold, 8, 0.55) +
    glint(13, 26, 1.5, white),
)

// An open pair of ropes. The board meets the rider at about y = 0.74.
prop(
  'swing',
  b(earth, 'M0 8L24 4L57 8L91 3L100 11L59 17L27 14L0 19Z') +
    t(wood, 5, 'M4 11L25 8L57 11L93 7') +
    mirror(
      l(cream, 4, 13, 12, 13, 84) +
        l(earth, 1.8, 15, 14, 15, 76) +
        r(8, 7, 10, 11, gold, 3) +
        r(8, 75, 10, 12, gold, 3) +
        r(9, 84, 8, 9, earth, 3) +
        p(green, 13, 13, 24, 14, 32, 25, 20, 23) +
        p(lime, 13, 14, 4, 17, 0, 26, 10, 23),
    ) +
    r(4, 78, 92, 10, earth, 4) +
    r(4, 76, 92, 7, orange, 3) +
    r(8, 76, 84, 3, cream, 1) +
    mirror(rivet(13, 80, ink) + l(wood, 4, 12, 88, 10, 96) + l(wood, 3, 15, 88, 18, 95)),
  sports,
)

// The hoop and ball form one action target. A gap separates ball and rim.
const basketball = (x, y, z) =>
  d(x, y, z, ink) +
  d(x, y, z - 1.7, orange) +
  l(rust, 2.8, x - z + 2, y, x + z - 2, y) +
  l(rust, 2.6, x, y - z + 1, x, y + z - 1) +
  t(
    rust,
    2.4,
    'M' + (x - z * 0.76) + ' ' + (y - z * 0.72) + 'q' + z * 0.75 + ' ' + z * 0.68 + ' 0 ' + z * 1.42,
  )
prop(
  'hoop',
  l(night, 9, 12, 92, 12, 23, 33, 23) +
    r(2, 90, 43, 9, night, 4) +
    r(6, 90, 35, 3, chrome) +
    r(7, 3, 47, 41, red, 4) +
    r(11, 7, 39, 33, white, 2) +
    r(20, 18, 24, 20, red, 1) +
    r(23, 21, 18, 15, ice) +
    p('583453', 20, 39, 65, 39, 56, 62, 30, 62) +
    repeat(
      4,
      (i) => l(white, 2.4, 23 + 10 * i, 40, 35 + 7 * i, 62) + l(white, 2.4, 32 + 10 * i, 40, 30 + 7 * i, 62),
    ) +
    l(white, 2.5, 29, 60, 58, 60) +
    r(18, 35, 51, 7, red, 3) +
    r(19, 35, 48, 3, orange, 1) +
    l(white, 3, 83, 32, 97, 34) +
    l(gold, 4, 86, 25, 98, 25) +
    basketball(76, 18, 15.5),
  sports,
)

const soccer = (x, y, z) =>
  d(x, y, z, ink) +
  d(x, y, z - 1.6, white) +
  ngon(x, y, z * 0.43, ink, 5, -90) +
  repeat(5, (i) =>
    spin(
      i * 72,
      x,
      y,
      p(ink, x - 5, y - z + 2, x, y - z + 7, x + 5, y - z + 2, x, y - z) +
        l(ink, 1.9, x, y - z * 0.36, x, y - z * 0.8),
    ),
  )
prop(
  'soccer-goal',
  p('256886', 4, 20, 67, 20, 56, 66, 3, 66) +
    repeat(6, (i) => l(ice, 2, 6 + 11 * i, 21, 3 + 10 * i, 65)) +
    repeat(4, (i) => l(ice, 2, 4, 29 + 9 * i, 65 - i * 2, 29 + 9 * i)) +
    l(white, 5, 4, 67, 5, 18, 70, 18, 70, 67) +
    l(chrome, 4, 5, 67, 12, 77, 78, 77, 70, 67) +
    l(white, 3, 75, 60, 99, 59) +
    l(gold, 4, 69, 69, 94, 72) +
    l(white, 3, 73, 49, 91, 43) +
    soccer(58, 55, 18),
  sports,
)

// A tensioned oval string bed, with bright grip tape and a spinning ball.
prop(
  'tennis-racket',
  spin(
    -54,
    33,
    34,
    l(sea, 6, 14, 47, 33, 81, 52, 47) +
      l(orange, 10, 33, 76, 33, 110) +
      repeat(4, (i) => l(white, 3, 29, 82 + 7 * i, 37, 79 + 7 * i)) +
      r(26, 108, 14, 5, ink, 2) +
      o(33, 34, 26, 31, sea) +
      o(33, 34, 23, 29, sky) +
      o(33, 34, 19, 25, '23395a') +
      repeat(5, (i) => l(ice, 2, 19 + i * 7, 16, 19 + i * 7, 52)) +
      repeat(6, (i) => l(ice, 2, 16, 16 + i * 7, 50, 16 + i * 7)) +
      t(white, 3, 'M11 22Q14 10 25 7'),
  ) +
    l(white, 3, 23, 61, 31, 65) +
    l(gold, 3, 20, 68, 29, 74) +
    d(16, 54, 14, pine) +
    d(16, 53, 13, lime) +
    t(white, 3, 'M5 45Q14 57 26 47M8 64Q16 54 25 61'),
  sports,
)

prop(
  'baseball-bat',
  t(white, 3, 'M34 16Q61 18 78 35') +
    t(gold, 3.5, 'M58 14Q68 14 84 31') +
    b(earth, 'M11 35Q17 27 25 32L89 76L93 81L88 85L12 52Q4 44 11 35Z') +
    b(sand, 'M10 35Q16 26 25 30L71 64L68 72L10 48Q6 42 10 35Z') +
    l(cream, 4, 16, 33, 52, 55) +
    l(ink, 9, 69, 68, 93, 81) +
    repeat(3, (i) => l(orange, 2.8, 74 + 7 * i, 68 + 4 * i, 70 + 7 * i, 75 + 4 * i)) +
    l(ink, 6, 96, 77, 90, 86) +
    star(20, 31, 20, gold, 7, 0.57) +
    d(22, 23, 16, ink) +
    d(22, 23, 14.5, white) +
    t(red, 2.8, 'M12 13Q23 19 13 33M31 12Q21 22 32 34'),
  sports,
)

// Brass horn, bright valves and a dark crook, all readable at 48 rows.
prop(
  'saxophone',
  l(ink, 6, 85, 28, 69, 23, 66, 19) +
    t(rust, 14, 'M68 20Q46 15 53 38L64 68Q70 90 48 90Q23 89 22 55') +
    t(gold, 10, 'M68 18Q46 13 52 37L62 69Q69 85 48 85Q29 85 27 54') +
    b(orange, 'M3 38Q20 52 19 71L34 70Q30 53 39 37Z') +
    o(21, 38, 20, 8, gold) +
    o(21, 38, 16, 5, rust) +
    o(20, 40, 12, 2, wine) +
    t(cream, 3, 'M53 28Q54 13 67 17M26 54L30 67M39 84Q48 89 55 85') +
    l(rust, 4, 45, 40, 56, 74) +
    repeat(4, (i) => d(46 + 2.9 * i, 40 + i * 9, 4.8, ink) + d(45 + 2.9 * i, 39 + i * 9, 3.4, white)) +
    d(68, 19, 5, gold) +
    l(ink, 6, 76, 24, 92, 28) +
    glint(19, 13, 1, gold),
  music,
)

prop(
  'trumpet',
  t(rust, 9, 'M34 47H75Q88 47 88 61Q88 76 73 76H42Q27 76 27 64Q27 56 36 56H59') +
    t(gold, 5, 'M35 45H75Q87 45 87 60Q87 73 73 73H42Q28 73 28 63Q28 55 36 55H59') +
    l(gold, 8, 42, 46, 95, 46) +
    l(cream, 3, 43, 43, 91, 43) +
    r(94, 40, 6, 12, chrome, 2) +
    b(gold, 'M12 21Q23 38 52 41V50Q20 52 13 69Z') +
    p(orange, 10, 60, 45, 47, 45, 52, 15, 68) +
    o(13, 45, 12, 26, orange) +
    o(13, 45, 9, 22, rust) +
    o(15, 45, 6, 18, wine) +
    t(cream, 3, 'M14 20Q24 25 30 32') +
    repeat(
      3,
      (i) =>
        r(45 + i * 12, 35, 7, 29, orange, 2) +
        r(46 + i * 12, 35, 3, 24, cream, 1) +
        l(steel, 3, 48 + 12 * i, 30, 48 + 12 * i, 35) +
        r(43 + 12 * i, 26, 11, 6, white, 2),
    ),
  music,
)

// A shared outline, scaled independently for the violin and the upright cello.
const strings =
  b(
    rust,
    'M43 27Q29 26 25 40Q23 47 31 52Q35 60 27 63Q13 68 16 83Q18 99 50 99Q82 99 84 83Q87 68 73 63Q65 60 69 52Q77 47 75 40Q71 26 57 27Z',
  ) +
  b(
    orange,
    'M41 29Q26 31 28 43Q30 49 35 52Q40 60 30 66Q17 70 20 82Q25 95 50 95Q76 95 80 82Q83 70 70 66Q60 60 65 52Q70 49 72 43Q74 31 59 29Z',
  ) +
  mirror(t(wine, 3.8, 'M40 54Q33 55 39 64Q40 73 34 72')) +
  r(45, 0, 10, 58, ink, 3) +
  r(41, 2, 18, 11, rust, 3) +
  mirror(l(ink, 4, 40, 18, 48, 18)) +
  p(ink, 40, 82, 60, 82, 53, 97, 47, 97) +
  l(cream, 3, 50, 8, 50, 80) +
  r(42, 68, 16, 4, cream, 2) +
  t(cream, 4, 'M23 78Q21 84 30 88')
prop(
  'violin',
  group('translate(53 56) rotate(-80) scale(.8) translate(-50 -50)', strings) +
    l(ink, 4, 31, 14, 68, 84) +
    l(white, 3, 36, 12, 73, 81) +
    l(earth, 6, 62, 71, 70, 85),
  music,
)

prop(
  'drink',
  l(ink, 8, 44, 34, 58, 10, 81, 10) +
    l(red, 5, 44, 34, 58, 10, 81, 10) +
    p(red, 14, 33, 77, 33, 69, 96, 24, 96) +
    p(white, 21, 40, 31, 40, 39, 96, 30, 96) +
    p(white, 46, 35, 57, 35, 53, 96, 45, 96) +
    p(white, 65, 35, 74, 35, 64, 96, 57, 96) +
    p(rose, 36, 96, 68, 96, 71, 78, 64, 88) +
    r(10, 25, 71, 13, chrome, 5) +
    r(14, 20, 63, 12, white, 5) +
    r(10, 29, 71, 5, ice, 2) +
    d(44, 62, 15, red) +
    d(44, 62, 12, white) +
    star(44, 62, 8, orange),
  kitchen,
)

prop(
  'sawbench',
  mirror(l(earth, 8, 20, 57, 11, 87) + l(wood, 8, 11, 57, 22, 86)) +
    r(1, 51, 98, 16, earth, 2) +
    r(2, 49, 96, 11, sand, 2) +
    l(wood, 2.5, 8, 56, 44, 56) +
    o(28, 53, 6, 2, wood) +
    r(60, 50, 3, 16, ink) +
    r(75, 50, 3, 16, ink) +
    p(steel, 24, 41, 69, 24, 81, 40, 49, 58) +
    p(chrome, 26, 40, 68, 24, 76, 37, 44, 54) +
    repeat(6, (i) => p(ice, 46 + i * 5, 52 - i * 2.6, 51 + i * 5, 56 - i * 2.6, 53 + i * 5, 47 - i * 2.6)) +
    b(red, 'M61 23L84 9Q91 6 94 16L98 35Q100 42 91 44L73 46Z') +
    p(ink, 73, 25, 86, 17, 90, 31, 80, 35) +
    rivet(71, 34) +
    p(gold, 53, 69, 64, 70, 58, 74) +
    p(sand, 68, 77, 75, 80, 64, 81),
)

prop(
  'soup-pot',
  mirror(r(1, 46, 18, 13, ink, 5) + r(4, 49, 10, 6, chrome, 2)) +
    l(earth, 7, 61, 55, 86, 15) +
    l(sand, 3, 60, 54, 85, 14) +
    o(87, 14, 6, 8, wood) +
    b(rose, 'M12 43L17 77Q18 85 50 86Q81 86 83 77L88 43Z') +
    b(red, 'M13 46L18 73Q22 79 46 79H67L79 76L84 46Z') +
    o(50, 43, 39, 10, chrome) +
    o(50, 43, 34, 7, rust) +
    o(50, 45, 33, 5, gold) +
    o(38, 43, 7, 3, white) +
    p(green, 52, 42, 62, 40, 60, 46, 53, 46) +
    d(30, 46, 3, red) +
    t(white, 4, 'M23 58L25 69Q25 72 34 72') +
    clouds(20, 30) +
    clouds(34, 26) +
    clouds(65, 30),
  kitchen,
)

// Spiral-bound notebook, turned corner and diagonal pencil over a written line.
prop(
  'notebook',
  p(sea, 8, 36, 75, 36, 87, 80, 1, 80) +
    p(sky, 8, 33, 75, 33, 87, 76, 1, 76) +
    p(white, 12, 30, 71, 30, 81, 70, 6, 70) +
    p(chrome, 64, 70, 78, 59, 81, 70) +
    repeat(7, (i) => d(15 + 8 * i, 35, 2.3, ink) + l(steel, 2.5, 15 + 8 * i, 28, 15 + 8 * i, 35)) +
    l(pink, 2, 23, 39, 20, 68) +
    repeat(3, (i) => l(chrome, 1.9, 11, 46 + i * 8, 69, 46 + i * 8)) +
    t(sea, 2.8, 'M25 45L29 41L34 45L40 42L42 45L47 43M24 54L30 50L36 53L46 51M23 61L29 58L32 62L38 59') +
    p(earth, 40, 61, 49, 48, 57, 56) +
    p(ink, 40, 61, 44, 54, 47, 59) +
    l(gold, 10, 52, 52, 88, 19) +
    l(cream, 3, 49, 50, 84, 18) +
    l(ink, 10, 81, 23, 86, 19) +
    l(red, 11, 87, 18, 93, 12),
)

// Stage microphone. The centre of the grille meets a turned performer.
prop(
  'microphone',
  t(rose, 4, 'M54 43Q37 54 49 65T29 83Q6 83 11 73') +
    l(ink, 7, 42, 47, 42, 92) +
    l(chrome, 3, 41, 51, 41, 91) +
    o(42, 93, 26, 6, ink) +
    r(22, 90, 40, 5, steel, 2) +
    l(ink, 6, 42, 47, 61, 32) +
    l(chrome, 3, 44, 45, 61, 32) +
    d(43, 47, 6, ink) +
    d(43, 47, 3, white) +
    spin(
      31,
      63,
      24,
      r(46, 3, 34, 45, night, 13) +
        r(48, 2, 30, 40, chrome, 11) +
        r(52, 3, 21, 35, ice, 9) +
        repeat(4, (i) => r(48, 10 + i * 7, 31, 3.3, ink, 1.5)) +
        r(61, 4, 5, 34, white, 2) +
        r(52, 38, 22, 7, red, 2),
    ) +
    glint(22, 24, 1, gold) +
    glint(15, 47, 0.57, white),
  music,
)

// Exercise. The open horizontal gap keeps a raised bar clear of the eyes.
prop(
  'barbell',
  r(1, 46, 98, 9, night, 3) +
    r(2, 46, 96, 4, chrome, 1) +
    mirror(
      repeat(3, (i) => r(32 + 4 * i, 46, 2, 8, steel, 1)) +
        r(5, 39, 9, 24, ink, 3) +
        r(7, 39, 5, 18, steel, 2) +
        r(13, 32, 12, 37, ink, 3) +
        r(15, 32, 8, 34, red, 3) +
        r(16, 34, 3, 26, pink, 1.5) +
        r(24, 38, 7, 26, night, 2) +
        r(25, 38, 4, 24, gold, 1) +
        r(10, 47, 4, 7, white, 1),
    ),
  sports,
)

prop(
  'skipping-rope',
  t(rose, 5, 'M18 41C-6 67 11 94 49 94C88 94 106 67 82 41') +
    t(gold, 3, 'M18 42C-3 67 12 92 49 92C86 92 103 67 82 42') +
    mirror(
      l(ink, 9, 15, 42, 27, 53) +
        l(aqua, 6, 15, 41, 27, 52) +
        d(16, 41, 3.5, white) +
        t(white, 3.2, 'M4 38Q8 20 23 15M3 58Q4 74 12 79') +
        l(gold, 3, 12, 7, 22, 3),
    ),
  sports,
)

// Seen in side view, skis have offset curved noses and crossed poles.
prop(
  'skis',
  l(steel, 3, 23, 23, 37, 74) +
    l(ink, 6, 22, 22, 25, 32) +
    l(ink, 3, 29, 68, 39, 66) +
    l(chrome, 3, 79, 23, 68, 74) +
    l(red, 6, 79, 22, 76, 32) +
    l(ink, 3, 64, 66, 74, 68) +
    b(sea, 'M7 55Q15 62 24 62H99V69H19Q10 69 7 55Z') +
    t(ice, 3, 'M10 57Q15 63 21 63H97') +
    b(rose, 'M1 64Q5 70 17 70H93V79H15Q2 78 1 64Z') +
    t(red, 4, 'M4 68Q9 72 19 72H92') +
    p(white, 17, 71, 22, 71, 26, 77, 21, 77) +
    p(white, 26, 71, 31, 71, 35, 77, 30, 77) +
    r(73, 72, 15, 3, gold, 1),
  sports,
)

// A taut line, curling tail and three asymmetric bows tell the kite apart.
prop(
  'kite',
  t(white, 3.5, 'M34 33Q44 74 95 77') +
    t(ink, 3.5, 'M33 61Q31 73 18 78T34 97') +
    p(ink, 2, 27, 30, 1, 65, 21, 35, 66) +
    p(red, 5, 27, 29, 5, 33, 33) +
    p(gold, 29, 5, 61, 22, 33, 33) +
    p(aqua, 5, 27, 33, 33, 35, 61) +
    p(sea, 33, 33, 61, 22, 35, 61) +
    l(white, 2.5, 29, 5, 35, 61) +
    l(cream, 2.7, 6, 27, 61, 22) +
    p(red, 21, 63, 39, 72, 35, 59, 21, 75) +
    p(gold, 10, 72, 22, 86, 27, 76, 6, 82) +
    p(aqua, 18, 85, 29, 96, 34, 87, 15, 96) +
    l(earth, 8, 90, 74, 97, 81) +
    l(sand, 3, 91, 72, 98, 79),
  sports,
)

prop(
  'baking',
  o(44, 83, 43, 7, steel) +
    r(38, 76, 12, 13, chrome, 2) +
    o(44, 77, 43, 7, white) +
    r(8, 44, 71, 33, earth, 5) +
    r(8, 50, 71, 9, sand) +
    r(8, 61, 71, 7, pink) +
    r(8, 68, 71, 5, sand) +
    o(43, 44, 36, 10, white) +
    b(
      white,
      'M8 43Q9 59 18 55Q22 50 25 55Q32 60 35 52Q38 46 44 56Q53 64 55 51Q60 49 64 54Q70 60 72 51L79 44Z',
    ) +
    repeat(3, (i) => d(18 + i * 16, 40, 6.3, red) + d(16 + i * 16, 38, 2, white)) +
    p(steel, 60, 42, 64, 31, 71, 36) +
    p(ice, 62, 30, 76, 9, 95, 24, 70, 37) +
    p(pink, 73, 14, 90, 28, 84, 31, 70, 20) +
    p(white, 76, 9, 80, 18, 93, 23, 97, 10),
  kitchen,
)

prop(
  'watering-can',
  b(pine, 'M8 51Q21 47 27 58Q31 43 46 45Q45 60 30 62Q29 67 27 78H23Q25 68 21 63Q7 62 8 51Z') +
    p(lime, 10, 51, 22, 57, 23, 61, 14, 58) +
    p(green, 29, 58, 43, 45, 38, 55) +
    p(rust, 7, 74, 44, 74, 39, 96, 13, 96) +
    r(5, 69, 41, 9, orange, 3) +
    r(11, 79, 13, 5, sand, 2) +
    spin(
      -24,
      71,
      34,
      t(teal, 7, 'M78 23Q96 15 97 33Q96 46 80 45') +
        p(teal, 54, 39, 36, 21, 32, 25, 58, 56) +
        l(ice, 9, 31, 28, 39, 19) +
        r(50, 16, 37, 39, teal, 5) +
        r(50, 16, 29, 34, aqua, 5) +
        o(68, 16, 19, 6, ice) +
        o(68, 16, 14, 4, teal) +
        l(ice, 3, 55, 27, 55, 40),
    ) +
    repeat(
      3,
      (i) => l(sky, 3, 34 + 5 * i, 34 + i * 2, 26 + 5 * i, 40 + i * 2) + d(22 + 6 * i, 43 + i * 2, 2.5, ice),
    ),
)

// A laboratory bench. Bright liquid silhouettes stay separate at small sizes.
prop(
  'chemistry',
  r(1, 77, 98, 9, earth, 2) +
    r(1, 76, 98, 5, sand, 2) +
    b(white, 'M12 22H27V41L39 66Q42 76 35 76H6Q-2 76 2 67L12 41Z') +
    r(9, 19, 21, 6, chrome, 2) +
    p(ice, 16, 25, 23, 25, 23, 42, 16, 46) +
    b(aqua, 'M13 49Q20 44 28 52L36 69Q37 73 31 73H8Q3 73 6 68Z') +
    d(20, 60, 4, white) +
    d(27, 68, 2.4, ice) +
    d(12, 68, 2.7, white) +
    d(18, 36, 2, sky) +
    d(28, 12, 4, white) +
    d(19, 8, 2, aqua) +
    r(49, 43, 17, 30, chrome, 3) +
    r(46, 39, 23, 6, white, 2) +
    r(52, 51, 11, 18, rose, 2) +
    d(81, 62, 17, white) +
    r(74, 29, 14, 34, white) +
    r(72, 26, 18, 6, chrome, 3) +
    b(violet, 'M66 60Q70 56 80 60T94 58Q99 75 81 75Q68 75 66 60Z') +
    d(85, 67, 3, lilac) +
    d(81, 48, 3, pink) +
    d(90, 15, 4, violet),
)

prop(
  'telescope',
  l(ink, 6, 47, 38, 47, 93) +
    l(steel, 6, 47, 42, 19, 96) +
    l(steel, 6, 47, 42, 73, 96) +
    l(ink, 4, 33, 67, 62, 67) +
    d(47, 44, 11, ink) +
    d(47, 44, 6, chrome) +
    spin(
      20,
      47,
      31,
      r(43, 23, 39, 19, night, 3) +
        r(48, 21, 33, 13, sky, 3) +
        r(70, 21, 8, 20, gold) +
        r(77, 27, 18, 11, chrome, 3) +
        r(93, 23, 7, 19, ink, 2) +
        r(6, 15, 50, 33, sea, 5) +
        r(7, 14, 48, 26, sky, 5) +
        r(46, 14, 7, 33, night, 2) +
        r(15, 17, 31, 5, ice, 2) +
        o(9, 30, 9, 19, night) +
        o(7, 31, 6, 14, ice) +
        o(6, 29, 4, 10, aqua),
    ) +
    glint(29, 53, 0.7, gold),
)

const platter = (x, y) =>
  o(x, y, 17, 11, ink) +
  o(x, y - 1, 15, 9, steel) +
  o(x, y - 1, 13, 8, night) +
  o(x, y - 1, 6, 4, pink) +
  d(x, y - 1, 1.7, ice) +
  l(white, 2.1, x - 9, y - 7, x - 14, y - 2) +
  l(chrome, 2.4, x + 16, y - 8, x + 12, y + 1, x + 7, y + 4)
prop(
  'turntables',
  p(ink, 2, 58, 8, 28, 92, 28, 98, 58, 98, 72, 2, 72) +
    p(night, 2, 58, 8, 28, 92, 28, 98, 58) +
    r(3, 58, 94, 6, sea, 1) +
    r(4, 58, 92, 3, aqua, 1) +
    mirror(platter(24, 43) + r(9, 64, 25, 5, night, 2) + repeat(3, (i) => r(12 + i * 7, 65, 4, 3, aqua))) +
    r(42, 31, 16, 25, ink, 1) +
    repeat(
      3,
      (i) => l(chrome, 1.8, 45 + i * 5, 37, 45 + i * 5, 52) + r(43 + i * 5, 39 + (i % 2) * 6, 5, 4, gold, 1),
    ) +
    d(45, 34, 2, red) +
    d(54, 34, 2, aqua),
  music,
)

prop(
  'magic-wand',
  t(violet, 6, 'M68 72Q35 84 13 61Q-10 28 35 21') +
    t(lilac, 3, 'M68 70Q35 82 13 59Q-8 28 35 21') +
    l(ink, 10, 36, 32, 93, 86) +
    l(violet, 6, 36, 32, 93, 86) +
    l(white, 3, 44, 37, 88, 80) +
    l(gold, 10, 83, 77, 94, 86) +
    star(34, 30, 27, orange, 5, 0.54, -107) +
    star(34, 28, 22, gold, 5, 0.57, -107) +
    star(34, 28, 12, white, 5, 0.54, -107) +
    glint(68, 13, 1.25, pink) +
    glint(65, 38, 0.8, white) +
    glint(16, 79, 1.08, gold) +
    glint(39, 93, 0.75, pink) +
    d(80, 51, 4, violet) +
    d(12, 9, 3, ice),
)

prop(
  'sweeping-broom',
  l(earth, 7, 35, 67, 94, 6) +
    l(sand, 3, 36, 64, 93, 5) +
    l(red, 9, 83, 17, 94, 6) +
    b(orange, 'M33 48Q20 55 14 63Q10 74 1 75L14 84L19 79L16 86L37 94Q52 78 47 60Z') +
    p(gold, 31, 54, 6, 73, 15, 78, 38, 57, 16, 83, 23, 86, 43, 62, 28, 88, 35, 91, 46, 65) +
    l(rose, 9, 30, 50, 49, 64) +
    l(red, 4, 31, 47, 50, 61) +
    l(cream, 4, 37, 51, 44, 56) +
    t(chrome, 4, 'M45 94H71Q81 89 75 84Q69 78 64 84M54 75Q65 72 62 66'),
)

prop(
  'grill',
  l(ink, 5, 29, 50, 59, 91) +
    l(ink, 5, 57, 50, 26, 92) +
    l(steel, 5, 43, 59, 43, 92) +
    l(chrome, 4, 29, 82, 55, 82) +
    wheel(58, 91, 8) +
    wheel(25, 91, 8) +
    b(rose, 'M7 33Q13 64 43 64Q74 64 80 33Z') +
    b(red, 'M8 34Q16 58 43 57Q69 56 77 34Z') +
    o(43, 34, 37, 11, chrome) +
    o(43, 34, 34, 8, ink) +
    repeat(6, (i) => l(steel, 1.7, 24 + i * 8, 28, 18 + i * 8, 40)) +
    l(ink, 6, 80, 35, 96, 35) +
    l(ink, 6, 4, 35, 8, 35) +
    o(31, 31, 11, 6, earth) +
    l(orange, 3, 25, 28, 30, 34) +
    l(orange, 3, 32, 27, 37, 34) +
    l(earth, 8, 43, 35, 65, 32) +
    l(orange, 4, 42, 34, 64, 31) +
    clouds(22, 19, white) +
    clouds(38, 22, ice) +
    clouds(54, 18, white),
  kitchen,
)

prop(
  'cello',
  group('translate(48 48) rotate(9) scale(.83) translate(-50 -50)', strings) +
    r(39, 88, 5, 11, ink, 2) +
    l(white, 3, 4, 52, 92, 66) +
    l(earth, 4, 4, 57, 94, 71) +
    l(ink, 6, 79, 68, 94, 71),
  music,
)

prop(
  'accordion',
  p(wine, 17, 22, 73, 35, 75, 67, 16, 77) +
    repeat(
      7,
      (i) =>
        l(ink, 5, 25 + 7 * i, 26 + i * 1.8, 25 + 7 * i, 73 - i * 1.5) +
        l(red, 3, 23 + 7 * i, 26 + i * 1.8, 23 + 7 * i, 73 - i * 1.5),
    ) +
    r(1, 17, 22, 64, ink, 5) +
    r(2, 18, 18, 60, red, 4) +
    repeat(7, (i) => r(3, 21 + 8 * i, 15, 7, white, 1)) +
    [0, 1, 3, 4, 5].map((i) => r(2, 26 + i * 8, 9, 4, ink, 1)).join('') +
    r(70, 26, 28, 50, ink, 5) +
    r(72, 27, 24, 44, red, 4) +
    r(74, 30, 5, 38, orange, 2) +
    repeat(6, (i) => d(83, 34 + i * 6, 2, white) + d(90, 37 + i * 6, 2, white)) +
    p(gold, 42, 46, 50, 51, 42, 56, 34, 51) +
    d(42, 51, 2.5, white),
  music,
)
if (order !== poses.length) throw Error('Missing action art')
