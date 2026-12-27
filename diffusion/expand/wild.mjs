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

const animal = (name, body, where = 'forest', tier = 2, h = 0) =>
  add(name, body, 'Animals & Nature', where, tier, h)
const bird = (name, body, where = 'sky', tier = 2) => animal(name, body, where, tier, 1)
const fish = (name, body, tier = 2) => animal(name, body, 'underwater', tier, 2)
const roundEar = (c, i) => m(d(20, 26, 16, c) + d(20, 26, 10, i))
const sharpEar = (c, i, long = 2) =>
  m(b(c, 'M11 51Q2 3 9 ' + long + 'Q31 7 43 30Z') + p(i, 16, 37, 12, 13, 34, 33))
const cheekTufts = (c) => m(p(c, 14, 44, 1, 61, 12, 58, 3, 73, 29, 74))
const face = (c, w = 41, h = 36) => e(50, 56, w, h, c)
const mouth = (x = 50, y = 72) => t(ink, 2.9, 'M' + (x - 10) + ' ' + y + 'q5 6 10 0q5 6 10 0')
const nose = (c = ink, y = 64) => e(50, y, 7, 5, c) + p(c, 44, y + 2, 50, y + 8, 56, y + 2)
const whiskers = m(l(ink, 2, 2, 58, 23, 62) + l(ink, 2, 3, 73, 23, 69))
const snout = (c = cream, n = ink, w = 20) => e(50, 71, w, 15, c) + nose(n, 64) + mouth()
const patches = (c = white) => m(b(c, 'M8 54Q42 42 48 68V87L19 78Z'))
const tongue = b(pink, 'M43 71H57V82Q50 93 43 82Z') + l(rose, 1.8, 50, 75, 50, 80)
const spot = (x, y, r, a) => rot(a, x, y, e(x, y, r * 0.76, r, earth))
animal(
  'red-panda|lesser panda|firefox animal',
  roundEar(white, earth) +
    cheekTufts(rust) +
    face(rust) +
    b(orange, 'M9 50Q12 17 49 15Q84 15 91 52L64 47L50 60L37 46Z') +
    m(
      b(white, 'M9 54Q24 62 38 42L42 62L29 81L16 73Z') +
        e(34, 34, 9, 5, white) +
        rot(-24, 32, 56, e(32, 56, 9, 12, earth)),
    ) +
    pair(32, 52, 5) +
    snout(white),
  'forest',
  1,
)
animal(
  'raccoon-dog|tanuki',
  roundEar(earth, ink) +
    face(wood) +
    m(b(ink, 'M6 43Q40 33 49 55L49 73L23 67Z') + e(25, 40, 9, 4, sand)) +
    pair(32, 54, 5) +
    snout(cream),
)
animal(
  'capybara|capibara|capy',
  m(d(24, 25, 10, earth)) +
    r(10, 24, 80, 65, wood, 27) +
    r(15, 18, 70, 66, sand, 23) +
    e(50, 66, 23, 18, wood) +
    m(l(ink, 4, 21, 49, 32, 49) + d(44, 61, 3, earth)) +
    l(ink, 3, 50, 65, 50, 71) +
    mouth(50, 71) +
    e(53, 13, 15, 10, orange) +
    e(44, 6, 7, 4, pine),
  'lake',
  1,
)
animal(
  'axolotl|mexican salamander|water dragon',
  m(l(rose, 8, 21, 42, 8, 24, 6, 17) + l(pink, 9, 19, 48, 6, 43) + l(rose, 8, 18, 55, 5, 63)) +
    e(50, 50, 35, 26, 'ffb9cc') +
    e(50, 63, 29, 15, 'ffdae3') +
    m(e(29, 60, 6, 3, pink)) +
    pair(31, 48, 5) +
    t(ink, 3, 'M42 59Q50 67 58 59') +
    m(d(30, 31, 3, white) + d(39, 28, 3, white)),
  'underwater',
  1,
  2,
)
animal(
  'otter-face|river otter',
  roundEar(earth, sand) + face(wood) + pair(30, 48, 5) + e(50, 68, 27, 20, cream) + snout(white) + whiskers,
  'lake',
)
animal(
  'ferret|polecat',
  roundEar(earth, pink) +
    face(sand, 39, 37) +
    m(p(white, 9, 48, 38, 36, 49, 66, 23, 71) + p(earth, 4, 36, 36, 45, 48, 65, 17, 62)) +
    pair(32, 52, 5) +
    snout(cream, pink),
)
animal(
  'weasel|stoat|ermine',
  roundEar(wood, earth) +
    face(wood, 33, 39) +
    b(white, 'M21 66Q47 42 79 66Q52 117 21 66') +
    pair(34, 48, 5) +
    snout(white, ink, 13),
)
animal(
  'quokka',
  roundEar(sand, wood) +
    face(wood, 36, 35) +
    face(sand, 33, 33) +
    m(e(26, 64, 7, 4, 'f68d62')) +
    pair(32, 49, 5) +
    nose(earth, 59) +
    b(ink, 'M40 69Q50 77 60 69Q50 89 40 69'),
)
animal(
  'chinchilla',
  m(e(18, 23, 17, 20, steel) + e(18, 22, 11, 13, pink)) +
    face(chrome, 39, 37) +
    e(50, 72, 28, 20, ice) +
    pair(30, 49, 6) +
    snout(white, rose, 15) +
    whiskers,
)
animal(
  'guinea-pig|cavy',
  roundEar(wood, pink) +
    face(white, 43, 38) +
    b(rust, 'M8 69Q0 15 44 19L39 55Q27 86 8 69') +
    b(earth, 'M69 24Q99 36 89 67Q74 71 63 56Z') +
    pair(28, 51, 6) +
    snout(cream, pink),
  'park',
  1,
)
animal(
  'squirrel|red squirrel',
  sharpEar(rust, earth) +
    face(orange, 35, 37) +
    m(e(27, 69, 21, 18, rust) + e(29, 65, 20, 18, cream)) +
    pair(32, 48, 6) +
    r(44, 73, 12, 11, white, 1) +
    l(earth, 2, 50, 74, 50, 85) +
    mouth() +
    nose(earth, 60),
  'forest',
  1,
)
animal(
  'flying-squirrel|sugar glider',
  roundEar(steel, earth) +
    face(chrome, 40, 35) +
    p(night, 41, 20, 59, 20, 50, 61) +
    m(e(28, 55, 14, 16, night) + eye(28, 53, 10)) +
    snout(white, pink, 15),
)
animal(
  'marmot|groundhog|woodchuck',
  roundEar(earth, wood) +
    face(wood, 40, 38) +
    m(p(earth, 18, 29, 39, 34, 38, 40, 17, 35)) +
    pair(31, 51, 5) +
    e(50, 71, 28, 18, sand) +
    nose(earth) +
    r(42, 73, 16, 11, white, 2) +
    l(earth, 2, 50, 74, 50, 85),
)
animal(
  'mole|garden mole',
  face(night, 41, 35) +
    m(p(chrome, 13, 60, 3, 78, 21, 72, 17, 87, 34, 71)) +
    m(l(ink, 4, 25, 49, 36, 52)) +
    e(50, 65, 20, 16, steel) +
    e(50, 63, 15, 10, pink) +
    d(46, 60, 4, white) +
    whiskers,
  'garden',
)
animal(
  'lemur|ring tailed lemur',
  sharpEar(white, ink, 12) +
    cheekTufts(chrome) +
    face(white, 36, 37) +
    p(steel, 24, 27, 50, 16, 76, 27, 50, 49) +
    m(e(31, 50, 15, 17, ink) + d(31, 49, 10, gold) + eye(31, 49, 5)) +
    snout(chrome, ink, 14),
  'jungle',
  1,
)
animal(
  'meerkat|suricate',
  m(e(20, 46, 10, 14, earth)) +
    face(sand, 31, 40) +
    m(e(35, 49, 10, 14, earth)) +
    pair(34, 48, 6) +
    snout(cream),
  'savanna',
)
animal(
  'fossa',
  sharpEar(earth, rust, 12) + face(wood, 36, 35) + m(e(34, 49, 9, 6, mint)) + pair(34, 50, 4) + snout(sand),
  'jungle',
)
animal(
  'wombat',
  roundEar(steel, night) +
    face(steel, 42, 33) +
    e(50, 67, 30, 17, chrome) +
    pair(26, 50, 5) +
    e(50, 61, 13, 11, ink) +
    mouth(50, 76),
)
animal(
  'wolverine',
  roundEar(earth, night) +
    cheekTufts(earth) +
    face(earth, 40, 36) +
    m(p(sand, 7, 38, 38, 50, 46, 62, 15, 55) + p(ink, 16, 30, 42, 48, 36, 50, 21, 44)) +
    pair(32, 51, 4) +
    snout(wood),
)
animal(
  'sun-bear|honey bear',
  roundEar(ink, earth) +
    face(night) +
    pair(30, 50, 5) +
    b(gold, 'M25 74Q34 50 50 53Q67 51 75 74L50 91Z') +
    snout(sand),
  'jungle',
)
animal(
  'grizzly|grizzly bear|brown bear',
  roundEar(wood, earth) +
    face(earth, 42, 36) +
    face(wood, 38, 35) +
    m(l(earth, 5, 23, 36, 37, 41)) +
    pair(32, 52, 5) +
    snout(sand),
)
animal(
  'panda-cub|baby panda',
  roundEar(night, ink) +
    face(white, 44, 36) +
    m(rot(22, 31, 49, e(31, 49, 13, 18, night))) +
    pair(32, 51, 6) +
    m(e(26, 65, 6, 3, pink)) +
    nose(ink, 62) +
    mouth(),
)
animal(
  'prairie-dog',
  m(d(29, 29, 7, earth)) +
    face(sand, 30, 41) +
    b(cream, 'M25 72Q50 47 75 72Q50 120 25 72') +
    pair(33, 48, 5) +
    nose(ink, 59) +
    r(44, 70, 12, 9, white) +
    mouth(50, 68),
  'meadow',
)
animal(
  'hyena|spotted hyena',
  roundEar(wood, night) +
    cheekTufts(sand) +
    face(sand, 37, 37) +
    m(p(earth, 7, 38, 42, 46, 35, 57) + d(19, 59, 3, wood) + d(26, 65, 3, wood)) +
    pair(32, 50, 4) +
    snout(earth) +
    m(p(white, 40, 74, 35, 74, 37, 82)),
  'savanna',
)
animal(
  'warthog',
  sharpEar(wood, earth, 18) +
    cheekTufts(earth) +
    face(wood) +
    m(b(white, 'M32 86Q9 85 13 53Q21 73 33 68Z')) +
    pair(34, 46, 5) +
    e(50, 71, 21, 13, earth) +
    m(e(42, 70, 5, 7, ink)),
  'savanna',
)
animal(
  'tapir',
  roundEar(night, white) +
    face(steel, 35, 31) +
    pair(32, 47, 5) +
    b(night, 'M34 58Q47 38 66 58Q68 74 85 77Q79 99 55 93Q32 86 34 58') +
    rot(-30, 72, 83, e(72, 83, 11, 7, pink)) +
    d(75, 84, 3, night),
  'jungle',
)
animal(
  'kinkajou|honey monkey',
  roundEar(sand, wood) +
    face(sand, 39, 33) +
    b(cream, 'M12 54Q50 48 88 54Q80 91 50 89Q16 87 12 54') +
    m(e(30, 50, 13, 14, wood) + eye(30, 50, 10)) +
    snout(cream, earth, 13),
  'jungle',
)
animal(
  'mandrill',
  cheekTufts(night) +
    face(night, 46, 38) +
    m(e(32, 57, 13, 23, sky) + l(aqua, 4, 26, 47, 29, 67) + eye(36, 40, 5)) +
    r(43, 30, 14, 39, red, 7) +
    e(50, 77, 19, 12, gold) +
    e(50, 69, 13, 9, red) +
    m(d(44, 69, 3, ink)),
  'jungle',
)
animal(
  'baboon',
  roundEar(earth, pink) +
    face(wood, 41, 40) +
    e(50, 55, 28, 31, sand) +
    pair(34, 45, 5) +
    e(50, 68, 16, 25, pink) +
    m(d(45, 69, 3, wine)) +
    l(earth, 3, 41, 80, 59, 80),
  'savanna',
)
animal(
  'chimpanzee|chimp',
  roundEar(night, sand) +
    face(night) +
    m(e(37, 48, 19, 21, sand)) +
    pair(34, 50, 5) +
    e(50, 71, 23, 17, sand) +
    m(d(46, 64, 3, earth)) +
    t(earth, 3, 'M37 72Q50 82 63 72'),
  'jungle',
)
animal(
  'jackal',
  sharpEar(earth, ink) +
    face(sand, 31, 32) +
    p(earth, 20, 32, 50, 21, 80, 32, 50, 68) +
    m(e(31, 47, 8, 5, gold)) +
    pair(32, 48, 3) +
    snout(sand),
  'desert',
)
animal(
  'fennec-fox|fennec|desert fox',
  m(b(sand, 'M21 61Q-4 30 4 2Q37 7 42 52') + p(pink, 10, 11, 39, 49, 20, 44)) +
    face(cream, 32, 27) +
    pair(32, 52, 5) +
    snout(white, earth, 12),
  'desert',
)
animal(
  'arctic-fox|snow fox',
  sharpEar(ice, chrome) +
    cheekTufts(ice) +
    face(ice, 38, 32) +
    patches(white) +
    pair(31, 53, 5) +
    snout(white),
  'snow',
)
animal(
  'coyote',
  sharpEar(sand, earth) +
    cheekTufts(wood) +
    face(wood, 38, 31) +
    m(p(cream, 10, 50, 38, 60, 49, 86, 23, 77)) +
    m(l(ink, 4, 18, 39, 35, 47)) +
    pair(32, 49, 4) +
    snout(cream),
  'canyon',
)
// Domestic portraits. Ear, marking and muzzle shapes are chosen independently.
const pet = (term, body, tier = 2) => animal(term, body, 'park', tier)
const lop = (c, w = 14) => m(rot(12, 18, 52, e(18, 52, w, 33, c)))
const pup = (coat = wood, tr = white) =>
  sharpEar(coat, sand) +
  face(coat, 40, 35) +
  p(tr, 49, 29, 39, 57, 12, 59, 24, 80, 50, 89, 76, 80, 88, 59, 61, 57, 51, 29) +
  pair(31, 50, 5) +
  snout(tr)
pet('corgi|welsh corgi|pembroke corgi', pup(orange) + tongue + mouth(), 1)
pet(
  'shiba-inu|shiba|akita inu',
  sharpEar(rust, white) +
    face(orange, 42, 36) +
    patches(white) +
    m(e(33, 37, 5, 4, cream)) +
    pair(31, 49, 5) +
    snout(white),
  1,
)
pet(
  'husky|siberian husky|malamute',
  sharpEar(steel, white) +
    cheekTufts(steel) +
    face(steel) +
    m(p(white, 12, 42, 36, 30, 50, 62, 49, 90, 23, 79) + e(32, 49, 8, 7, sky)) +
    pair(32, 49, 4) +
    snout(white),
  1,
)
pet(
  'pug|pug dog',
  face(sand, 40, 39) +
    m(p(ink, 4, 50, 9, 14, 29, 20) + d(29, 48, 12, earth) + eye(29, 48, 8)) +
    e(50, 67, 22, 17, night) +
    snout(night, ink, 16) +
    tongue +
    t(wood, 3, 'M38 34Q50 28 62 34'),
  1,
)
pet(
  'golden-retriever|retriever|golden retriever puppy',
  lop(wood, 15) +
    face(sand, 32, 40) +
    m(b(wood, 'M16 62Q21 96 4 78L8 41Z')) +
    pair(34, 47, 5) +
    snout(cream) +
    tongue +
    mouth(),
  1,
)
pet(
  'labrador|labrador retriever|lab puppy|yellow lab',
  lop(sand) + face(cream, 33, 37) + pair(33, 50, 5) + snout(sand),
)
pet(
  'dachshund|wiener dog|sausage dog',
  lop(earth, 14) + face(wood, 29, 35) + pair(36, 48, 5) + e(50, 72, 16, 27, rust) + nose(ink, 84),
)
pet(
  'beagle',
  lop(wood, 16) +
    face(white, 32, 37) +
    m(b(wood, 'M19 30Q26 17 44 17L39 56L22 57Z')) +
    pair(33, 46, 5) +
    snout(white) +
    tongue +
    mouth(),
)
pet(
  'dalmatian|spotted dog',
  lop(ink) +
    face(white, 32, 37) +
    d(34, 43, 13, night) +
    d(65, 31, 8, night) +
    d(69, 76, 6, night) +
    pair(34, 46, 6) +
    snout(white),
)
pet(
  'pomeranian|pom pom dog',
  sharpEar(sand, white) +
    repeat(10, (i) => d(...polar(i * 36, 30, 50, 55), 15, sand)) +
    face(cream, 37, 34) +
    pair(33, 49, 6) +
    snout(white, ink, 13),
)
pet(
  'border-collie|collie',
  sharpEar(night, steel) +
    face(night) +
    cheekTufts(night) +
    p(white, 45, 21, 55, 21, 60, 56, 83, 64, 71, 82, 47, 93, 18, 73, 40, 52) +
    m(e(31, 47, 7, 8, cream)) +
    pair(31, 48, 5) +
    snout(white),
)
pet(
  'chihuahua',
  sharpEar(sand, pink) +
    face(sand, 32, 30) +
    m(d(33, 50, 10, cream) + eye(33, 49, 8)) +
    snout(white, earth, 13),
)
pet(
  'german-shepherd|shepherd dog|alsatian',
  sharpEar(earth, ink) +
    face(wood, 35, 34) +
    p(ink, 19, 34, 50, 17, 81, 34, 57, 47, 50, 63, 43, 47) +
    m(e(32, 47, 7, 6, cream)) +
    pair(32, 47, 4) +
    snout(night) +
    tongue +
    mouth(),
)
pet(
  'bulldog|english bulldog',
  r(11, 21, 78, 65, sand, 24) +
    m(p(earth, 12, 40, 5, 11, 34, 11, 38, 28) + l(wood, 6, 19, 31, 40, 43) + eye(31, 49)) +
    m(e(36, 71, 21, 22, white)) +
    nose(ink, 57) +
    m(p(white, 24, 79, 28, 63, 36, 73)) +
    t(earth, 3, 'M37 80Q50 73 63 80'),
)
pet(
  'french-bulldog|frenchie',
  m(rot(-19, 25, 26, e(25, 26, 14, 23, night) + e(25, 26, 8, 15, pink))) +
    r(14, 31, 72, 61, night, 20) +
    m(d(32, 54, 9, white) + eye(32, 53, 6)) +
    e(50, 76, 21, 14, chrome) +
    nose(ink, 68) +
    mouth(50, 78),
)
pet(
  'boxer-dog|boxer puppy',
  m(p(earth, 8, 42, 13, 8, 32, 20)) +
    r(15, 16, 70, 69, wood, 19) +
    p(white, 43, 16, 56, 16, 62, 51, 76, 64, 25, 64, 41, 51) +
    pair(32, 49, 5) +
    r(26, 61, 48, 32, night, 13) +
    snout(night),
)
pet(
  'schnauzer',
  sharpEar(steel, night) +
    r(16, 21, 68, 68, steel, 13) +
    m(l(chrome, 11, 17, 37, 39, 39)) +
    pair(34, 49, 5) +
    m(p(ice, 14, 64, 50, 52, 50, 96, 31, 92, 28, 83, 17, 95)) +
    nose(ink, 61),
)
pet(
  'bernese-mountain-dog|bernese',
  lop(night) +
    face(night, 33, 38) +
    p(white, 45, 18, 54, 18, 63, 62, 48, 92, 36, 62) +
    m(e(32, 40, 7, 5, wood) + e(25, 70, 13, 11, wood)) +
    pair(33, 49, 5) +
    snout(white) +
    tongue +
    mouth(),
)
pet(
  'spaniel|cocker spaniel',
  lop(earth) +
    face(wood, 29, 36) +
    m(repeat(3, (i) => e(12 + i * 3, 50 + i * 13, 12, 15, earth))) +
    p(cream, 47, 23, 56, 25, 63, 63, 38, 63) +
    pair(34, 50, 5) +
    snout(cream),
)
pet(
  'samoyed|spitz',
  sharpEar(ice, chrome) +
    cheekTufts(white) +
    face(white, 42, 37) +
    m(t(ink, 4, 'M20 52Q30 41 38 52')) +
    snout(white) +
    tongue +
    mouth(),
)
pet(
  'rottweiler',
  lop(ink) +
    r(17, 16, 66, 70, night, 22) +
    m(e(32, 37, 7, 5, wood)) +
    pair(34, 48, 6) +
    m(e(35, 72, 18, 14, rust)) +
    snout(wood),
)
pet(
  'pitbull|pit bull|staffordshire terrier',
  m(p(night, 15, 40, 6, 16, 26, 21)) +
    r(11, 22, 78, 62, steel, 17) +
    p(white, 45, 22, 56, 22, 65, 59, 36, 59) +
    pair(31, 48, 5) +
    e(50, 72, 26, 16, white) +
    nose() +
    mouth(),
)
pet(
  'doberman|pinscher',
  m(p(ink, 17, 40, 23, 1, 39, 31)) +
    face(night, 32, 35) +
    m(p(rust, 13, 54, 37, 62, 49, 81, 30, 79) + l(wood, 5, 25, 41, 33, 39)) +
    pair(33, 47, 5) +
    e(50, 76, 13, 19, wood) +
    nose(ink, 79),
)
const cat = (coat, inner, eyes, extra = '', ears = 'pointed', w = 39) =>
  (ears === 'pointed' ? sharpEar(coat, inner, 7) : roundEar(coat, inner)) +
  face(coat, w, 34) +
  extra +
  m(e(33, 51, 8, 8, eyes) + e(33, 51, 3, 7, ink)) +
  whiskers +
  e(50, 66, 5, 3, pink) +
  mouth(50, 70)
pet(
  'siamese-cat|siamese',
  cat(cream, earth, aqua, p(earth, 12, 33, 50, 50, 88, 33, 68, 76, 50, 84, 32, 76)),
  1,
)
pet(
  'calico-cat|calico',
  cat(
    white,
    pink,
    lime,
    b(orange, 'M12 55Q7 22 38 21L43 37L33 54Z') + p(ink, 55, 21, 85, 26, 88, 49, 62, 42),
  ),
  1,
)
pet(
  'tabby-cat|tabby|ginger cat',
  cat(
    orange,
    pink,
    lime,
    repeat(3, (i) => p(rust, 30 + 15 * i, 24, 36 + 15 * i, 41, 42 + 15 * i, 24)) + e(50, 73, 20, 13, cream),
  ),
)
pet(
  'tuxedo-cat|tuxedo kitten',
  cat(night, pink, gold, p(white, 50, 32, 38, 60, 19, 71, 50, 90, 81, 71, 62, 60)),
)
pet(
  'persian-cat|persian kitten',
  cheekTufts(white) + cat(white, pink, aqua, m(p(chrome, 38, 42, 20, 33, 24, 50)), 'pointed', 43),
)
pet(
  'sphynx-cat|sphynx|hairless cat',
  cat('e3a692', rose, green, m(l(earth, 2, 35, 28, 50, 32) + l(earth, 2, 36, 34, 50, 38)), 'pointed', 30),
)
pet(
  'maine-coon|maine coon cat',
  cheekTufts(wood) +
    cat(
      sand,
      earth,
      lime,
      m(p(wood, 11, 29, 43, 39, 21, 43) + p(white, 14, 60, 45, 69, 50, 87, 16, 75)),
      'pointed',
      42,
    ),
)
pet('scottish-fold|folded ear cat', cat(chrome, pink, gold, m(p(steel, 14, 43, 9, 21, 33, 20)), 'round'))
animal(
  'lynx|bobcat',
  m(p(ink, 12, 34, 11, 1, 26, 32)) +
    cheekTufts(sand) +
    cat(sand, night, lime, m(p(earth, 17, 32, 39, 43, 21, 42) + p(white, 20, 57, 41, 63, 29, 77))),
)
animal(
  'panther|black panther|black leopard',
  cat(night, steel, lime, m(l(ink, 6, 17, 34, 37, 39)), 'round'),
  'jungle',
  1,
)
animal(
  'snow-leopard',
  cat(
    white,
    steel,
    aqua,
    m(d(26, 32, 5, steel) + d(39, 29, 3, steel) + d(18, 50, 4, steel) + d(30, 71, 3, steel)),
    'round',
  ),
  'snow',
)
animal(
  'cheetah',
  cat(
    gold,
    earth,
    cream,
    m(p(ink, 24, 49, 33, 50, 32, 73, 25, 64) + d(31, 29, 4, earth) + d(17, 42, 3, earth)),
    'round',
  ),
  'savanna',
)
animal(
  'jaguar|ocelot',
  cat(
    sand,
    earth,
    lime,
    m(d(20, 36, 7, earth) + d(42, 25, 4, earth) + d(20, 65, 5, earth) + d(25, 72, 3, earth)),
    'round',
  ),
  'jungle',
)
animal('cougar|puma|mountain lion', cat(wood, sand, lime, e(50, 71, 25, 16, cream), 'round'), 'mountains')
animal(
  'lioness',
  cat(sand, earth, white, m(p(earth, 12, 30, 47, 45, 28, 48)) + e(50, 69, 22, 15, cream), 'round'),
  'savanna',
)
animal(
  'caracal',
  m(p(ink, 18, 30, 3, 1, 28, 30)) + cat(rust, ink, cream, m(p(white, 15, 50, 41, 60, 37, 70, 22, 66))),
  'savanna',
)

// Marine species.
const fin = (c, top = 1) => p(c, 40, 38, 48, 8 + top * 6, 68, 40)
const swimmer = (c, secondary, detail = '', tail = '', type = 0) =>
  (tail || p(secondary, 67, 49, 96, 29, 91, 51, 96, 72)) +
  fin(secondary, type) +
  p(secondary, 48, 66, 60, 85, 67, 63) +
  e(42, 51, 38, 25 + type * 4, c) +
  detail +
  eye(23, 46, 5) +
  t(ink, 2.8, 'M11 58Q17 62 23 58')
fish(
  'clownfish|clown fish|anemone fish',
  swimmer(
    orange,
    ink,
    repeat(2, (i) => p(white, 27 + i * 27, 28, 36 + i * 27, 26, 41 + i * 24, 75, 32 + i * 24, 75)) +
      e(51, 55, 10, 6, rust),
    p(ink, 62, 51, 96, 29, 96, 75) + p(orange, 72, 51, 93, 36, 93, 69),
    1,
  ),
  1,
)
fish(
  'blue-tang|tang fish|surgeonfish',
  swimmer(sky, gold, b(ink, 'M23 34Q54 23 82 53Q56 53 32 68L42 58L53 50Q47 34 23 34') + e(54, 43, 7, 6, sky)),
  1,
)
fish(
  'goldfish|pet fish',
  swimmer(
    orange,
    gold,
    b(gold, 'M12 62Q60 52 62 71Q31 87 12 62') + e(46, 52, 12, 6, rust) + d(39, 32, 4, white),
    b(orange, 'M66 51Q90 13 99 18Q87 51 98 81Q74 81 66 51'),
    1,
  ),
  1,
)
fish(
  'koi|koi carp|koi fish',
  rot(
    -18,
    50,
    50,
    swimmer(
      white,
      orange,
      e(22, 37, 9, 6, orange) +
        e(45, 45, 12, 18, orange) +
        d(67, 55, 8, ink) +
        e(34, 67, 8, 6, ink) +
        e(44, 57, 8, 4, sand),
    ),
  ),
)
fish(
  'bass|bass fish|sea bass',
  swimmer(
    pine,
    green,
    b(mint, 'M5 57Q54 51 78 57Q41 93 5 57') + repeat(7, (i) => d(35 + 5 * i, 39, 2, lime)),
  ),
)
fish(
  'salmon|salmon fish',
  swimmer(
    chrome,
    steel,
    b(pink, 'M5 56Q48 42 79 52Q72 68 15 67Z') + repeat(7, (i) => d(32 + 5 * i, 36 + (i % 2) * 4, 2, steel)),
  ),
)
fish(
  'trout|rainbow trout',
  swimmer(
    teal,
    chrome,
    b(cream, 'M9 60Q44 47 78 55Q49 86 9 60') +
      l(rose, 6, 24, 55, 68, 48) +
      repeat(10, (i) => d(26 + 5 * i, 40 + (i % 2) * 4, 2, night)),
  ),
)
fish(
  'tuna|bluefin tuna',
  swimmer(sea, gold, b(chrome, 'M4 53Q49 44 79 50Q44 98 4 53') + p(steel, 34, 56, 49, 54, 54, 62)),
)
fish(
  'carp',
  swimmer(
    wood,
    sand,
    repeat(3, (i) => repeat(3, (j) => t(cream, 3, 'M' + (33 + 12 * i) + ' ' + (35 + 12 * j) + 'q11 7 0 11'))),
  ),
)
fish(
  'perch',
  swimmer(
    lime,
    orange,
    repeat(4, (i) => p(pine, 28 + 12 * i, 27, 39 + 12 * i, 27, 33 + 12 * i, 56)) + e(44, 54, 8, 6, orange),
  ),
)
fish(
  'discus-fish|discus',
  swimmer(
    gold,
    rust,
    repeat(3, (i) => p(red, 30 + 13 * i, 19, 35 + 13 * i, 21, 44 + 10 * i, 84, 39 + 10 * i, 84)) +
      e(43, 55, 9, 7, orange),
    '',
    3,
  ),
)
fish(
  'betta|betta fish|siamese fighting fish',
  b(red, 'M20 42Q51 4 92 13L73 35L99 28L97 76L72 63L79 88L32 77Z') +
    p(aqua, 55, 52, 94, 30, 69, 50, 95, 74) +
    e(35, 48, 30, 14, sky) +
    eye(19, 47, 5) +
    p(sea, 35, 51, 62, 74, 41, 70),
)
fish(
  'angelfish|angel fish',
  p(gold, 42, 51, 94, 25, 91, 79) +
    p(ice, 8, 48, 63, 3, 55, 50, 64, 97) +
    p(night, 12, 48, 52, 22, 67, 50, 48, 75) +
    p(gold, 29, 33, 58, 48, 30, 69) +
    l(white, 4, 37, 34, 34, 69) +
    eye(22, 48, 4),
)
fish(
  'piranha',
  swimmer(
    chrome,
    red,
    p(red, 8, 57, 64, 51, 66, 71, 21, 74) +
      p(ink, 4, 55, 41, 56, 13, 66) +
      repeat(3, (i) => p(white, 9 + i * 7, 55, 15 + i * 7, 55, 13 + i * 7, 61)) +
      l(ink, 4, 15, 37, 27, 43),
    '',
    1,
  ),
)
fish(
  'anglerfish|angler fish|deep sea fish',
  p(night, 55, 61, 96, 38, 96, 83) +
    e(41, 61, 34, 26, steel) +
    p(ink, 6, 55, 44, 66, 14, 82) +
    repeat(4, (i) => p(white, 10 + i * 6, 56 + i * 2, 16 + i * 6, 58 + i * 2, 13 + i * 6, 65 + i * 2)) +
    t(steel, 5, 'M40 40Q43 3 17 9Q9 13 9 22') +
    d(9, 24, 8, lime) +
    d(32, 49, 8, mint) +
    eye(32, 50, 5),
  1,
)
fish(
  'swordfish|marlin|sailfish',
  p(steel, 24, 50, 69, 37, 92, 20, 85, 50, 94, 80, 72, 61) +
    p(sea, 32, 47, 50, 14, 76, 39) +
    e(52, 51, 30, 14, sky) +
    p(ice, 23, 54, 81, 50, 69, 64, 44, 65) +
    p(sky, 1, 51, 27, 47, 31, 56) +
    eye(36, 47, 4),
)
fish(
  'manta-ray|stingray|ray fish|manta',
  t(steel, 4, 'M48 53Q36 89 70 95') +
    b(teal, 'M2 22Q32 21 49 9Q68 21 98 22L53 71Q49 79 45 71Z') +
    b(aqua, 'M2 22Q25 34 48 21Q68 35 97 22L51 66Z') +
    pair(36, 31, 4) +
    m(p(ice, 30, 19, 32, 4, 42, 15)),
  1,
)
fish(
  'hammerhead-shark|hammerhead',
  p(steel, 43, 41, 7, 69, 36, 64, 50, 95, 64, 64, 94, 69, 57, 41) +
    e(50, 49, 14, 32, chrome) +
    r(15, 15, 70, 20, steel, 8) +
    m(d(16, 23, 10, chrome) + eye(14, 21, 5)) +
    p(ice, 42, 63, 58, 63, 50, 90),
)
fish(
  'whale-shark',
  swimmer(
    steel,
    night,
    repeat(7, (i) => d(27 + 6 * i, 37 + (i % 3) * 5, 2, white)) + l(white, 5, 9, 53, 40, 57),
  ),
)
fish(
  'seahorse|sea horse',
  t(orange, 16, 'M28 27Q60 0 66 32L48 54Q29 86 59 88Q81 81 60 72') +
    p(red, 62, 18, 83, 34, 68, 41, 80, 58, 48, 55) +
    r(12, 23, 36, 15, gold, 7) +
    e(47, 25, 17, 18, gold) +
    eye(44, 23, 6) +
    e(42, 57, 10, 18, cream),
  1,
)
fish(
  'narwhal|whale with a horn',
  p(teal, 59, 70, 97, 49, 90, 65, 98, 83) +
    e(46, 57, 37, 25, sky) +
    b(ice, 'M10 62Q40 65 80 57Q49 98 10 62') +
    p(gold, 22, 40, 4, 7, 37, 33) +
    l(orange, 4, 18, 29, 24, 25) +
    eye(26, 51, 5) +
    e(50, 61, 11, 7, sea),
  1,
)
fish(
  'orca|killer whale',
  b(ink, 'M5 64Q4 32 43 34L54 8L62 37L80 52L98 33L95 71L79 61Q41 92 5 64') +
    b(white, 'M6 61Q24 68 53 51L74 58Q53 80 17 73') +
    rot(-24, 30, 47, e(30, 47, 11, 6, white)) +
    eye(17, 52, 3, steel) +
    p(ink, 42, 61, 57, 90, 64, 62),
  1,
)
fish(
  'beluga|beluga whale',
  p(chrome, 61, 64, 93, 42, 91, 61, 99, 73) +
    b(ice, 'M2 57L15 51Q5 14 49 28Q68 38 84 57Q39 93 2 63') +
    e(40, 68, 11, 6, chrome) +
    eye(25, 46, 4) +
    l(steel, 3, 5, 58, 17, 61),
)
fish(
  'manatee|sea cow|dugong',
  e(78, 60, 19, 13, steel) +
    e(45, 54, 34, 25, chrome) +
    d(25, 47, 21, chrome) +
    m(d(19, 49, 4, ink)) +
    e(19, 59, 16, 10, steel) +
    d(15, 56, 3, ink) +
    e(38, 70, 8, 15, steel),
)
fish(
  'walrus',
  m(d(19, 50, 9, earth)) +
    face(wood, 38, 34) +
    pair(30, 44, 5) +
    m(b(white, 'M29 63L21 96Q42 85 40 63Z') + e(38, 60, 19, 13, sand)) +
    nose(ink, 53) +
    whiskers,
  1,
)
fish(
  'starfish|sea star',
  s(50, 54, 49, rust, 5, 0.53) +
    s(49, 52, 46, orange, 5, 0.43) +
    repeat(5, (i) => d(...polar(i * 72 - 90, 25, 49, 52), 4, gold)) +
    pair(41, 49, 4) +
    t(ink, 3, 'M45 58Q50 64 56 58'),
  1,
)
fish(
  'sand-dollar',
  e(50, 50, 44, 40, sand) +
    e(47, 44, 41, 35, cream) +
    repeat(5, (i) => rot(i * 72, 47, 44, e(47, 29, 5, 13, wood) + e(47, 16, 2, 5, white))),
)
fish(
  'scallop|scallop shell|clam shell',
  r(20, 71, 61, 17, rose, 4) +
    repeat(7, (i) => rot(-55 + i * 18, 50, 74, e(50, 43, 13, 33, i % 2 ? orange : pink))) +
    m(l(cream, 4, 47, 68, 27, 23)),
)
fish(
  'pearl|pearl in an oyster|oyster pearl',
  e(50, 42, 36, 29, violet) +
    e(50, 40, 28, 21, lilac) +
    e(50, 69, 45, 17, grape) +
    d(50, 50, 19, ice) +
    d(43, 44, 7, white) +
    b(lilac, 'M7 68Q49 79 94 65Q77 92 48 92Q19 92 7 68') +
    s(68, 27, 11, gold, 4),
  1,
)
fish(
  'nautilus|nautilus shell',
  e(57, 48, 37, 36, cream) +
    t(orange, 7, 'M70 83C25 90 11 26 52 23C92 18 84 64 59 61C43 59 43 34 58 37Q71 38 65 48') +
    p(cream, 26, 63, 7, 47, 14, 84, 39, 84) +
    eye(26, 60, 4),
)
fish(
  'hermit-crab',
  m(l(rust, 6, 26, 60, 15, 80) + l(orange, 7, 6, 74, 21, 54)) +
    e(44, 41, 35, 30, sand) +
    t(earth, 5, 'M44 68C5 64 24 19 48 30Q67 47 44 49') +
    e(51, 64, 32, 18, red) +
    m(d(35, 55, 8, white) + eye(35, 54, 5)),
)
fish(
  'sea-turtle|green sea turtle',
  m(rot(-34, 24, 42, e(21, 43, 20, 10, mint)) + rot(34, 30, 79, e(30, 79, 12, 7, pine))) +
    e(50, 22, 12, 19, mint) +
    pair(43, 15, 3) +
    e(50, 55, 30, 34, pine) +
    ng(50, 55, 18, lime) +
    repeat(6, (i) => ng(...polar(30 + 60 * i, 25, 50, 55), 7, green)),
  1,
)
fish(
  'sea-urchin|urchin',
  s(50, 50, 48, grape, 16, 0.59) +
    d(50, 50, 31, violet) +
    repeat(8, (i) => d(...polar(i * 45, 20), 4, lilac)) +
    d(50, 50, 10, grape),
)
fish(
  'cuttlefish',
  e(50, 38, 35, 34, orange) +
    e(50, 40, 26, 32, sand) +
    repeat(5, (i) => t(rust, 6, 'M' + (29 + i * 10) + ' 58q-8 23 3 29')) +
    m(d(30, 50, 9, white) + eye(30, 49, 5)) +
    repeat(3, (i) => d(38 + i * 12, 20, 3, cream)),
)
fish(
  'electric-eel|eel',
  t(teal, 18, 'M10 66Q25 83 36 47Q50 15 66 56Q80 81 86 49') +
    e(82, 41, 16, 11, green) +
    eye(86, 38, 4) +
    l(lime, 4, 5, 69, 24, 50, 30, 58, 49, 31),
)
fish(
  'lionfish',
  s(45, 50, 43, red, 13, 0.49) +
    e(45, 50, 30, 18, cream) +
    repeat(4, (i) => p(rust, 27 + i * 11, 31, 34 + i * 11, 31, 39 + i * 10, 69, 33 + i * 10, 69)) +
    p(red, 62, 53, 96, 26, 94, 74) +
    eye(20, 46, 5),
)
fish(
  'puffer-fish|pufferfish|puffer fish',
  p(orange, 68, 51, 97, 29, 97, 73) +
    s(42, 50, 40, gold, 14, 0.79) +
    e(41, 55, 31, 26, cream) +
    eye(25, 42, 7) +
    d(17, 57, 5, red) +
    repeat(5, (i) => d(36 + 6 * i, 34 + (i % 2) * 7, 3, rust)),
)
// Birds and fliers.
const feet = m(l(wood, 4, 43, 72, 43, 90, 34, 90))
const perch = (c, w, k, breast = '', head = '', bill = '', tail = '') =>
  feet +
  (tail || p(w, 63, 52, 96, 82, 63, 75)) +
  e(48, 54, 31, 27, c) +
  breast +
  e(34, 34, 20, 19, c) +
  head +
  (bill || p(k, 5, 35, 18, 27, 18, 40)) +
  eye(26, 30, 4) +
  rot(23, 61, 54, e(61, 54, 21, 11, w))
bird('robin|american robin|red robin', perch(wood, earth, gold, e(36, 58, 19, 19, orange)), 'garden', 1)
bird(
  'cardinal|northern cardinal|red cardinal',
  perch(
    red,
    rose,
    orange,
    e(36, 60, 15, 18, orange),
    p(red, 22, 20, 49, 2, 52, 34) + p(ink, 14, 24, 35, 34, 23, 52, 14, 36),
  ),
  'snow',
  1,
)
bird(
  'blue-jay|jay',
  perch(
    sky,
    sea,
    night,
    e(40, 59, 20, 19, ice),
    p(sky, 22, 20, 57, 5, 52, 36) + p(white, 14, 39, 46, 28, 48, 44, 26, 50) + l(night, 4, 20, 36, 42, 28),
  ),
  'forest',
  1,
)
bird(
  'sparrow|house sparrow',
  perch(sand, wood, earth, e(45, 62, 20, 17, cream), e(35, 24, 19, 9, earth) + l(ink, 5, 21, 32, 45, 36)),
  'garden',
)
bird(
  'finch|goldfinch',
  perch(gold, night, orange, e(40, 58, 18, 19, cream), p(ink, 14, 27, 27, 14, 40, 20, 24, 32)),
  'garden',
)
bird('bluebird|blue bird', perch(sky, sea, ink, e(38, 61, 20, 19, sand), e(38, 40, 9, 6, ice)), 'garden')
bird('canary', perch(gold, orange, rust, e(40, 61, 21, 19, cream), d(24, 31, 7, white)), 'room')
bird(
  'chickadee',
  perch(
    white,
    steel,
    ink,
    e(38, 60, 18, 17, cream),
    e(34, 24, 19, 11, night) + p(ink, 14, 35, 41, 44, 28, 53),
  ),
  'forest',
)
bird(
  'pigeon|rock pigeon',
  perch(chrome, steel, rust, e(42, 48, 22, 17, teal), e(33, 32, 20, 17, steel) + d(26, 30, 6, orange)),
  'city',
)
bird(
  'raven|crow|black crow',
  perch(
    night,
    ink,
    ink,
    p(steel, 32, 51, 44, 68, 50, 41),
    e(28, 29, 8, 6, ice),
    p(ink, 1, 41, 16, 25, 23, 36),
  ),
  'graveyard',
  1,
)
bird(
  'magpie',
  perch(
    night,
    teal,
    steel,
    e(38, 59, 19, 18, white),
    d(26, 30, 6, white),
    '',
    p(ink, 56, 49, 98, 96, 66, 80),
  ),
  'forest',
)
bird(
  'budgie|budgerigar|parakeet',
  perch(
    lime,
    green,
    wood,
    e(34, 59, 14, 16, mint),
    e(33, 32, 18, 19, gold) + d(31, 44, 4, sky),
    p(cream, 12, 30, 23, 32, 18, 44),
    p(teal, 62, 49, 93, 94, 67, 74),
  ),
  'room',
)
bird(
  'cockatiel',
  perch(
    chrome,
    steel,
    wood,
    e(38, 57, 19, 19, ice),
    p(gold, 17, 26, 50, 1, 45, 28) + e(31, 35, 17, 17, gold) + d(37, 38, 6, orange),
  ),
  'room',
)
bird(
  'cockatoo',
  perch(
    white,
    chrome,
    night,
    '',
    s(42, 22, 21, gold, 7, 0.45) + d(31, 34, 17, white),
    b(night, 'M18 25Q3 34 12 47L22 37Z'),
  ),
  'jungle',
)
bird(
  'macaw|scarlet macaw',
  perch(
    red,
    sky,
    night,
    p(gold, 46, 52, 68, 76, 28, 69),
    e(28, 34, 13, 12, white),
    b(gold, 'M22 27Q1 24 8 46L25 39Z'),
    p(sea, 59, 51, 95, 98, 71, 79),
  ),
  'jungle',
)
bird(
  'toucan|toco toucan',
  p(ink, 65, 52, 94, 89, 68, 80) +
    e(65, 54, 20, 31, ink) +
    d(56, 34, 20, ink) +
    e(52, 44, 13, 18, white) +
    b(gold, 'M45 27Q2 9 2 43L46 41') +
    p(red, 12, 21, 3, 30, 2, 44, 13, 41) +
    d(52, 30, 7, aqua) +
    eye(52, 30, 4) +
    l(gold, 5, 53, 82, 75, 82),
  'jungle',
  1,
)
bird(
  'woodpecker',
  perch(
    night,
    ink,
    steel,
    e(39, 59, 18, 15, white),
    p(red, 15, 26, 45, 4, 50, 30) + e(34, 34, 15, 7, white),
    p(ink, 1, 29, 21, 27, 17, 34),
  ),
  'forest',
)
bird(
  'puffin|atlantic puffin',
  m(e(32, 89, 13, 6, orange)) +
    e(51, 54, 28, 36, ink) +
    e(45, 60, 21, 29, white) +
    d(45, 29, 23, night) +
    e(38, 35, 17, 14, white) +
    p(orange, 6, 42, 23, 30, 29, 48) +
    p(red, 6, 42, 22, 31, 17, 45) +
    eye(34, 31, 5) +
    e(71, 57, 9, 21, night),
  'islands',
  1,
)
bird(
  'kingfisher',
  perch(teal, sky, night, e(40, 61, 17, 16, orange), e(36, 38, 12, 6, white), p(ink, 0, 37, 18, 27, 18, 36)),
  'lake',
)
bird(
  'hummingbird',
  p(teal, 44, 48, 69, 8, 70, 34, 55, 54) +
    p(pine, 60, 58, 90, 96, 65, 76, 71, 89) +
    rot(43, 52, 54, e(52, 54, 25, 12, mint)) +
    d(33, 39, 12, green) +
    p(ink, 1, 49, 24, 38, 26, 43) +
    eye(32, 36, 4) +
    d(32, 49, 6, rose) +
    b(teal, 'M46 54Q62 30 97 25Q80 54 46 54'),
  'garden',
  1,
)
bird(
  'mallard|mallard duck',
  perch(
    wood,
    steel,
    gold,
    e(36, 58, 16, 17, earth),
    d(32, 32, 19, pine) + l(white, 5, 23, 48, 49, 44),
    r(2, 32, 19, 8, gold, 3),
  ),
  'lake',
)
bird(
  'duckling|baby duck',
  perch(gold, cream, orange, '', m(d(35, 34, 5, orange)), r(3, 33, 19, 8, orange, 4)),
  'lake',
)
bird(
  'pelican',
  e(59, 65, 32, 19, white) +
    r(44, 25, 13, 52, white, 6) +
    d(47, 26, 15, white) +
    b(gold, 'M2 30H43Q41 64 2 30') +
    l(orange, 4, 4, 31, 43, 27) +
    eye(43, 24, 4) +
    e(70, 59, 22, 9, chrome) +
    l(orange, 5, 39, 80, 68, 80),
  'ocean',
)
bird(
  'seagull|gull',
  b(white, 'M49 52Q35 17 1 27L40 60L71 52Q85 25 99 15Q63 21 49 52') +
    p(ink, 1, 27, 24, 26, 18, 42) +
    p(ink, 99, 15, 79, 22, 88, 34) +
    e(48, 56, 23, 12, chrome) +
    d(27, 48, 12, white) +
    p(gold, 7, 50, 19, 46, 21, 55) +
    eye(25, 46, 3),
  'ocean',
)
bird(
  'swallow|barn swallow',
  p(
    night,
    12,
    54,
    4,
    55,
    19,
    49,
    36,
    48,
    75,
    4,
    59,
    45,
    95,
    25,
    68,
    55,
    97,
    83,
    58,
    65,
    73,
    96,
    37,
    66,
    16,
    64,
  ) +
    e(40, 57, 23, 7, white) +
    d(21, 51, 7, rust) +
    eye(18, 47, 3),
)
bird(
  'crane-bird|crane|japanese crane',
  m(l(ink, 3, 45, 63, 40, 94, 33, 94)) +
    e(56, 54, 25, 16, white) +
    t(white, 10, 'M40 53Q19 37 49 19') +
    d(47, 17, 10, white) +
    e(45, 10, 8, 4, red) +
    p(wood, 51, 15, 82, 23, 51, 22) +
    p(ink, 48, 51, 89, 62, 68, 74) +
    eye(47, 17, 3),
  'lake',
)
bird(
  'heron|egret',
  m(l(gold, 3, 45, 63, 42, 91, 34, 93)) +
    e(51, 55, 27, 16, chrome) +
    t(ice, 9, 'M39 52Q15 46 31 29L39 17') +
    d(37, 14, 10, ice) +
    p(gold, 29, 11, 2, 24, 30, 17) +
    p(steel, 45, 41, 85, 65, 52, 64) +
    eye(34, 12, 3),
  'lake',
)
bird(
  'ostrich',
  m(l(sand, 5, 46, 65, 40, 92, 33, 92)) +
    e(55, 56, 30, 20, ink) +
    r(28, 17, 9, 39, sand, 5) +
    e(31, 14, 13, 10, sand) +
    p(orange, 9, 18, 22, 14, 23, 19) +
    eye(26, 12, 4) +
    e(60, 55, 16, 12, white) +
    p(white, 78, 55, 92, 32, 89, 59),
  'savanna',
)
bird(
  'kiwi-bird',
  e(56, 51, 35, 31, earth) +
    e(49, 47, 29, 23, wood) +
    m(l(orange, 5, 37, 73, 37, 86, 30, 86)) +
    p(gold, 4, 81, 22, 46, 30, 54) +
    eye(31, 44, 5),
  'forest',
)
bird(
  'vulture|buzzard',
  perch(
    earth,
    night,
    wood,
    e(43, 48, 22, 13, white),
    e(34, 28, 20, 18, rose),
    b(gold, 'M20 27Q1 26 9 46L25 37'),
  ),
  'canyon',
)
bird(
  'falcon|peregrine falcon',
  perch(
    steel,
    night,
    gold,
    e(41, 57, 21, 22, sand),
    p(cream, 15, 41, 42, 24, 38, 48) + p(ink, 16, 30, 35, 28, 26, 50),
    p(gold, 3, 39, 20, 27, 18, 38),
  ),
  'mountains',
)
bird(
  'barn-owl|white owl',
  m(e(30, 51, 18, 30, wood)) +
    e(50, 50, 28, 40, sand) +
    m(e(36, 33, 20, 22, white)) +
    p(white, 17, 34, 50, 69, 83, 34) +
    pair(35, 32, 7) +
    p(wood, 44, 44, 56, 44, 50, 55) +
    m(l(wood, 4, 30, 88, 44, 88)),
  'forest',
)
bird(
  'snowy-owl|arctic owl',
  m(e(31, 52, 18, 32, chrome)) +
    e(50, 53, 31, 38, ice) +
    e(50, 33, 35, 27, white) +
    m(
      d(35, 31, 11, gold) +
        p(steel, 20, 15, 39, 19, 37, 24) +
        l(steel, 4, 35, 66, 41, 70) +
        l(steel, 4, 35, 78, 41, 82),
    ) +
    pair(35, 32, 6) +
    p(night, 44, 43, 56, 43, 50, 54),
  'snow',
)
