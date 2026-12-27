/**
 * Separate action-pose study. The artboard only contains the named subject.
 * The training sampler centers the longest occupied span before scaling.
 * Leave negative space around the middle so a separately sampled actor can
 * sit behind the rim or stand on the deck. The front is usually on the left.
 */
import {
  add, repeat, rect as r, oval as o, dot as d, poly as p, path as b, trace as t,
  line as l, both as mirror, spin, star, wheel, eye, ice, white, cream, gold,
  rust, orange, pink, rose, wine, red, ink, night, steel, chrome, aqua, sky, sea,
  teal, lime, green, pine, mint, earth, wood, sand, violet, lilac, grape,
} from './studio.mjs'

const pose = (term, figure, group, where, height = 0) =>
  add('action-' + term, figure, group, where, 1, height)
const board = (term, body, where = 'park') => pose(term, body, 'Activities', where)
const vehicle = (term, body, where = 'road') => pose(term, body, 'Travel & Places', where)
const mount = (term, body, where = 'meadow') => pose(term, body, 'Animals & Nature', where)
const prop = (term, body, where = 'room') => pose(term, body, 'Objects', where)
const seat = b(ink, 'M54 43L65 31Q73 29 72 37L69 46Z')
const splash = t(ice, 3, 'M9 63Q19 59 27 63T47 63T67 63T87 63L96 63')
const button = (x, y, c = red) => d(x, y, 5, ink) + d(x, y - 1, 3, c)
const hub = (x, y, rad, c = gold) =>
  d(x, y, rad, ink) + d(x, y, rad * .66, c) + d(x, y, rad * .25, ink)

// Ground and water sports. Keep the decks thin and broad.
board(
  'skateboard|skateboard deck|skate board|street skateboard|trick board',
  mirror(r(17, 49, 12, 10, night, 3) + hub(22, 58, 8.5)) +
    b(wine, 'M1 37Q1 33 8 35L20 42H80L92 35Q99 33 99 37Q94 52 78 52H22Q6 51 1 37Z') +
    t(ink, 5, 'M4 36Q12 44 21 44H79Q89 44 96 36') +
    t(red, 5, 'M5 40Q11 48 20 48H79Q88 48 95 40') +
    r(38, 46, 24, 3, cream, 1),
)
board(
  'longboard|long board|cruiser board|long skateboard|longboard skateboard',
  mirror(hub(15, 57, 9, orange) + r(12, 44, 6, 10, ink, 2)) +
    b(teal, 'M1 39Q6 34 20 36L29 41H70L80 36Q94 34 99 39L92 45H80L72 51H28L20 45H8Z') +
    p(mint, 2,38, 22,36, 30,41, 68,41, 80,36, 97,38, 91,41, 79,41, 72,45, 27,45, 20,41, 7,41) +
    p(white, 33,41, 42,41, 38,48, 29,48) +
    p(white, 48,41, 55,41, 51,48, 44,48),
)
board(
  'surfboard|surf board|wave board|surfing board|surfboard profile',
  p(sea, 71,54, 85,54, 90,68, 80,65) +
    b(sky, 'M0 34Q19 40 36 40L93 40Q99 40 99 48L96 55Q24 63 0 34Z') +
    b(aqua, 'M1 35Q29 41 93 40L98 44L67 50Q21 54 1 35Z') +
    b(white, 'M2 35L31 39H96L98 44H30Z') +
    p(gold, 71,39, 81,39, 73,56, 64,57) +
    p(orange, 83,39, 88,39, 80,55, 75,56),
  'ocean',
)
board(
  'snowboard|snow board|alpine board|snowboarding board',
  mirror(p(ink, 22,42, 23,31, 29,31, 32,42, 41,42, 41,49, 21,49) + r(25, 39, 11, 5, pink, 2)) +
    b(grape, 'M1 44Q6 40 11 45L20 49H80L89 45Q94 40 99 44Q95 61 78 61H22Q5 61 1 44Z') +
    t(lilac, 6, 'M5 45Q11 51 22 52H77Q89 51 95 45') +
    p(violet, 8,51, 29,51, 41,60, 24,60) + p(pink, 44,50, 62,50, 51,59, 36,59) +
    p(ice, 69,51, 83,51, 73,58, 63,59),
  'snow',
)
const rim = (x) => d(x,64,18,ink) + d(x,64,13,chrome) + d(x,64,10,night) +
  l(ice,2, x-9,64, x+9,64) + l(ice,2, x,55, x,73) + d(x,64,5,steel)
vehicle(
  'bicycle|bicycle frame|two wheeler|pedal bike|road bike|city bike',
  rim(19) + rim(81) +
    l(gold,5, 19,64, 28,38, 61,43, 81,64, 49,64, 28,39) +
    l(orange,5, 49,64, 62,39) +
    l(ice,3, 19,64, 30,27) + l(ink,5, 29,35, 29,16, 22,16) +
    l(ink,5, 62,43, 58,34) + r(46,31,24,6,ink,3) +
    l(orange,3, 49,31, 67,31) + d(50,64,7,ink) + d(50,64,4,white) +
    l(ink,3, 50,65, 55,71, 62,71),
)
vehicle(
  'scooter|kick scooter|push scooter|electric kick scooter',
  hub(14,80,11,aqua) + hub(86,80,11,aqua) +
    l(night,8, 14,76, 16,63, 37,76, 76,76, 86,71) +
    l(steel,6, 16,65, 28,14) +
    l(aqua,4, 22,60, 30,19) + r(13,10,31,8,ink,4) + r(34,10,11,8,aqua,3) +
    l(aqua,6, 26,68, 35,72, 76,72) + l(ice,3, 33,70, 69,70) +
    t(night,4,'M76 67Q86 60 96 70'),
  'park',
)
board(
  'magic-carpet|flying carpet|magic carpet|enchanted rug|flying rug',
  mirror(repeat(4, (i) => l(gold,3, 10+i*2,36+i*8, 2+i*3,41+i*9))) +
    b(wine, 'M8 31Q47 45 92 31L78 64Q48 76 22 64Z') +
    b(gold, 'M8 31Q47 41 92 31L78 60Q48 72 22 60Z') +
    b(rose, 'M16 37Q55 47 84 37L74 56Q47 64 26 56Z') +
    p(cream, 30,49, 50,43, 70,49, 50,57) +
    p(violet, 39,49, 50,46, 61,49, 50,54),
  'sky',
)
board(
  'broom|flying broom|broomstick|witch broom|witches broom|magic broomstick',
  l(earth,7, 4,43, 69,48) + l(sand,3, 4,41, 68,46) +
    b(wood, 'M59 46Q71 31 97 29L92 39L99 43L93 50L99 62L88 60L92 69Q69 66 59 53Z') +
    p(gold, 62,43, 96,30, 82,46, 96,43, 83,54, 95,61, 62,52) +
    p(orange, 70,46, 87,35, 74,50, 88,57, 66,51) +
    r(58,39,10,18,rose,3) + r(60,39,3,17,pink,2),
  'sky',
)


// Open cabins and containers. The submarine and road vehicles share a lip
// close to x=52, y=40. The high balloon canopy intentionally sits far above it.
vehicle(
  'submarine|open submarine|submarine cockpit|open hatch submarine|submersible',
  o(94,48,5,10,steel) + o(94,66,5,10,steel) + r(78,53,21,8,teal,3) +
    p(orange, 71,48, 77,32, 84,32, 81,53) +
    seat + t(night,6,'M26 45V29Q26 23 19 23H14') + r(9,18,10,13,red,3) +
    r(32,36,36,12,earth,5) + r(29,36,38,5,gold,2) +
    b(orange,'M2 56Q5 42 22 41H71Q90 43 89 58Q88 77 64 77H25Q2 77 2 56Z') +
    b(gold,'M2 56Q7 40 25 41H72Q88 42 88 56L84 65H6Z') +
    l(cream,3, 15,46, 68,46) + repeat(3,i=>wheel(22+21*i,57,8,ink,aqua)) +
    repeat(3,i=>d(20+21*i,55,2,ice)) + r(7,69,58,4,rust,2),
  'underwater',
)
vehicle(
  'jet-ski|jetski|jet ski|water scooter|personal watercraft',
  seat + l(night,6, 39,48, 30,34, 41,29) + r(34,25,12,7,ink,3) +
    b(ink,'M2 38L38 42L89 44L99 52L88 68H31Z') +
    b(red,'M1 37Q34 43 47 43L77 40Q92 41 99 52L82 57L34 58L15 51Z') +
    p(cream, 14,43, 50,50, 87,47, 69,54, 37,54) +
    p(rose, 25,55, 54,59, 92,53, 85,63, 36,64) +
    r(46,39,34,6,night,3) + splash,
  'ocean',
)
vehicle(
  'kayak|open kayak|kayaking boat|open canoe|single kayak',
  p(sky, 1,37, 27,42, 74,42, 99,37, 85,59, 65,64, 26,64, 13,57) +
    b(orange,'M1 37Q51 45 99 37Q92 58 74 63Q43 67 21 61Q8 56 1 37Z') +
    b(gold,'M1 37Q51 45 99 37L90 48Q51 56 11 48Z') +
    t(rust,4,'M16 54Q36 62 81 55') + t(ink,4,'M34 41Q50 46 67 41') +
    l(white,3, 6,41, 25,44) + l(white,3, 78,43, 94,39) +
    p(red, 53,45, 70,53, 62,54, 64,62, 46,57),
  'lake',
)
vehicle(
  'hang-glider|hang glider|gliding wing|hangglider|delta glider',
  t(night,4,'M18 44L37 73H63L82 44M50 20V47') +
    l(chrome,3, 38,73, 63,73) +
    p(orange, 0,54, 50,22, 100,54, 79,49, 50,54, 21,49) +
    mirror(p(gold, 1,53, 50,22, 31,50, 20,49) +
      p(red, 14,49, 50,22, 41,49, 30,50) +
      p(white, 32,50, 50,22, 44,50) +
      l(ink,3, 2,53, 50,22)) + d(50,49,4,ice),
  'sky',
)
vehicle(
  'hot-air-balloon|hot air balloon|open balloon basket|balloon ride|air balloon',
  mirror(l(earth,3, 22,43, 28,80) + l(steel,2, 30,51, 33,79)) +
    b(rose,'M11 28Q11 2 50 2Q89 2 89 28Q89 45 63 57H37Q11 45 11 28Z') +
    b(gold,'M25 28Q25 3 50 3Q75 3 75 28Q75 45 59 57H41Q25 45 25 28Z') +
    b(orange,'M39 30Q39 4 50 3Q61 4 61 30L54 57H46Z') +
    b(white,'M11 26Q50 34 89 26L88 34Q50 42 12 34Z') +
    r(37,51,26,5,night,3) +
    p(wood, 24,79, 76,79, 69,97, 31,97) + r(22,78,56,6,earth,2) +
    r(30,84,40,7,sand,2) + repeat(3,i=>l(earth,3, 38+i*12,83, 41+i*10,94)),
  'sky',
)
vehicle(
  'flying-saucer|open flying saucer|open ufo|hover saucer|saucer craft',
  seat + b(aqua,'M17 43Q20 31 31 30L37 44Z') + l(ice,3, 21,39, 27,33) +
    o(50,52,49,14,grape) +
    b(violet,'M1 49Q17 39 50 40Q86 39 99 49Q96 59 50 60Q6 59 1 49Z') +
    o(50,47,44,7,lilac) + o(50,44,24,5,grape) +
    p(lilac, 15,46, 86,46, 72,51, 24,51) +
    o(50,65,27,5,aqua) + o(50,65,14,3,ice) +
    repeat(5,i=>button(13+18.5*i,54+3*Math.sin(i*Math.PI/4),aqua)),
  'space',
)
vehicle(
  'go-kart|go kart|gokart|racing kart|open kart|track kart',
  l(ink,6, 25,54, 38,37) + l(night,6, 32,33, 44,43) + seat +
    r(68,35,21,18,sea,3) + r(79,27,5,17,ink) + r(72,26,27,7,red,1) +
    r(1,55,94,8,night,3) + r(28,45,42,14,sky,3) +
    p(sky, 2,52, 29,39, 47,45, 72,45, 83,55, 6,56) +
    p(white, 5,49, 30,38, 69,42, 67,47, 34,44, 13,51) +
    r(42,46,25,13,red,3) + star(54,52,6,cream) +
    hub(18,59,13,chrome) + hub(81,57,15,chrome),
)
prop(
  'bathtub|open bathtub|tub|clawfoot tub|bath tub',
  mirror(d(24,74,6,gold)) +
    t(gold,6,'M11 45V26Q11 19 17 21L25 24') + r(20,22,11,7,wood,3) +
    b(chrome,'M5 43H95L88 63Q82 74 67 74H29Q15 72 11 64Z') +
    b(ice,'M7 40H93L86 55Q80 65 66 66H25L15 59Z') +
    r(1,37,98,9,white,4) + t(aqua,4,'M8 47Q50 51 91 47') +
    d(15,37,6,white) + d(87,35,7,white) + d(78,38,5,white) +
    d(92,23,5,ice) + d(90,21,2,white),
)


// Eight mounts in profile. Each back is clear where an independent rider goes.
const equine = ({ coat, mane, shade, socks, horn = '' }) => {
  const rearLeg = (x) => p(shade, x,61, x+11,61, x+13,80, x+3,80) + r(x,78,15,5,night,2)
  const frontLeg = (x) =>
    p(coat, x,62, x+13,61, x+8,83, x-2,83) + r(x-2,75,11,6,socks) + r(x-5,81,15,6,ink,2)
  return (
    rearLeg(32) + rearLeg(67) +
    b(mane,'M76 49Q94 38 97 58Q99 70 91 76L80 72Q89 69 86 61L77 59Z') +
    t(shade,4,'M86 50Q98 57 89 69') +
    o(55,58,31,15,shade) + o(57,55,29,13,coat) +
    frontLeg(25) + frontLeg(62) +
    b(coat,'M29 64Q17 55 25 38L18 26Q32 17 36 36L44 56L49 67Z') +
    b(mane,'M22 25Q32 14 39 27L38 32L43 41L36 40L36 50L30 44L29 31Z') +
    p(coat, 23,28, 25,15, 32,20, 30,30) + horn +
    b(coat,'M9 34Q12 22 25 25Q35 33 26 43L16 51Q1 58 2 46Q3 40 9 34Z') +
    o(10,46,8,6,socks) + d(7,45,2,night) + eye(20,33,4.6) +
    l(shade,3, 17,49, 24,44, 30,43) +
    b(night,'M41 43H67L64 58Q52 64 43 58Z') +
    b(mane,'M43 45H66L62 55H46Z') + l(gold,3, 54,49, 54,61) + d(54,63,4,gold)
  )
}
mount(
  'unicorn|saddled unicorn|unicorn mount|unicorn pony|rideable unicorn',
  equine({
    coat: white, mane: pink, shade: lilac, socks: ice,
    horn: p(gold, 12,28, 6,7, 20,25) + l(orange,3, 11,18, 16,17),
  }) + t(violet,4,'M81 48Q96 52 93 68') + star(77,56,6,gold),
  'castle',
)
const paw = (x,y,c,accent) => r(x,y,12,16,c,4) + r(x-3,y+10,15,7,c,3) +
  repeat(2,i=>p(accent,x-3+5*i,y+12,x-6+5*i,y+17,x+5*i,y+17))
mount(
  'dragon|saddled dragon|dragon mount|rideable dragon|winged drake',
  b(green,'M59 52Q90 71 90 39L83 40L95 23L99 42L95 40Q100 73 63 72Z') +
    p(mint, 69,40, 78,25, 81,44, 89,37, 85,54, 69,57) +
    paw(38,58,pine,cream) + paw(71,59,pine,cream) +
    o(56,58,31,15,pine) + o(54,55,30,14,green) + o(48,64,19,8,lime) +
    paw(25,62,green,cream) + paw(63,62,green,cream) +
    b(green,'M18 36Q13 21 29 21L40 61L24 62Z') +
    p(gold, 15,27, 12,10, 24,23) + p(gold, 27,26, 37,10, 35,32) +
    o(21,33,15,13,green) + o(13,41,13,10,green) + o(13,45,11,5,lime) +
    l(ink,3, 2,42, 16,43, 21,40) + p(white, 5,42, 8,48, 11,42) +
    d(6,36,2,ink) + eye(21,31,5) +
    p(pine, 32,32, 44,33, 35,39, 42,42, 35,46) +
    r(42,41,24,6,earth,2) + l(gold,4, 54,44, 54,60),
  'mountains',
)
mount(
  'horse|saddled horse|horse mount|pony mount|rideable horse|saddle horse',
  equine({ coat: wood, mane: ink, shade: earth, socks: cream }),
)
mount(
  'dinosaur|saddled dinosaur|dinosaur mount|rideable dinosaur|sauropod mount',
  b(teal,'M58 50Q81 67 99 42Q96 72 62 73Z') +
    r(33,65,13,17,pine,5) + r(62,65,12,17,pine,5) +
    o(54,60,28,16,green) +
    b(green,'M15 28L30 25Q26 50 45 51L42 72Q19 70 19 48Z') +
    t(lime,6,'M17 32Q14 53 28 64Q37 72 58 71') +
    o(15,26,15,12,green) + o(11,33,10,5,lime) +
    eye(19,23,4.5) + d(4,27,2,pine) + t(pine,2,'M2 31Q9 35 13 31') +
    r(21,62,12,22,green,4) + r(56,66,12,18,green,4) +
    repeat(2,i=>r(20+i*35,80,14,5,lime,2)) +
    d(41,57,4,teal) + d(69,60,6,teal) + d(75,55,3,lime) +
    p(orange, 70,47, 76,38, 80,52, 88,46, 87,57, 77,59),
  'jungle',
)
mount(
  'whale|rideable whale|whale mount|surfacing whale',
  b(sea,'M1 54Q5 33 37 37L56 39Q70 39 82 55Q81 80 39 80Q3 79 1 54Z') +
    b(sky,'M1 55Q6 29 40 38Q68 39 73 54Q81 57 83 45Q66 44 69 26Q84 25 88 38Q93 26 99 25Q100 48 91 49Q88 76 52 76H29Q8 73 1 55Z') +
    b(ice,'M2 57Q30 68 67 60Q56 81 26 76Q11 72 2 57Z') +
    t(ink,3,'M3 57Q15 64 22 57') + eye(28,50,5) +
    b(sea,'M42 57Q52 57 63 67Q47 72 42 57Z') +
    t(aqua,4,'M9 46Q15 38 31 40') + d(21,53,3,pink),
  'ocean',
)
mount(
  'turtle|turtle mount|rideable turtle|saddle turtle|tortoise mount',
  b(pine,'M16 58Q32 57 36 72L27 81Q19 75 16 58ZM72 51L97 62L74 70Z') +
    b(green,'M11 44Q18 37 31 52L83 51Q86 66 63 68L33 69Q14 61 11 44Z') +
    o(14,44,13,12,lime) + eye(12,42,4) + t(pine,2.8,'M2 47Q9 53 15 48') +
    b(pine,'M24 55Q27 28 55 28Q84 29 88 57Z') +
    p(green, 40,45, 46,33, 61,31, 70,43, 63,54, 45,54) +
    p(lime, 31,42, 40,35, 36,49, 30,54) + p(lime, 74,38, 83,47, 84,53, 72,51) +
    r(23,53,68,8,cream,4) + r(28,58,59,4,gold,2) +
    b(green,'M32 62Q52 59 44 76Q31 77 28 72ZM68 62Q84 58 85 74Q72 80 66 72Z'),
  'ocean',
)
mount(
  'elephant|elephant mount|saddled elephant|rideable elephant',
  l(steel,4, 79,46, 90,49, 95,64) + d(95,66,4,ink) +
    r(35,56,13,24,steel,3) + r(69,56,13,24,steel,3) +
    o(55,54,30,21,chrome) +
    r(22,58,13,24,chrome,4) + r(58,58,14,24,chrome,4) +
    repeat(2,i=>r(21+i*37,78,15,5,ice,2)) +
    b(steel,'M35 33H74V57L54 66L34 58Z') +
    p(red, 37,34, 69,34, 69,55, 54,62, 37,55) + star(54,50,8,gold) +
    o(22,38,17,18,chrome) +
    t(chrome,9,'M13 44Q18 73 6 65L5 55') +
    o(35,38,12,17,steel) + o(34,38,7,13,pink) + eye(17,36,4.5) +
    b(white,'M18 48Q19 57 27 54Q23 64 18 58Q15 56 18 48Z'),
  'savanna',
)
mount(
  'camel|camel mount|saddled camel|caravan camel|rideable camel',
  t(earth,4,'M81 52L94 61L96 70') +
    repeat(2,i=>l(earth,7, 34+i*34,57, 42+i*33,72, 41+i*35,84)) +
    b(sand,'M8 20Q29 10 31 30Q32 56 41 39Q46 31 58 39Q72 24 83 45Q90 61 67 66H39Q21 65 19 35Q12 36 4 28Z') +
    o(10,26,10,8,sand) + p(wood, 17,21, 25,8, 27,22) + eye(17,23,4) +
    repeat(2,i=>l(sand,8, 28+i*34,56, 30+i*31,72, 25+i*34,85) + r(19+i*34,83,12,5,earth,2)) +
    p(red, 39,37, 68,37, 67,54, 53,60, 40,53) + p(cream, 45,46, 54,41, 63,46, 54,53) +
    l(wood,3, 7,23, 6,32, 27,33),
  'desert',
)


// Hand props and foreground fixtures.
prop(
  'guitar|horizontal guitar|playing guitar|acoustic guitar pose|guitar in playing position',
  r(36,45,56,12,earth,2) + p(wood, 81,43, 99,38, 99,53, 81,55) +
    repeat(3,i=>r(83+i*6,39-i,3,18,steel,1)) +
    p(sand, 80,43, 99,40, 99,52, 80,55) +
    b(rust,'M4 44Q9 23 23 30L34 34Q48 29 50 42V59Q46 70 35 65Q31 62 23 69Q7 79 2 62Z') +
    b(gold,'M3 43Q8 25 19 30Q27 40 35 35Q46 28 49 45V58Q48 65 37 63Q29 60 21 67Q3 76 1 57Z') +
    d(33,49,10,earth) + d(33,49,7,ink) + r(13,42,6,16,earth,1) +
    r(43,45,39,9,ink,1) + l(cream,2, 16,49, 92,47) +
    repeat(4,i=>r(55+i*6,44,2,11,sand,1)),
  'stage',
)
prop(
  'basket|open basket|woven basket|wicker basket|picnic basket|empty basket',
  t(earth,6,'M9 43Q13 20 21 22L25 38M91 43Q87 20 79 22L75 38') +
    b(wood,'M3 34H97L81 78Q50 86 19 78Z') +
    p(sand, 9,40, 91,40, 79,72, 22,72) +
    repeat(5,i=>l(wood,5, 15+i*16,42, 26+i*12,73)) +
    repeat(2,i=>l(cream,4, 13+i*5,49+i*14, 87-i*5,49+i*14)) +
    r(1,32,98,12,earth,5) + r(1,31,98,8,gold,4) + r(7,32,84,3,cream,1),
  'meadow',
)
prop(
  'arcade-cabinet|arcade machine|arcade game cabinet|coin operated arcade|upright arcade',
  p(grape, 20,3, 78,3, 82,96, 13,96, 13,52, 26,45, 21,24, 16,20) +
    p(night, 21,4, 66,4, 68,49, 61,56, 63,95, 12,95, 12,50, 26,46, 21,24, 16,21) +
    r(14,2,64,18,grape,3) + r(18,5,44,12,pink,2) +
    l(white,4, 27,11, 49,11) + star(57,10,5,cream) +
    p(ink, 23,20, 64,20, 62,47, 28,47) +
    p(sky, 27,24, 60,24, 59,43, 30,43) +
    r(32,28,6,5,aqua) + r(41,30,6,4,ice) + r(48,37,6,4,aqua) +
    p(violet, 12,50, 26,45, 69,45, 62,54, 14,54) +
    r(23,42,3,10,ink) + d(24,41,5,red) + r(36,48,14,4,gold,2) +
    r(12,54,51,6,pink,1) + r(24,65,26,22,ink,2) +
    r(31,68,11,10,steel) + r(33,70,7,4,gold) +
    p(violet, 68,19, 70,62, 81,47, 80,31) +
    star(72,71,10,aqua) + r(10,92,73,6,ink,2),
)
prop(
  'laptop|open laptop|portable computer|open computer|notebook computer',
  r(10,18,80,54,night,6) + r(15,23,70,41,sea,2) +
    p(sky, 15,24, 56,24, 21,63, 15,63) + l(mint,5, 29,34, 36,41, 29,48) +
    l(white,4, 43,49, 58,49) + d(50,21,1.5,chrome) +
    p(chrome, 10,64, 90,64, 99,76, 2,76) + p(steel, 18,66, 81,66, 86,71, 12,71) +
    r(1,75,98,7,night,3) + r(38,74,24,4,ice,2),
)
prop(
  'teacup|open teacup|tea cup|empty cup|porcelain mug|open coffee cup',
  t(sky,8,'M75 39Q96 32 96 47Q95 65 76 61') +
    o(44,74,43,6,sky) + o(44,72,39,5,ice) +
    b(chrome,'M3 30Q5 77 44 76Q80 76 84 30Z') +
    b(white,'M3 30Q8 67 44 67Q77 65 84 30Z') +
    o(43,31,41,8,sky) + o(43,31,35,4,earth) +
    t(aqua,4,'M8 42Q43 49 79 42') +
    b(sky,'M34 51Q36 46 43 51Q50 46 54 52Q55 57 44 63Q34 58 34 51'),
  'cafe',
)
prop(
  'treasure-chest|open treasure chest|open chest|open trunk|treasure box',
  p(earth, 5,40, 17,21, 24,23, 18,42, 82,42, 76,23, 83,21, 95,40, 92,73, 8,73) +
    p(gold, 3,40, 15,17, 24,21, 14,42, 86,42, 76,21, 85,17, 97,40) +
    r(3,36,94,7,cream,3) + r(6,43,88,37,earth,2) + r(9,48,82,7,wood) +
    r(9,59,82,9,wood) + r(6,74,88,7,gold,1) +
    mirror(r(13,39,10,41,gold,2) + d(18,50,2,white) + d(18,67,2,rust)) +
    r(39,39,22,24,gold,4) + d(50,49,5,ink) + r(47,49,6,9,ink),
  'cave',
)
prop(
  'keyboard|piano keyboard|electronic piano|synth keyboard|synthesizer|keytar',
  r(1,30,98,40,ink,4) + r(2,30,96,13,sky,3) +
    repeat(4,i=>d(8+7*i,36,2.4,ink)) + r(40,33,19,6,aqua) +
    repeat(3,i=>r(67+7*i,34,4,5,white)) + r(88,32,7,8,red,2) +
    repeat(10,i=>r(5+9*i,44,8,22,white,1)) +
    [0,1,3,4,5,7,8].map(i=>r(11+9*i,42,5,14,ink,1)).join(''),
  'stage',
)
prop(
  'drum-kit|drum kit|drum set|stage drums|bass drum set',
  mirror(l(steel,4, 14,28, 14,78, 6,87) + l(steel,3, 14,77, 23,87) +
    spin(-12, 15,27, o(15,27,15,5,gold) + o(15,25,7,4,cream)) +
    r(18,42,26,18,red,4) + r(16,38,30,6,chrome,3) + r(16,54,30,5,steel,2) +
    r(6,61,24,15,rose,3) + r(5,59,26,4,chrome,2)) +
    d(50,65,24,ink) + d(50,65,21,white) + d(50,65,17,night) +
    star(50,65,13,gold),
  'stage',
)
