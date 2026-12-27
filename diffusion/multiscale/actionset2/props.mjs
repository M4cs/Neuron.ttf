/**
 * Additional original training illustrations for Neuron's action vocabulary.
 * Every foreground and every partner is a separate model subject. The open
 * areas in the artwork are meant to be covered by a second sampled layer.
 * The illustrations, paths and rasterizer are used only by the trainer.
 */
import {
  add, repeat, rect as r, oval as o, dot as d, poly as p, path as b, trace as t,
  line as l, both as mirror, spin, star, ngon, wheel, group, place, ice, white,
  cream, gold, rust, orange, pink, rose, wine, red, ink, night, steel, chrome,
  aqua, sky, sea, teal, lime, green, pine, mint, earth, wood, sand, violet,
  lilac, grape,
} from '../../expand/studio.mjs'
import { poses } from './poses.mjs'
export { poses }
let order = 0
const sport = 'Activities', food = 'Food & Drink', ride = 'Travel & Places'
function prop(id, body, category = 'Objects') {
  const pose = poses[order++]
  if (pose?.name !== 'action-' + id) throw Error('Wrong prop order ' + id)
  add([pose.name, ...pose.aliases].join('|'), body, category, pose.scene, 1)
}
const glint = (x, y, z = 6, c = white) => star(x, y, z, c, 4, 0.37)
const screw = (x, y, c = white) => d(x, y, 1.7, c)
const shadow = (x, y, z) => o(x, y, z, 3.2, '292137')
const leaf = (x, y, scale, a, c=lime) => group('translate('+x+' '+y+') rotate('+a+') scale('+scale+')',
  b(c,'M0 0Q6 -14 21 -9Q18 5 0 0Z')+l(pine,1.8,1,0,12,-6))
const plank = (x, y, w) => r(x,y,w,11,earth,2)+r(x,y,w,7,sand,2)+r(x+4,y+1,w/3,2,cream,1)
const tire = (x, y, z) => wheel(x,y,z,ink,chrome)+d(x-1,y-1,z*.27,night)+d(x-2,y-2,z*.18,white)
const droplet = (x,y,z,a,c) => group('translate('+x+' '+y+') rotate('+a+') scale('+z+')',
  b(c,'M0 6C-14 -13 11 -15 0 6Z'))
const orb = (x,y,z,c) => d(x,y,z,ink)+d(x,y-1,z-1.5,c)+o(x-z*.28,y-z*.41,z*.29,z*.16,white)

// 1. An open-front sightseer. Glass stays clear of both sampled faces.
prop('bus',
  r(3,48,95,20,ink,4)+r(50,28,46,26,red,2)+
  r(52,30,42,22,night,2)+
  repeat(3,j=>r(54+14*j,31,11,16,sky,1)+p(ice,54+14*j,31,65+14*j,31,54+14*j,41))+
  r(50,24,48,7,red,2)+r(52,24,43,3,white,1)+
  l(night,4,48,50,48,40)+l(night,4,12,51,9,42)+l(night,3,6,44,12,40)+
  p(ice,2,51,6,32,12,32,8,52)+l(red,3,3,51,6,30,14,30)+
  r(2,49,96,15,red,2)+r(2,52,96,3,cream)+r(28,57,44,3,wine)+
  r(34,48,3,16,wine)+d(6,58,3,white)+r(1,63,7,4,chrome,1)+
  r(92,54,6,5,gold)+t(white,2.3,'M44 59H55M61 59H66')+
  tire(18,66,10)+tire(80,66,10),ride)

// 2. Checker-sill city cab, low enough for a second occupant.
prop('taxi',
  r(5,49,90,16,ink,6)+
  l(ink,4,31,52,25,43)+l(night,3,23,46,29,40)+
  b(night,'M49 42Q55 40 55 48H49Z')+
  p(ice,16,50,21,38,24,38,21,50)+l(gold,3,15,50,21,37,25,37)+
  p(ink,77,47,80,34,86,34,94,50)+p(chrome,82,39,85,39,91,48,80,48)+
  r(74,29,18,8,ink,2)+r(75,29,16,5,cream,2)+repeat(3,i=>r(77+i*4,30,2,3,ink))+
  b(gold,'M1 57Q2 47 13 47L23 44H32V48H77V45H91Q98 45 99 52V61H2Z')+
  r(2,54,95,7,orange,1)+r(22,49,58,6,white)+
  repeat(9,j=>r(22+6*j,49,3.2,3,ink)+r(25+6*j,52,3.2,3,ink))+
  r(42,57,6,2.4,ink,1)+r(64,57,6,2.4,ink,1)+
  l(white,2.8,4,52,14,49)+d(5,56,3,white)+r(94,49,5,7,red,1)+
  r(1,60,10,4,chrome,1)+r(90,60,9,4,chrome,1)+tire(20,62,10)+tire(80,62,10),ride)

// 3. Hand-lettered chalk addition, geometric proof and a piece of chalk.
prop('blackboard',
  l(earth,6,16,73,9,92)+l(earth,6,65,73,71,92)+
  r(1,8,79,70,earth,4)+r(2,8,77,65,sand,3)+r(7,13,67,55,pine,1)+
  l(teal,2.3,10,65,10,16,71,16)+
  t(white,3.5,'M14 25Q23 16 24 25L15 35H25 M31 29H41 M36 24V34 M48 25Q57 16 58 25L49 35H59')+
  l(cream,3,29,44,42,44)+l(cream,3,29,50,42,50)+l(white,3,56,55,56,41,47,51,60,51)+
  l(aqua,2.6,13,45,13,61,27,61,13,45)+l(aqua,2,13,56,18,56,18,61)+
  r(1,71,80,5,wood,2)+r(36,67,14,5,orange,1)+r(20,68,9,3,white)+
  l(white,5,64,55,82,65)+l(orange,8,82,65,94,71)+l(cream,3,84,63,95,69))

// 4. The arc passes over the actor. The center stays open to admit tall heads.
prop('juggling',
  t(ice,3.5,'M9 61Q7 45 20 34 M28 28L33 26 M68 26L75 31 M86 41Q95 54 88 66')+
  t(chrome,2.5,'M3 51Q2 42 8 36M95 48L96 54')+
  orb(13,73,12,sky)+orb(50,22,12,red)+orb(88,78,11,gold)+
  t(white,2.5,'M27 72L29 66M73 72L71 64')+
  glint(74,13,6,gold)+glint(18,18,5,aqua),sport)

// 5. Layered, individually articulated primaries and coverts.
prop('wings',mirror(
  b(sea,'M49 66Q39 39 23 37Q9 32 3 17Q-2 33 8 44L3 43Q5 56 18 61L12 62Q17 72 31 72L26 77Q34 84 49 76Z')+
  b(ice,'M48 66Q42 42 23 39Q9 34 4 22Q2 46 22 50L7 47Q12 59 27 60L17 63Q21 70 36 70L30 76Q36 80 48 74Z')+
  b(white,'M46 57Q42 42 24 38Q8 32 4 20Q3 33 15 41Q25 46 32 46Q22 48 14 42Q17 53 33 54Q28 57 23 56Q26 62 37 64L33 68Q42 69 46 57Z')+
  t(sky,2.6,'M35 47Q25 50 25 43M31 56Q40 58 40 51M42 61Q38 64 36 62')+
  glint(17,25,5,white)
)+o(50,70,8,7,white))

// 6. A low apron sink. The faucet, water stream and crockery flank the opening.
prop('sink',
  t(night,8,'M9 57V39Q9 26 21 26Q31 26 31 36')+
  t(chrome,5,'M8 57V39Q8 26 21 26Q31 26 31 36')+
  l(white,2.5,8,42,8,33,12,29)+l(aqua,4,31,36,31,57)+
  r(26,33,10,5,steel,1)+r(2,47,13,5,red,2)+
  spin(-22,71,48,o(71,48,15,16,sky)+o(71,48,11,12,white)+o(71,48,8,9,ice))+
  spin(17,84,48,r(78,40,14,18,orange,3)+r(80,40,10,3,white))+
  r(8,56,84,21,night,7)+r(9,56,82,18,chrome,6)+r(14,62,72,8,steel,3)+
  r(1,54,98,8,steel,3)+r(2,54,96,4,ice,2)+
  repeat(7,j=>d(20+j*10,[53,52,48,52,51,51,52][j],j%2?5:7,white))+
  d(21,40,4,ice)+d(41,37,3,white)+d(74,28,5,aqua)+d(73,27,2,white)+
  l(aqua,4,50,54,50,65)+d(28,51,3,aqua)+glint(92,30,7,white),food)

// 7. An upright vacuum with dust trail and its handle extended toward the user.
prop('vacuum',
  shadow(38,93,34)+
  t(ink,4,'M47 66Q94 74 83 93Q76 99 62 92')+
  l(steel,6,44,57,76,11)+l(ice,2,51,44,74,11)+l(night,9,70,16,77,7,91,11)+
  l(chrome,3,77,5,88,9)+
  spin(31,48,54,
    r(36,25,24,56,ink,9)+r(37,28,22,50,red,8)+r(37,36,22,29,wine,4)+
    r(40,38,14,22,aqua,3)+p(ice,40,40,52,40,40,52)+
    repeat(3,i=>r(44,67+i*3,10,1.8,cream,1))+d(48,32,3,white))+
  b(night,'M9 82L24 74H44L60 85V92H9Z')+r(7,82,54,9,red,3)+r(7,88,54,6,night,2)+
  r(11,84,28,3,cream,1)+tire(48,85,9)+d(13,70,4,sand)+d(4,80,2.7,wood)+
  glint(19,56,6,white))

// 8. A striped show-jumping obstacle with crossed oak rails and feet.
prop('hurdle',
  mirror(l(earth,6,15,61,50,41)+l(sand,3,15,60,50,40))+
  mirror(r(8,34,10,35,earth,2)+r(9,33,8,33,sand)+p(cream,7,35,13,28,19,35)+
    r(2,65,23,6,earth,2)+r(4,65,19,3,sand,1)+d(13,50,2,earth))+
  r(6,37,88,10,night,2)+r(5,36,90,8,white,1)+
  repeat(5,i=>p(red,5+i*18,44,9+i*18,36,18+i*18,36,14+i*18,44))+
  r(22,49,56,4,wood,1)+r(23,49,54,2,cream,1)+
  mirror(screw(13,40,ink)),sport)


// 9. A compact blue-shadowed snowball with loose flakes peeling away.
prop('snowball',
  t(chrome,5,'M46 32L76 25M51 64L84 68')+
  t(ice,3,'M68 42L93 37M78 54L97 54')+
  b(sky,'M8 33Q12 18 28 19Q41 12 53 23Q68 25 66 44Q73 58 58 72Q46 86 28 81Q12 82 7 66Q-4 55 8 33Z')+
  d(35,47,29,ice)+d(24,58,17,ice)+d(50,60,13,chrome)+
  b(white,'M9 47Q8 32 20 28Q34 15 51 26Q66 34 59 50L49 46L43 56L33 49Q23 61 9 47Z')+
  d(17,40,4,ice)+d(27,31,4,ice)+d(41,35,4,ice)+
  d(41,63,4,white)+d(24,69,3,chrome)+d(8,76,4,white)+d(75,78,3,white)+glint(79,17,6,white),sport)

// 10. A padded gym beam. The top is flat for a broad contact patch.
prop('balance-beam',
  mirror(r(14,45,8,18,steel,2)+l(chrome,3,18,48,18,59)+r(7,58,22,7,sea,2)+r(9,58,17,3,sky,1))+
  r(1,37,98,13,earth,3)+r(1,35,98,11,wood,3)+r(1,35,98,6,sand,3)+
  l(cream,2,4,36,96,36)+mirror(r(5,37,5,10,wine,1)+screw(18,45)))

// 11. A sloth's handhold, with a secondary fork at the tip.
prop('branch',
  b(earth,'M1 45Q36 48 62 40L75 32L87 33L74 43L88 45L94 51Q83 56 64 54Q36 63 6 61Z')+
  b(wood,'M2 45Q35 49 61 41L77 32L84 33L69 45L90 47L91 50L63 49Q37 57 4 55Z')+
  t(sand,3,'M10 49Q32 53 51 46')+o(7,53,5,8,sand)+o(7,53,2,4,earth)+
  l(earth,4,27,47,22,34)+leaf(22,36,.95,213,green)+leaf(24,40,1.1,-13)+
  leaf(76,37,1.02,-2,green)+leaf(78,37,.78,249)+leaf(79,49,1,37,lime)+
  leaf(87,53,.9,137,green)+d(67,50,3,sand))

// 12. Knotted rope and climbing carabiner with a narrow center.
prop('rope',
  t(earth,10,'M47 4Q47 47 52 83')+
  t(gold,6,'M46 4Q46 47 51 83')+
  repeat(8,j=>l(cream,2.5,43+j*.61,6+j*10,49+j*.61,2+j*10))+
  repeat(3,j=>spin(-16,47+j,19+28*j,
    r(39+2*j,14+28*j,16,11,earth,4)+r(39+2*j,13+28*j,16,8,orange,4)+
    l(cream,3,42+2*j,16+28*j,49+2*j,16+28*j)))+
  t(night,6,'M57 85Q62 94 53 96Q45 97 47 90L53 81Z')+l(chrome,3,47,90,52,83)+
  l(red,5,56,85,58,91),sport)

// 13. A foamy oval reflected puddle with twin splash crowns.
prop('splash',
  o(50,61,46,12,sea)+o(50,59,43,10,sky)+o(49,58,34,6,aqua)+
  mirror(
    b(aqua,'M43 63Q12 67 7 48L3 40L16 44L20 33L27 47L33 38L36 51Q43 56 49 56Z')+
    b(ice,'M44 61Q16 63 8 45Q16 51 20 47L21 41L26 53L34 49L32 58Z')+
    droplet(8,34,.92,-20,sky)+droplet(33,33,.85,24,ice)+
    d(3,52,2.5,ice)+d(18,28,2.7,ice)+o(21,69,6,1.7,aqua)
  )+o(50,62,15,2.4,ice)+o(56,68,11,1.6,aqua))

// 14. Mid-flip. The skillet catches the stack while the top cakes turn.
function pancake(x,y,a,z=1) {
  return group('translate('+x+' '+y+') rotate('+a+') scale('+z+')',
    o(0,2,17,6,earth)+o(0,0,17,6,orange)+o(0,-1,16,5,cream)+o(-1,-1,12,3.4,gold)+
    l(white,2.2,-12,-3,-8,-4,-2,-4))
}
prop('pancakes',
  l(ink,7,48,74,93,56)+l(red,10,74,63,94,55)+l(cream,2.5,78,59,92,53)+
  b(night,'M4 69Q11 94 35 89Q55 89 65 69Z')+o(34,69,31,10,steel)+o(34,68,27,7,ink)+
  t(chrome,3,'M13 79Q24 86 37 85')+
  pancake(34,65,3,1.15)+pancake(31,57,-4,1.16)+pancake(34,45,9,1.09)+
  pancake(27,21,-24,1.2)+
  l(ice,2.5,8,34,11,40)+l(white,3,4,45,8,51)+t(ice,3,'M53 24Q58 30 57 39')+
  glint(9,11,6,white)+glint(48,8,4,gold),food)

// 15. A garden spade with a fresh mound and clumps of soil.
prop('shovel',
  o(37,89,35,8,earth)+b(wood,'M4 87L13 77L22 78Q29 66 42 76L51 80L64 88Z')+
  d(19,83,3,sand)+d(42,80,4,sand)+d(58,68,5,wood)+d(8,66,4,earth)+
  l(earth,9,33,73,73,21)+l(sand,5,32,71,71,20)+
  t(ink,7,'M70 26L70 6L90 19L70 26Z')+l(red,7,69,6,90,19)+l(cream,2.5,72,5,86,14)+
  spin(37,35,67,b(night,'M18 58H52V71Q52 84 35 90Q18 83 18 71Z')+
    b(chrome,'M20 58H50V71Q50 82 35 87Q20 81 20 71Z')+
    p(steel,35,59,47,59,47,72,35,84)+r(31,51,8,20,steel,3)+l(white,3,24,62,24,71,27,76))+
  d(12,92,4,wood)+d(53,90,6,wood)+d(61,88,3,cream))

// 16. A fetching stick. Its middle remains clear for the muzzle.
prop('stick',
  b(earth,'M4 48L27 47L15 37L22 33L40 46L84 43L92 38L98 46L91 54L55 57L75 64L67 69L44 58L4 61Z')+
  b(wood,'M4 48L30 47L17 37L22 34L39 46L85 43L92 39L96 45L89 50L9 56Z')+
  l(sand,3,18,50,46,48,76,46)+o(6,54,5,8,sand)+o(6,54,2,4,earth)+
  leaf(77,46,.82,-12,green)+leaf(79,45,.65,235,lime)+d(63,52,2,earth))


// 17. A hollow surf barrel. The curling foam stops short of the board.
prop('surf-wave',
  b(sea,'M1 76Q11 62 24 69Q66 73 66 39Q64 21 41 23Q54 9 73 18Q98 29 98 61Q99 77 91 83H18Z')+
  b(sky,'M8 77Q56 88 69 47Q75 25 49 21Q94 13 93 66L86 76Z')+
  b(aqua,'M47 76Q99 55 65 21Q100 28 96 64L85 75Z')+
  b(ice,'M34 29Q34 17 46 16Q53 7 66 11Q81 8 84 21Q96 21 96 34Q90 25 76 28Q75 20 66 20L60 25Q45 20 38 33Z')+
  t(white,4,'M43 21Q47 17 54 20M63 16Q70 12 77 17M87 58Q81 75 67 76')+
  d(28,21,3.5,ice)+d(34,15,2,white)+
  b(white,'M2 75Q11 63 25 69L34 75Q46 79 58 78Q36 89 14 81Z')+
  spin(4,41,65,b(wine,'M13 63Q27 60 69 65Q63 77 27 71L12 67Z')+
    b(orange,'M12 61Q19 66 67 63Q65 69 42 69Q16 69 12 61Z')+
    l(cream,2.2,19,64,36,66,50,66)),sport)

// 18. Separate, fore-shortened forepaws can frame a small held object.
function paw(){
  return b(earth,'M26 65C-2 77 2 42 19 36Q32 31 34 55L48 60L43 73Z')+
    b(sand,'M9 57Q19 43 30 47L44 65L42 70L29 63Q18 69 9 57Z')+
    d(20,52,14,cream)+d(9,42,7,cream)+d(19,36,8,cream)+d(30,40,7,cream)+
    d(10,42,4,rose)+d(19,36,4,pink)+d(30,41,4,rose)+
    b(rose,'M11 56Q14 48 20 48Q27 47 29 56Q28 61 20 59Q12 62 11 56Z')+d(18,52,2,pink)
}
prop('paws',mirror(spin(-9,19,52,paw())))

// 19. Chopping board with cut vegetables and an angled chef's knife.
prop('prep-counter',
  plank(2,58,96)+o(39,58,35,5,sand)+
  r(4,60,91,4,wood,1)+screw(11,63,earth)+screw(88,63,earth)+
  r(20,49,59,10,cream,4)+r(19,54,62,5,wood,2)+
  d(14,48,10,red)+d(10,43,3,white)+star(14,39,6,green,5,.5,18)+
  leaf(76,50,1.03,-20,green)+leaf(78,55,.9,11,lime)+
  d(85,51,7,green)+d(90,48,5,lime)+
  spin(-18,38,47,p(orange,21,43,55,40,55,52,21,51)+o(55,46,4,6,cream))+
  repeat(3,i=>o(28+i*9,53,4.8,4.1,orange)+o(27+i*9,52,2,2,gold))+
  spin(-13,61,40,b(steel,'M41 37H68V49H51Q42 49 41 37Z')+
    b(ice,'M42 38H67V46H51Q45 45 42 38Z')+r(66,35,23,8,night,3)+screw(75,39)+screw(83,39)),food)

// 20. Two supports, logs, embers and toasted marshmallows below an open hand.
prop('campfire-spit',
  shadow(39,78,34)+l(earth,10,14,78,54,68)+l(wood,9,19,68,58,78)+
  d(58,78,4,sand)+d(14,78,4,cream)+
  b(red,'M17 65Q7 56 22 45L25 53L34 34Q48 40 47 53L56 47Q66 67 45 71Z')+
  b(gold,'M24 65Q20 56 33 51V42Q45 56 48 66Q34 75 24 65Z')+
  b(cream,'M28 66L39 53L43 67Q35 72 28 66Z')+
  l(earth,5,4,74,9,37,4,30)+l(wood,5,9,39,14,31)+
  l(earth,5,69,77,65,32,59,26)+l(sand,4,65,32,70,24)+
  spin(-7,46,33,l(earth,4,6,31,92,31)+r(73,27,24,8,wood,3)+l(sand,2,76,28,92,28)+
    repeat(3,j=>r(16+15*j,23,14,16,orange,4)+r(16+15*j,23,14,11,white,4)+
      d(20+15*j,28,1.6,cream)+r(19+15*j,34,7,2,wood,1)))+
  d(13,19,2,gold)+glint(52,13,4,cream)+d(75,64,2,orange),food)

// 21. A single spoked wheel with two visible crank pedals.
function spoked(x,y,z,c=red){
  return group('translate('+x+' '+y+') scale('+(z/30)+')',
    d(0,0,30,ink)+d(0,0,24,chrome)+d(0,0,21,night)+
    repeat(5,j=>spin(j*36,0,0,l(steel,2,-22,0,22,0)))+
    d(0,0,7,c)+d(0,0,3,ice)+t(white,2.8,'M-22 -8Q-16 -22 -4 -23'))
}
prop('unicycle',
  spoked(50,64,35)+l(steel,8,50,8,50,35)+l(white,2,48,11,48,32)+
  l(red,7,50,29,44,35,50,63)+l(orange,3,49,33,49,53)+
  r(30,4,40,11,ink,5)+b(red,'M28 4Q45 10 71 2Q72 9 54 12H40Q31 11 28 4Z')+
  l(chrome,5,34,77,50,64,65,51)+d(50,64,5,white)+d(50,64,2.7,ink)+
  r(23,74,17,7,gold,2)+r(59,48,17,7,gold,2),sport)

// 22. Foreground arc of a pool ring. The open middle preserves the swimmer.
prop('swim-ring',
  o(50,64,49,8,sky)+o(50,64,43,5,aqua)+
  mirror(b(red,'M4 54Q1 35 31 32L34 41Q12 43 21 55Z'))+
  b(wine,'M4 45Q14 57 50 56Q87 56 96 45Q105 66 66 69H31Q-3 67 4 45Z')+
  b(red,'M4 44Q17 52 50 52Q83 52 96 44Q103 63 64 66H36Q-2 63 4 44Z')+
  mirror(p(white,19,50,34,52,30,65,14,61)+l(cream,3,10,48,14,50))+
  r(43,53,16,5,orange,2)+t(cream,2.3,'M40 54H57')+
  d(9,37,3,ice)+d(94,36,4,white)+o(58,69,13,2,ice)+o(14,69,7,1.5,white),sport)

// 23. A stand with adjustable boom and a coiled audio cable.
prop('microphone-stand',
  t(ink,3,'M25 30Q9 82 40 87Q100 100 74 85Q61 81 63 92')+
  l(night,6,29,34,29,88)+l(chrome,2,27,40,27,82)+
  l(night,6,6,95,29,84,52,95)+l(ink,6,29,85,29,97)+
  l(ink,6,18,43,63,21)+l(chrome,3,24,38,62,19)+r(23,55,12,12,night,2)+r(23,55,12,5,red,2)+
  d(29,37,7,night)+screw(29,37)+
  spin(24,65,20,
    r(48,11,30,20,ink,5)+r(50,13,22,14,steel,4)+r(60,13,5,14,red)+
    r(67,5,24,31,ink,9)+r(69,6,19,27,chrome,8)+r(72,7,12,23,ice,6)+
    repeat(3,j=>l(night,2.6,70,14+j*6,84,14+j*6))))

// 24. A film slate with high contrast diagonals.
prop('clapperboard',
  r(5,41,90,47,ink,4)+r(8,49,84,36,night,2)+
  l(white,3,15,61,84,61)+l(white,3,15,75,84,75)+
  l(white,3,37,62,37,81)+l(white,3,64,62,64,81)+
  r(14,53,22,4,gold,2)+r(42,53,36,4,ice,2)+
  l(cream,3,22,67,25,65,25,71)+l(cream,3,47,66,53,66,47,71,53,71)+screw(74,68,red)+
  r(4,36,92,13,ink,1)+repeat(4,j=>p(white,9+j*21,48,16+j*21,37,27+j*21,37,20+j*21,48))+
  spin(-17,12,36,r(4,24,92,13,ink,1)+repeat(4,j=>p([red,gold,aqua,white][j],9+j*21,25,16+j*21,36,27+j*21,36,20+j*21,25)))+
  r(3,30,12,19,steel,2)+screw(9,35)+screw(9,44))


// 25. White interior accepts an independently generated thought subject.
prop('thought-bubble',
  d(7,82,5.5,chrome)+d(6,81,4,white)+d(19,70,8,chrome)+d(19,69,6,white)+
  b(chrome,'M16 58C-4 48 6 23 25 25C30 7 52 5 63 14C75 9 91 21 89 32C107 42 94 64 82 64C76 79 54 78 49 72C39 80 19 75 16 58Z')+
  b(white,'M18 53C-2 44 12 24 26 27C35 8 48 8 64 16C81 12 86 26 86 34C101 41 92 58 79 58C73 72 60 72 48 67C39 76 21 68 18 53Z')+
  t(ice,3,'M17 38Q18 33 25 33M38 21Q45 14 54 18M66 65Q74 64 76 58'))

// 26. Curved bands of colored mirror tiles with a vertical chain.
const tile = [aqua, sky, ice, lilac, violet, pink, sea, white]
function mirrors(){
  let body = ''
  for(let j=0;j<7;j++){
    const dy=j-3, y=56+dy*9.4, w=34*Math.sqrt(1-(dy/3.68)**2)
    for(let i=0;i<7;i++){
      const x=50+(i-3)*w/3.5, z=Math.sin((i+.5)*Math.PI/7)
      body+=r(x-w*.113,y-4,w*.226,7.7,tile[(11*i+5*j+Math.abs(3-i))%8],1)
    }
  }
  return body
}
prop('disco-ball',
  l(ink,5,50,3,50,24)+l(chrome,2,49,4,49,15)+r(40,14,20,12,steel,3)+
  d(50,56,39,grape)+d(50,54,36,sea)+mirrors()+
  glint(32,38,11,white)+glint(69,63,8,ice)+glint(86,21,10,gold)+glint(8,61,7,white)+
  t(ice,2,'M19 42Q23 28 43 21'))

// 27. A doubles court net and tennis ball in flight.
prop('tennis-net',
  mirror(r(5,40,6,32,night,2)+r(1,70,15,5,steel,1)+r(4,39,8,6,white,1))+
  repeat(13,j=>l(steel,1.5,14+j*6,47+Math.sin(j*Math.PI/12)*3,14+j*6,69))+
  repeat(3,j=>t(night,1.6,'M10 '+(52+8*j)+'Q49 '+(59+5*j)+' 90 '+(52+8*j)))+
  t(ink,5,'M9 45Q49 51 91 45')+t(white,3.3,'M9 44Q49 50 91 44')+
  l(white,3,50,48,50,69)+l(cream,2.5,8,68,92,68)+
  d(13,31,7,green)+d(13,30,6,lime)+t(white,2,'M10 25Q16 29 12 35')+
  l(ice,2,21,30,29,28),sport)

// 28. A double crankset, two saddles, a stoker bar and separate hand grips.
prop('tandem-bicycle',
  spoked(16,58,15.7)+spoked(84,58,15.7)+
  l(red,3.3,16,59,25,36,40,59,36,38,65,38,84,58,64,58,61,37,40,59,25,37,36,38)+
  l(gold,1.8,25,36,64,36,84,57)+
  l(ink,3.5,25,40,25,30,19,30)+l(chrome,3.2,36,37,35,31)+
  l(ink,3,48,40,45,31,41,31)+l(chrome,3,61,37,61,30)+
  repeat(2,i=>group('translate('+(i*25)+' 0)',
    r(29,27,13,4.5,ink,2)+l(cream,1.8,32,28,40,28)+
    wheel(40,58,5.4,steel,white)+l(ink,2,40,58,42,65)+r(39,64,7,2.6,ink,1)))+
  t(night,2,'M40 62H65L84 59'),ride)

// 29. A lapstrake rowboat with a pair of dipped oars. No motor or speed wake.
prop('rowboat',
  o(50,67,39,4,sky)+o(44,68,18,1.8,ice)+
  b(earth,'M7 45Q16 66 31 66H69Q85 66 93 45Z')+
  b(wood,'M8 44Q16 61 29 62H72Q87 60 92 44Z')+
  t(sand,2.5,'M16 55Q44 59 84 55')+r(7,43,86,8,earth,3)+r(7,42,86,5,cream,2)+
  mirror(
    t(earth,5,'M38 36Q24 49 10 65')+l(sand,3,38,35,10,64)+
    d(27,46,3.7,night)+screw(27,46,chrome)+
    p(wood,16,52,20,57,8,71,1,68,4,61)+l(cream,2,13,56,6,65)+
    o(6,70,5,1.6,ice)+d(6,54,2,aqua)
  )+
  l(cream,2.3,38,54,62,54),ride)

// 30. Basket, striped towel and loose laundry.
prop('laundry',
  b(sea,'M10 44H91L84 74Q83 78 75 78H21Q15 78 14 71Z')+
  p(sky,12,43,89,43,81,74,18,74)+
  repeat(2,j=>repeat(7,i=>r(21+i*9,53+j*11,5,7,sea,2)))+
  b(white,'M12 45Q4 34 25 32Q31 23 42 34Q65 27 74 38Q87 30 89 46Z')+
  b(lime,'M19 43Q23 30 38 41Q39 33 58 38L54 47Z')+
  b(rose,'M65 43Q62 31 77 32Q85 22 91 32L88 45Z')+
  r(5,43,90,9,sea,3)+r(5,42,90,5,ice,2)+
  b(pink,'M29 45Q34 34 51 40L49 61Q36 67 24 61Z')+
  l(white,3,27,56,48,56)+l(cream,2,30,50,48,50)+
  glint(10,22,6,white)+glint(88,20,5,ice))

// 31. Upside-down skateboard catching the light while it rolls under the feet.
prop('kickflip',
  t(ice,2.8,'M6 31Q18 16 34 21M74 76Q87 75 94 63')+
  l(ice,2.5,43,18,57,18)+l(white,2.8,98,55,98,50)+
  spin(16,50,50,
    t(ink,11,'M6 59Q13 52 27 52H74Q86 52 94 59')+
    t(orange,8,'M6 55Q14 49 27 49H74Q86 49 94 55')+
    t(cream,2.5,'M10 53Q14 49 26 49H76Q86 49 91 53')+
    mirror(l(steel,5,23,49,23,42)+r(15,39,17,6,chrome,1)+
      wheel(18,38,6.8,grape,white)+wheel(29,38,6.8,violet,ice))+
    star(50,49,8,red,5,.5,-28))+
  glint(72,26,6,white),sport)

// 32. A shallow wire sag under tension, wedge anchors and triangular bunting.
prop('tightrope',
  mirror(r(4,32,6,32,wood,2)+r(2,37,10,7,earth,1)+r(2,57,11,7,red,1)+
    p(gold,9,33,9,24,21,28)+l(night,2,8,25,8,35)+l(cream,2.4,4,39,10,39))+
  t(night,4,'M7 42Q50 49 93 42')+
  t(ice,2,'M7 41Q50 48 93 41')+
  mirror(t(chrome,1.8,'M8 56Q29 71 51 68')+
    p(red,12,58,22,63,15,69)+p(gold,25,64,35,66,29,74)+p(aqua,38,67,48,68,43,77)),sport)


// 33. Eight files, eight ranks and a sparse endgame. Perspective keeps the
// nearest pieces distinct even at the small training resolution.
function checkerboard() {
  const pt=(i,j)=>[50+(i-4)*(7+j*.56),41+j*4.55]
  let board=''
  for(let j=0;j<8;j++)for(let i=0;i<8;i++)
    board+=p((i+j)%2?earth:cream,pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1))
  return board
}
function chessman(x,y,k,c,z=1){
  const base=r(-6,-4,12,5,c,2)+p(c,-5,-3,-2,-11,2,-11,5,-3)
  const crown=k==='king'?r(-6,-16,12,6,c,2)+l(c,4,0,-23,0,-16)+l(c,3,-4,-20,4,-20):
    k==='rook'?r(-5,-14,10,13,c,1)+repeat(3,j=>r(-6+4.2*j,-18,3,6,c)):
    d(0,-11,4.9,c)
  return group('translate('+x+' '+y+') scale('+z+')',o(1,0,8,2.6,earth)+base+crown+
    l(c===ink?steel:sand,1.7,-3,-3,-1,-8))
}
prop('chessboard',
  p(earth,1,77,22,40,78,40,99,77,99,83,1,83)+
  checkerboard()+l(sand,3,3,78,97,78)+
  chessman(31,46,'king',ink,1.16)+chessman(61,46,'rook',ink,1.12)+chessman(47,54,'pawn',ink,.98)+
  chessman(75,64,'pawn',white)+chessman(24,71,'rook',white)+chessman(53,74,'king',white,1.09),sport)

// 34. Tilted balloon whisk, ribbons of cake mix and an enamel bowl.
prop('mixing-bowl',
  r(36,80,35,6,night,3)+b(sea,'M13 54Q14 85 49 85Q87 85 88 54Z')+
  b(sky,'M13 52Q14 81 47 81Q72 81 81 52Z')+
  t(ice,3,'M21 62Q24 72 34 74')+o(50,52,39,11,ice)+o(50,52,34,7,cream)+
  t(white,4,'M50 49Q36 40 25 52Q35 58 54 54Q67 50 74 53')+
  spin(40,39,38,
    t(steel,3,'M35 48Q17 21 40 10Q58 16 42 48')+
    t(ice,2.5,'M37 47Q29 23 40 13Q48 16 40 47')+l(night,4,40,10,40,4)+
    r(35,-10,10,21,red,4)+l(cream,2.4,38,-6,38,4))+
  b(cream,'M16 47Q38 51 52 47Q64 48 67 52Q47 60 19 53Z')+
  t(white,4,'M14 54Q51 69 87 54')+
  d(16,36,4,cream)+d(8,44,2,white)+d(69,35,3.4,cream),food)

// 35. Laundry drying on a rope, with an accessible peg at the right.
prop('clothesline',
  l(earth,6,6,89,6,11)+l(sand,2.5,5,82,5,12)+r(2,9,8,6,earth,2)+
  t(ink,3,'M4 23Q38 38 96 20')+
  spin(12,23,33,r(14,27,20,35,rose,2)+r(14,27,17,33,pink,1)+
    r(14,47,17,4,white)+r(14,54,17,2,white))+
  p(sea,36,30,57,30,64,36,60,48,55,46,55,59,36,59,36,44,30,45,28,34)+
  p(aqua,37,30,40,30,44,35,50,35,53,30,57,30,62,36,60,43,54,42,54,55,38,55,38,41,33,42,30,35)+
  star(46,43,6,white)+
  spin(-12,76,37,b(sky,'M67 25H81V48L72 57Q57 62 59 48L68 44Z')+
    r(67,25,14,7,ice,1)+d(64,51,5,white)+o(77,45,4,5,ice))+
  [16,30,40,52,72,89].map((x,i)=>r(x-2,[22,25,25,24,21,16][i],4.6,11,gold,1)).join('')+
  b(green,'M1 91L3 81L8 87L15 79L14 88L22 85L19 92Z'))

// 36. A bright arc, star of sparks and angled torch against a steel beam.
prop('welding',
  r(5,61,90,18,night,2)+r(2,58,96,9,chrome,2)+r(2,76,96,8,steel,1)+
  r(6,61,70,3,ice,1)+repeat(5,j=>screw(13+18*j,72,chrome))+
  t(ink,5,'M84 36Q95 34 94 65')+
  l(night,10,54,46,87,28)+l(red,9,67,39,87,28)+l(cream,2.7,70,35,83,28)+
  l(chrome,7,54,46,38,56)+l(sky,3,55,44,40,53)+
  star(37,55,21,aqua,8,.37)+star(37,55,15,ice,6,.29)+d(37,55,7,white)+
  l(gold,3.2,20,48,9,42)+l(orange,3,25,33,21,25)+l(cream,2.8,38,32,41,21)+
  d(11,52,3,gold)+d(23,71,3,gold)+d(50,70,3,orange)+glint(54,27,6,gold))

// 37. A sharp diagonal saw kerf, visible teeth and falling sawdust.
prop('saw-plank',
  mirror(l(earth,7,20,61,13,77)+l(wood,5,23,61,28,77))+
  plank(1,53,39)+plank(44,53,54)+
  l(earth,2,7,57,24,57)+o(78,58,4,2,wood)+
  spin(-29,39,50,
    p(steel,10,41,67,33,66,55,10,55)+
    p(ice,10,41,65,33,65,46,10,51)+
    repeat(7,j=>p(chrome,10+j*8,54,18+j*8,54,13+j*8,59))+
    r(62,29,24,30,ink,4)+r(64,30,22,27,red,4)+r(69,35,10,17,night,3)+
    l(cream,2.5,66,34,66,52))+
  d(42,71,3,sand)+d(34,77,2.8,wood)+d(50,68,2,cream)+l(cream,2.3,28,34,22,28)+
  l(gold,2.5,16,39,8,37))

// 38. A silver tray with the lid open so another subject can sit on it.
prop('serving-tray',
  spin(-21,24,46,
    d(24,24,6,gold)+r(21,24,6,8,night,2)+
    b(steel,'M0 55Q1 30 24 29Q46 29 48 55Z')+
    b(chrome,'M1 52Q4 31 24 31Q41 31 43 52Z')+t(white,3.5,'M9 46Q10 39 20 37')+
    r(0,51,51,7,ice,3))+
  r(8,65,89,7,steel,3)+o(54,63,44,7,chrome)+o(55,62,39,5,ice)+
  r(41,70,24,8,night,3)+r(30,76,47,6,chrome,3)+r(31,76,29,3,white,1)+
  l(white,2.6,22,67,85,67)+glint(86,48,7,white)+glint(67,36,4,cream))

// 39. A double-loop satin bow, angled slightly at the knot.
prop('bow-ribbon',spin(9,50,50,
  mirror(p(wine,39,52,49,55,34,85,26,74,15,75)+p(red,39,51,45,53,32,79,27,71,18,72)+
    b(wine,'M50 44Q14 7 6 26Q-3 43 9 66Q19 74 50 55Z')+
    b(red,'M48 44Q13 11 7 27Q3 44 11 62Q17 70 49 53Z')+
    t(pink,5,'M11 33Q11 19 31 33')+b(rose,'M17 60Q12 43 42 48L31 51L42 53Q24 62 17 60Z'))+
  r(38,36,24,25,wine,6)+r(40,36,20,21,pink,5)+r(44,39,10,16,red,4)+screw(43,41)))

// 40. Two approaching hands. A pair of actors can flank the visible contact.
function palm(c,shade) {
  return b(shade,'M11 84L27 62Q18 38 25 37Q30 36 33 46L34 18Q35 9 40 17L42 24L45 14Q51 10 50 24L49 55Q48 68 39 73L27 94Z')+
    b(c,'M14 83L30 63Q21 37 27 39Q30 41 34 52L35 19Q38 14 39 19L42 33L45 18Q48 16 48 26L48 54Q46 65 37 71L24 90Z')+
    l(cream,2.5,37,25,37,50)+l(shade,2.5,32,58,42,54)+
    p(sky,5,82,20,69,34,82,23,97)+l(ice,3,19,73,31,84)
}
prop('high-five',mirror(palm('ffbd68','aa533e'))+
  l(gold,4,16,31,6,24)+l(orange,4,28,14,23,5)+l(gold,4,72,14,77,5)+
  l(orange,4,84,31,94,24)+glint(50,6,5,white))


// 41. A tapered jet of fire. The narrow tip faces the mouth on the right.
prop('fire-breath',
  b(wine,'M98 54Q68 43 62 25L58 37Q35 12 12 21L31 34Q12 27 1 36L19 44L3 54L16 55Q-1 73 8 80Q28 83 41 75L35 84Q61 86 70 68L69 75Q82 73 98 54Z')+
  b(red,'M98 54Q74 50 63 31L60 42Q43 18 17 23L41 39Q22 33 8 37L26 46L9 52L24 53Q5 68 9 77Q27 79 49 68L42 82Q62 80 71 63V71L98 54Z')+
  b(orange,'M93 54Q73 50 54 36L56 48Q43 40 32 40L40 49L18 49L34 56L15 69Q37 70 47 63L50 73Q72 68 93 54Z')+
  b(gold,'M95 54L66 51L60 46L61 52L43 49L50 56L34 63L61 58L58 66Z')+
  b(white,'M94 54L57 54L67 58Z')+
  droplet(53,24,1.3,-29,gold)+droplet(28,84,1,73,orange)+d(6,19,3,gold)+glint(74,35,5,cream))

// 42. A radiant spell and a staff. Orbiting sparks carry the silhouette.
prop('spellburst',
  t(grape,7,'M50 67Q15 68 13 42Q7 10 42 10Q72 11 69 40')+
  t(aqua,3.8,'M46 65Q19 65 13 41Q10 11 40 10Q72 10 68 38')+
  star(39,37,31,violet,9,.48)+star(39,37,24,lilac,7,.39)+
  star(39,37,18,white,5,.42)+glint(39,37,9,gold)+
  l(grape,8,58,54,95,85)+l(gold,5,58,54,94,84)+l(cream,2,69,62,93,82)+
  l(violet,8,82,74,94,84)+l(white,3,82,73,87,77)+
  d(58,54,10,grape)+d(58,53,8,aqua)+d(56,51,4,white)+
  glint(8,22,7,gold)+glint(75,13,8,white)+glint(7,61,6,aqua)+glint(40,82,8,gold)+d(22,77,3,white))

// 43. Empty upturned stage hat with a high, open draw point for a rabbit.
prop('magic-hat',
  shadow(49,82,29)+b(ink,'M15 46H84L73 78Q50 91 25 78Z')+
  b(grape,'M17 48H74L64 78Q41 84 27 77Z')+
  b(red,'M19 51Q52 62 82 50L78 63Q49 73 23 64Z')+
  b(rose,'M18 49Q48 59 81 49L80 54Q51 65 22 55Z')+
  o(49,45,43,13,night)+o(49,42,43,12,violet)+o(49,42,36,8,ink)+
  t(lilac,3,'M10 45Q23 53 47 52')+star(48,62,8,gold,5,.51)+
  glint(13,24,9,cream)+glint(77,15,8,gold)+glint(89,28,4,white)+d(21,12,3,lilac))

// 44. A generous canopy. Shaft and hooked handle stay out on the left.
prop('umbrella',
  t(earth,4.8,'M26 40V79Q25 89 18 88Q10 88 10 79')+
  l(cream,2.3,25,47,25,77)+t(red,6,'M26 79Q25 89 18 88Q10 88 10 79')+
  l(ink,5,50,10,50,18)+
  b(wine,'M1 49Q8 17 47 13Q86 11 99 49Q83 40 68 51Q48 40 31 51Q17 40 1 49Z')+
  b(red,'M1 46Q11 13 50 13Q87 13 99 46Q85 37 68 48Q49 38 31 48Q16 39 1 46Z')+
  b(rose,'M31 48Q31 27 50 13Q68 24 68 48Q48 37 31 48Z')+
  t(pink,3.3,'M11 37Q21 20 42 19M35 35L43 24')+
  d(50,12,3.4,cream)+droplet(6,65,1,169,aqua)+droplet(91,63,1.2,164,ice))

// 45. The camera faces the actor. Three highlights mark the lenses.
prop('selfie-stick',
  l(night,6,35,46,92,84)+l(chrome,3,38,45,91,82)+
  l(red,9,73,71,93,84)+l(cream,2.7,77,70,93,81)+
  spin(-14,28,36,r(8,6,40,63,ink,7)+r(11,9,34,56,sea,5)+
    r(13,11,30,51,sky,5)+r(14,12,20,22,night,5)+
    d(20,18,4,ice)+d(20,18,2,sea)+d(28,25,4,ice)+d(28,25,2,ink)+d(19,28,3,cream)+
    r(5,39,46,11,ink,3)+r(7,40,43,5,steel,2)+d(27,45,6,night)+screw(27,45))+
  glint(57,19,8,white)+glint(72,37,5,cream))

// 46. A tilted enamel pot and a separate cup joined by a continuous stream.
prop('pouring-tea',
  o(22,88,20,6,steel)+o(22,86,21,5,ice)+
  t(white,4.5,'M35 69Q48 65 42 77Q39 80 33 77')+
  b(chrome,'M6 68H38Q38 88 22 88Q6 86 6 68Z')+
  b(white,'M6 68H34Q34 84 20 84Q6 84 6 68Z')+
  o(22,68,16,5,ice)+o(22,68,13,3.2,earth)+l(sky,3,12,77,29,77)+
  t(wood,5,'M30 42Q19 46 22 68')+t(gold,2.5,'M28 43Q18 48 21 64')+
  spin(-21,64,33,t(sea,7,'M81 22Q99 19 96 37Q93 46 80 46')+
    t(aqua,3,'M83 23Q98 20 95 34Q95 43 83 45')+
    b(sea,'M52 38Q32 42 27 27L21 29L22 19L36 20Q36 27 52 26Z')+
    b(aqua,'M51 33Q35 34 27 24L21 24L22 19L36 20Q38 26 50 25Z')+
    o(64,36,24,22,sea)+o(62,34,22,20,sky)+o(58,31,16,15,aqua)+
    t(ice,3,'M48 32Q49 25 54 23')+d(64,10,5,gold)+
    r(47,13,34,8,night,4)+r(48,13,31,4,cream,2)+star(63,37,8,white,6,.47)),food)

// 47. Crane with a low open cab, articulated boom and accessible hook.
prop('lifting-crane',
  r(37,68,61,12,night,2)+r(35,63,63,12,orange,3)+r(35,63,63,5,gold,2)+
  repeat(3,i=>tire(46+i*21,78,8))+
  r(75,56,21,9,steel,2)+r(78,57,13,4,cream,2)+
  l(ink,5,40,63,39,52)+l(steel,3.5,36,52,43,52)+
  r(81,36,10,23,orange,2)+r(83,38,6,16,night,2)+
  l(ink,8,87,40,21,18)+l(gold,6,87,38,21,17)+
  l(ink,2.3,19,15,69,14,86,36)+
  p(orange,67,13,80,37,87,38,70,13)+
  l(cream,2.3,74,31,27,16)+
  l(night,3,16,20,16,47)+l(steel,2.5,23,19,23,45)+
  d(20,18,6,night)+screw(20,18,ice)+
  t(night,4,'M19 46L19 52Q30 60 19 65Q11 66 11 59')+r(12,42,14,9,orange,2)+
  repeat(2,j=>l(night,2.7,14+6*j,48,17+6*j,44)),ride)

// 48. The central aperture is transparent. Curtains draw back to the sides.
prop('open-window',
  mirror(
    r(10,12,7,77,earth,2)+l(sand,2,15,17,15,81)+
    p(sea,15,19,1,12,1,85,16,77)+p(aqua,12,24,4,18,4,77,12,72)+
    l(ice,2,7,34,11,28)+l(sky,3,3,51,12,51)+
    b(wine,'M12 14H28Q26 46 19 55L24 84H11Z')+
    b(red,'M12 14H26Q24 42 17 54L22 84H11Z')+
    t(pink,3,'M22 20Q22 36 15 45M16 64L19 80')+r(10,52,13,6,gold,2)
  )+
  r(5,9,90,10,earth,3)+r(6,9,88,6,sand,2)+r(7,82,86,10,earth,2)+
  r(5,81,90,6,cream,2)+r(13,90,74,4,wood,1)+
  mirror(d(10,12,3,gold))+
  r(66,74,14,10,wood,2)+r(64,72,18,5,orange,2)+
  leaf(72,71,.71,-21,lime)+leaf(73,72,.62,217,green)+d(71,63,4,gold))
