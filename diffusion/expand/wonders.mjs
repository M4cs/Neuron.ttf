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

// A selection of high-detail illustrations for single-word prompts.
const treasure = (name, body, where = 'castle') => add(name, body, 'Objects', where, 1)
const object = (name, body, where = 'room') => add(name, body, 'Objects', where, 1)
const trip = (name, body, where = 'sky', h = 1) => add(name, body, 'Travel & Places', where, 1, h)
const arc = (x, y, a, h, c, w) => t(c, w, 'M' + x + ' ' + y + 'q' + a + ' ' + h + ' ' + 2 * a + ' 0')
const blush = m(e(26, 60, 6, 3, pink))
const joy = pair(32, 49, 5) + arc(44, 60, 6, 7, ink, 3)
const coin = (x, y) => e(x, y, 7, 5, gold) + e(x, y - 1, 4, 3, white)
const hinges = r(13, 42, 10, 45, gold, 1) + r(77, 42, 10, 45, gold, 1)
const lid =
  b(earth, 'M6 46V26Q6 12 21 12H79Q94 12 94 26V46Z') +
  r(4, 9, 92, 6, gold, 3) +
  r(13, 18, 74, 22, ink, 4) +
  m(r(6, 17, 7, 30, gold))
const box =
  r(6, 46, 88, 43, earth, 6) +
  r(8, 50, 84, 13, wood, 3) +
  r(8, 66, 84, 13, wood, 3) +
  r(5, 79, 90, 8, rust, 2) +
  hinges +
  r(4, 41, 92, 9, cream, 2) +
  r(38, 43, 24, 23, gold, 3) +
  d(50, 51, 5, ink) +
  r(48, 51, 4, 9, ink)
treasure(
  'treasure-chest|chest of gold|treasure|gold chest|pirate chest|loot chest|loot',
  lid +
    repeat(5, (i) => coin(21 + i * 14, 36)) +
    repeat(3, (i) => coin(28 + i * 14, 28)) +
    p(aqua, 55, 27, 62, 22, 73, 22, 79, 30, 68, 42) +
    s(24, 14, 13, white, 4, 0.27) +
    box +
    s(83, 65, 11, white, 4, 0.3),
)
treasure(
  'mimic-chest|mimic|monster chest',
  lid +
    r(9, 20, 82, 24, ink) +
    m(p(gold, 16, 23, 39, 28, 31, 34, 21, 32)) +
    box +
    r(8, 40, 84, 28, ink, 4) +
    repeat(6, (i) => p(white, 12 + i * 13, 40, 24 + i * 13, 40, 18 + i * 13, 53)) +
    b(red, 'M45 66Q52 48 73 64V82Q69 94 58 85L53 66Z') +
    l(rose, 3, 59, 62, 63, 76),
)
const blade =
  p(chrome, 20, 62, 71, 11, 94, 5, 89, 29, 38, 79) +
  p(ice, 20, 62, 71, 11, 94, 5, 29, 70) +
  p(white, 26, 55, 71, 11, 91, 6, 66, 23)
treasure(
  'sword|blade|longsword|broadsword|knight sword|long sword|steel sword|excalibur',
  l(earth, 12, 9, 91, 32, 68) +
    l(gold, 4, 14, 76, 25, 88) +
    blade +
    l(gold, 9, 13, 48, 54, 89) +
    p(rust, 28, 71, 38, 80, 23, 82) +
    ng(33, 68, 12, orange, 4) +
    ng(33, 68, 7, aqua, 4) +
    d(10, 90, 8, gold) +
    s(63, 35, 12, white, 4, 0.24),
)
treasure(
  'knight|helmet|knight helmet|suit of armor|armor|armour|paladin|medieval knight',
  b(rose, 'M43 27Q37 2 66 3Q100 4 85 37L72 25Q79 8 58 21L56 32Z') +
    b(red, 'M41 26Q32 1 63 2Q91 1 89 28Q79 8 59 14L52 31Z') +
    r(43, 17, 14, 18, gold, 3) +
    b(steel, 'M13 51Q16 23 49 23Q83 23 87 51L78 81L49 96L20 81Z') +
    b(chrome, 'M15 48Q21 23 49 23L49 49Z') +
    p(ink, 12, 43, 49, 50, 88, 43, 83, 64, 49, 76, 16, 62) +
    m(l(aqua, 4, 23, 52, 39, 56)) +
    p(chrome, 13, 55, 50, 63, 87, 55, 79, 79, 50, 96, 21, 79) +
    p(ice, 13, 55, 50, 63, 50, 96, 21, 79) +
    repeat(5, (i) => r(27 + i * 10, 66, 5, 12 + 4 * (2 - Math.abs(i - 2)), night, 2)) +
    l(gold, 6, 50, 25, 50, 60) +
    m(d(15, 49, 6, gold)),
)
treasure(
  'wizard-hat|witch hat|witches hat|magic hat|sorcerer hat|wizard cap',
  e(50, 77, 48, 14, grape) +
    e(50, 73, 48, 12, violet) +
    b(violet, 'M17 75Q38 53 39 25Q46 5 85 4L67 27L84 74Q50 85 17 75Z') +
    p(grape, 58, 37, 67, 27, 84, 74, 50, 78) +
    b(ink, 'M25 63Q50 69 76 58L82 71Q45 82 19 73Z') +
    r(41, 61, 21, 16, gold, 2) +
    r(47, 65, 9, 8, grape) +
    s(51, 33, 12, cream) +
    s(39, 52, 6, white, 4),
)
const helmet =
  r(7, 27, 86, 57, steel, 23) +
  r(12, 8, 76, 81, ice, 34) +
  m(r(4, 41, 13, 24, orange, 5)) +
  r(17, 27, 66, 47, night, 20) +
  r(20, 26, 60, 43, gold, 19) +
  b(orange, 'M24 58Q51 36 79 34V51Q74 77 35 66Z') +
  t(white, 6, 'M29 43Q31 33 46 33') +
  r(25, 78, 50, 14, chrome, 7) +
  r(37, 81, 26, 9, steel, 3)
object('astronaut-helmet|space helmet|astronaut visor', helmet + s(63, 53, 12, white, 4, 0.26), 'space')
treasure(
  'skeleton|skeleton warrior|skeleton knight|skeleton man',
  r(44, 36, 12, 40, chrome, 2) +
    m(l(white, 8, 34, 49, 18, 58, 19, 76) + l(white, 8, 39, 74, 32, 92, 24, 92)) +
    repeat(3, (i) => r(30 + i * 2, 47 + i * 9, 40 - i * 4, 6, white, 3)) +
    r(33, 71, 34, 10, white, 3) +
    r(22, 4, 56, 34, white, 13) +
    r(30, 29, 40, 15, chrome, 3) +
    m(d(37, 23, 8, ink) + d(38, 23, 3, aqua)) +
    p(ink, 46, 32, 50, 26, 54, 32) +
    repeat(4, (i) => r(34 + 9 * i, 34, 6, 10, white, 1)),
  'graveyard',
)
treasure(
  'slime|slime monster|slime blob|gelatinous slime|blob|ooze',
  b(teal, 'M3 70Q19 27 35 28Q48 23 51 5Q58 22 69 28Q88 35 97 65C100 95 0 98 3 70') +
    b(mint, 'M4 68Q16 34 35 28Q49 22 51 5Q58 22 69 28Q86 37 92 61Q83 80 47 79Q16 80 4 68') +
    t(white, 6, 'M20 47Q26 36 35 36') +
    pair(34, 54, 6) +
    blush +
    arc(43, 62, 7, 8, ink, 3),
  'cave',
)
const vial =
  b(chrome, 'M36 32V12H64V32Q92 48 88 68Q84 94 50 96Q16 94 12 68Q8 49 36 32') +
  b(ice, 'M36 32V12H59V34Q92 64 67 86Q33 100 14 72Q7 49 36 32') +
  r(37, 4, 26, 17, wood, 4) +
  r(39, 4, 22, 6, sand, 2) +
  r(30, 18, 40, 8, chrome, 4)
treasure(
  'potion|health potion|magic potion|elixir|potion bottle|healing potion|mana potion',
  vial +
    b(rose, 'M18 53Q35 47 49 53T81 53Q93 85 50 90Q10 86 18 53') +
    b(pink, 'M18 53Q35 47 49 53T81 53Q90 69 53 77Q32 81 17 72Z') +
    t(white, 5, 'M26 62L28 71') +
    d(47, 42, 5, pink) +
    d(61, 60, 4, white) +
    s(81, 25, 12, gold, 4, 0.34),
  'lab',
)
treasure(
  'dragon-egg|monster egg|dinosaur egg',
  m(b(grape, 'M17 39Q6 17 17 6Q24 23 33 24Q47 34 36 51Z')) +
    b(green, 'M50 7Q67 7 82 56C95 108 5 108 18 56Q33 7 50 7') +
    p(pine, 31, 38, 48, 54, 65, 38, 65, 54, 47, 67, 28, 48) +
    p(pine, 22, 63, 47, 78, 81, 57, 72, 84, 45, 95) +
    d(40, 28, 6, mint) +
    s(67, 26, 11, white, 4),
  'volcano',
)
treasure(
  'dungeon-gate|dungeon entrance|portcullis|iron gate|castle gate',
  b(steel, 'M8 92V41A42 38 0 0 1 92 41V92Z') +
    b(ink, 'M22 92V43A28 26 0 0 1 78 43V92Z') +
    m(r(4, 82, 23, 12, chrome, 2) + r(7, 42, 17, 10, chrome, 2) + r(9, 62, 13, 5, night)) +
    r(39, 2, 22, 18, chrome, 3) +
    repeat(4, (i) =>
      p(steel, 28 + i * 13, 32, 34 + i * 13, 32, 34 + i * 13, 66, 31 + i * 13, 76, 28 + i * 13, 66),
    ) +
    r(19, 43, 62, 8, night, 1) +
    m(d(15, 53, 6, orange) + p(gold, 9, 54, 13, 36, 21, 52)),
  'cave',
)
treasure(
  'spellbook|spell book|magic book|grimoire|spell tome|tome',
  r(12, 9, 76, 84, grape, 8) +
    r(17, 66, 66, 22, white, 3) +
    p(red, 60, 79, 72, 79, 72, 98, 66, 93, 60, 98) +
    r(12, 4, 76, 73, violet, 6) +
    r(12, 6, 12, 70, grape, 4) +
    r(78, 32, 15, 19, gold, 3) +
    s(52, 39, 24, gold) +
    s(52, 39, 12, aqua) +
    l(gold, 4, 18, 13, 18, 65),
  'library',
)
trip(
  'lighthouse|light house|beacon tower',
  p(gold, 50, 21, 4, 5, 4, 41) +
    p(white, 37, 26, 63, 26, 75, 90, 25, 90) +
    p(chrome, 57, 26, 63, 26, 75, 90, 64, 90) +
    p(red, 36, 35, 65, 35, 68, 51, 33, 51) +
    p(red, 31, 62, 69, 62, 72, 76, 28, 76) +
    r(35, 12, 30, 19, ink) +
    r(40, 15, 20, 14, gold) +
    r(44, 15, 8, 13, white) +
    r(28, 28, 44, 6, night, 2) +
    p(red, 29, 14, 50, 1, 71, 14) +
    r(44, 77, 13, 15, night, 6) +
    r(15, 89, 70, 7, steel, 2) +
    d(50, 55, 4, ink),
  'harbor',
  0,
)
trip(
  'windmill|dutch windmill',
  p(white, 36, 35, 63, 35, 78, 93, 22, 93) +
    p(sand, 54, 42, 65, 40, 78, 93, 61, 93) +
    p(red, 27, 35, 50, 7, 72, 35) +
    r(43, 72, 14, 21, earth, 6) +
    repeat(4, (i) =>
      rot(
        i * 90 + 30,
        50,
        44,
        l(wood, 4, 50, 44, 50, 2) + r(50, 1, 12, 30, cream, 1) + r(58, 1, 4, 30, wood),
      ),
    ) +
    d(50, 44, 9, earth) +
    d(50, 44, 4, gold) +
    r(17, 89, 66, 6, wood, 1),
  'farm',
  0,
)
trip(
  'hot-air-balloon|hot air balloon|balloon ride|air balloon',
  m(l(earth, 3, 36, 63, 44, 88)) +
    r(39, 82, 22, 15, wood, 4) +
    r(37, 80, 26, 6, earth, 1) +
    b(red, 'M10 35C9 -7 91 -7 90 35Q88 54 64 73H36Q12 56 10 35') +
    b(gold, 'M23 35C24 -7 76 -7 77 35Q75 54 59 73H41Q25 54 23 35') +
    b(teal, 'M41 35C40 -7 60 -7 59 35L54 73H46Z') +
    t(white, 5, 'M19 28L24 20') +
    r(34, 69, 32, 6, rust, 2),
)
trip(
  'submarine|sub|underwater submarine|submersible|yellow submarine',
  t(night, 6, 'M42 43V17H57') +
    r(53, 10, 9, 14, red, 3) +
    p(orange, 74, 56, 95, 36, 95, 79) +
    r(28, 27, 32, 22, orange, 5) +
    r(5, 38, 81, 42, gold, 21) +
    b(orange, 'M10 66Q49 76 83 62Q76 80 64 80H25Q14 79 10 66') +
    repeat(
      3,
      (i) => d(23 + 20 * i, 56, 9, night) + d(23 + 20 * i, 56, 6, aqua) + d(21 + 20 * i, 54, 2, white),
    ) +
    d(15, 22, 4, aqua) +
    d(6, 10, 3, ice),
  'underwater',
  2,
)
trip(
  'pirate-ship|galleon|sailing ship|pirate boat|tall ship|clipper ship',
  p(earth, 2, 63, 98, 63, 77, 91, 21, 91) +
    l(gold, 5, 14, 75, 86, 75) +
    r(46, 5, 5, 68, wood) +
    p(red, 50, 4, 79, 7, 52, 16) +
    b(ink, 'M20 21H74Q67 39 80 61H22Q33 43 20 21') +
    p(cream, 18, 24, 5, 59, 22, 59) +
    p(cream, 78, 24, 94, 59, 83, 59) +
    d(50, 39, 13, white) +
    r(43, 45, 14, 10, white) +
    m(d(44, 38, 4, ink)) +
    repeat(5, (i) => d(25 + i * 12, 76, 3, ink)),
  'ocean',
  2,
)
trip(
  'space-shuttle|shuttle|spacecraft|orbiter|space ship|spaceship|starship',
  m(
    p(white, 45, 25, 7, 73, 9, 84, 42, 71) +
      r(20, 53, 15, 32, steel, 5) +
      p(gold, 20, 84, 35, 84, 28, 98) +
      r(18, 74, 18, 8, night, 3),
  ) +
    b(white, 'M33 74Q27 25 50 2Q73 25 67 74Z') +
    p(chrome, 50, 4, 64, 26, 67, 74, 54, 74) +
    m(p(sea, 33, 32, 49, 24, 49, 36, 33, 42)) +
    r(41, 49, 18, 7, orange, 2) +
    p(orange, 39, 77, 61, 77, 50, 96) +
    r(34, 69, 32, 10, ink, 3),
  'space',
)
trip(
  'fighter-jet|jet fighter|jet plane|fighter plane|jet|warplane',
  rot(
    36,
    50,
    50,
    p(
      steel,
      48,
      18,
      3,
      59,
      3,
      67,
      45,
      56,
      30,
      84,
      30,
      92,
      50,
      85,
      70,
      92,
      70,
      84,
      55,
      56,
      97,
      67,
      97,
      59,
      52,
      18,
    ) +
      m(p(chrome, 47, 28, 5, 59, 5, 62, 42, 51)) +
      e(50, 43, 9, 41, ice) +
      e(50, 30, 6, 15, sea) +
      r(43, 60, 14, 22, night, 4) +
      p(gold, 44, 81, 56, 81, 50, 98) +
      m(r(20, 38, 6, 22, red, 2)),
  ),
)
trip(
  'biplane|propeller plane|prop plane|propeller airplane',
  e(43, 57, 39, 13, red) +
    p(red, 62, 52, 80, 30, 88, 31, 87, 58, 66, 63) +
    d(49, 47, 10, night) +
    t(ice, 5, 'M42 47V36') +
    e(10, 52, 4, 30, steel) +
    r(11, 41, 11, 24, chrome, 4) +
    r(21, 24, 52, 8, red, 3) +
    r(24, 53, 48, 9, gold, 3) +
    l(night, 3, 30, 31, 40, 55, 60, 31, 67, 55) +
    wheel(35, 74, 10) +
    wheel(73, 72, 7),
)
trip(
  'zeppelin|airship|blimp|dirigible',
  p(red, 66, 49, 94, 18, 92, 49, 94, 83) +
    r(28, 61, 34, 18, steel, 5) +
    r(32, 63, 16, 10, ice, 3) +
    e(45, 45, 43, 26, white) +
    b(chrome, 'M3 51Q42 66 88 45Q82 71 43 71Q12 69 3 51') +
    e(45, 45, 42, 6, red) +
    e(31, 29, 16, 4, cream),
)
object(
  'handheld-console|handheld|portable game|handheld game console|portable console|retro handheld',
  r(14, 1, 72, 98, steel, 10) +
    r(14, 1, 69, 93, ice, 9) +
    r(20, 7, 57, 42, night, 5) +
    r(26, 13, 45, 30, pine, 2) +
    p(lime, 26, 43, 26, 37, 37, 26, 46, 35, 56, 24, 71, 43) +
    d(58, 21, 5, cream) +
    r(24, 62, 24, 8, night, 2) +
    r(32, 54, 8, 24, night, 2) +
    d(56, 71, 7, rose) +
    d(71, 62, 7, rose) +
    l(steel, 4, 39, 86, 45, 83) +
    l(steel, 4, 52, 86, 58, 83),
  'room',
)
object(
  'arcade-machine|arcade game|arcade cabinet|arcade|video arcade|coin op',
  p(grape, 12, 5, 88, 5, 78, 50, 91, 65, 83, 96, 17, 96, 9, 65, 22, 50) +
    r(10, 4, 80, 19, rose, 4) +
    repeat(4, (i) => s(26 + i * 16, 13, 7, gold)) +
    r(24, 24, 52, 29, night, 4) +
    p(aqua, 31, 48, 39, 39, 47, 48) +
    r(58, 31, 9, 9, pink) +
    p(violet, 21, 53, 79, 53, 91, 66, 9, 66) +
    l(ink, 5, 33, 59, 33, 50) +
    d(33, 47, 6, red) +
    e(61, 59, 6, 4, gold) +
    e(75, 59, 6, 4, mint) +
    r(42, 72, 16, 18, ink, 3) +
    r(46, 76, 8, 5, red),
  'stage',
)
object(
  'retro-computer|vintage computer|old computer|retro pc|terminal|computer terminal|crt monitor',
  r(16, 4, 68, 77, wood, 8) +
    r(16, 4, 65, 72, cream, 7) +
    r(23, 12, 52, 42, night, 6) +
    r(28, 17, 42, 31, ink, 4) +
    l(mint, 4, 34, 25, 41, 31, 34, 37) +
    l(mint, 4, 46, 38, 58, 38) +
    r(45, 63, 30, 5, night, 2) +
    d(26, 65, 3, green) +
    p(chrome, 16, 80, 83, 80, 96, 94, 4, 94) +
    r(5, 92, 90, 5, steel, 2) +
    repeat(6, (i) => r(21 + 10 * i, 84, 8, 5, white, 1)),
  'lab',
)
object(
  'instant-camera|instant photo|vintage camera|retro camera|instant film camera',
  r(7, 19, 86, 59, night, 7) +
    r(7, 19, 86, 38, white, 7) +
    r(14, 9, 28, 18, cream, 4) +
    r(17, 14, 22, 9, ice, 2) +
    r(68, 28, 16, 11, ink, 3) +
    d(20, 43, 6, orange) +
    r(25, 67, 50, 29, white, 2) +
    r(29, 71, 42, 20, sky) +
    p(pine, 29, 91, 43, 79, 52, 87, 62, 75, 71, 91) +
    d(49, 49, 23, steel) +
    d(49, 49, 18, ink) +
    d(49, 49, 11, sea) +
    d(45, 44, 5, ice),
)
object(
  'cassette-tape|cassette|music tape|audio cassette|mix tape|mixtape',
  r(2, 15, 96, 70, night, 6) +
    r(8, 22, 84, 43, cream, 4) +
    r(8, 33, 84, 16, red) +
    r(20, 35, 60, 23, ink, 12) +
    m(wheel(33, 46, 9, white, night)) +
    p(steel, 21, 85, 28, 70, 72, 70, 79, 85) +
    m(d(35, 78, 4, ink)),
  'stage',
)
