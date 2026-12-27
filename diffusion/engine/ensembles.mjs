// Group compositions. These are view transforms on independently learned
// subjects. They contain no sample strings, outlines, sprite or pixel data.
// A box gives the center in thousandths of the canvas, the uniform scale
// and facing. The first subject in order is nearest the viewer.
const box = (x, y, size, facing = 1) => [x, y, size, facing]
const left = (x, y, size) => box(x, y, size, -1)
const stage = (name, boxes, order, angles = []) => ({ name, boxes, order, angles })

export function ensembles(spec, rules, layouts, triples, quads) {
  const names = new Set(rules.map(r => r.name))
  const has = name => spec.subjects.includes('action-' + name)
  const shared = new Map(layouts.map((layout, i) => [JSON.stringify(layout), i]))
  const signature = row => [row.first, row.second, row.third].filter(Boolean).join('|')
  const used = new Map([...triples, ...quads].map(row => [signature(row), row]))

  // slots indexes the canonical scene by operand order. A transfer, for
  // instance, can mention the recipient before or after the present.
  function add(roles, scene, slots = null, replace = false) {
    if (!roles.every(role => names.has(role))) return
    const key = roles.join('|')
    const old = used.get(key)
    if (old && !replace) return
    const { name, boxes, order, angles } = scene
    const ids = slots || boxes.map((_, i) => i)
    const [a, b, c, d] = ids.map(i => boxes[i])
    const draw = order.map(i => ids.indexOf(i))
    const turns = ids.map(i => angles[i] || 0)
    const layout = { name, a, b, c, ...(d ? { d } : {}), order: draw }
    if (turns.some(Boolean)) layout.angles = turns
    const fingerprint = JSON.stringify(layout)
    if (!shared.has(fingerprint)) {
      shared.set(fingerprint, layouts.length)
      layouts.push(layout)
    }
    const index = shared.get(fingerprint)
    const [first, second, third] = roles
    const row = { first, second, ...(third ? { third } : {}), name, index, setting: null }
    if (old) Object.assign(old, row)
    else {
      const output = third ? quads : triples
      output.push(row)
      used.set(key, row)
    }
  }

  // Two faces at different heights turn toward a common focal point.
  // A serving or a gift is deliberately below the eyes of both actors.
  const gift = stage('offering a gift', [
    left(254, 425, 707), box(498, 637, 446), box(750, 503, 669),
  ], [1, 2, 0], [-6, 0, -6])
  const feed = stage('feeding a companion', [
    left(231, 457, 672), box(511, 582, 344), box(734, 495, 792),
  ], [1, 2, 0], [-9, -14, -8])
  const meal = stage('sharing a meal', [
    left(272, 428, 713), box(500, 689, 537), box(728, 427, 707),
  ], [1, 0, 2], [-7, 0, -7])
  const toss = stage('a pass in flight', [
    left(207, 578, 656), box(531, 233, 325), box(788, 611, 605),
  ], [1, 2, 0], [9, 0, 9])
  const ground = stage('a low pass', [
    left(226, 468, 652), box(498, 733, 304), box(766, 488, 665),
  ], [1, 0, 2], [8, 0, -7])
  for (const tail of ['beside', 'recipient']) {
    const indirect = tail === 'beside' ? [0, 2, 1] : null
    add(['giving', tail], gift, indirect)
    add(['passing', tail], gift, indirect)
    add(['throwing', tail], toss)
    add(['kicking', tail], ground)
    add(['bouncing', tail], ground)
  }
  add(['giving', 'recipient', 'in love'], stage('a gift from the heart', [
    left(236, 461, 666), box(489, 668, 444), box(762, 561, 646), box(683, 188, 334),
  ], [3, 1, 2, 0], [-7, 0, -5, 0]))
  add(['feeding', 'recipient'], feed)
  add(['feeding', 'beside'], feed, [0, 2, 1])
  for (const after of ['holding', 'recipient', 'beside']) add(['sharing', after], meal)
  for (const action of ['sharing', 'eating']) add(['beside', action], meal, [0, 2, 1], true)
  const drinks = stage('two drinks', [
    left(248, 424, 711), box(748, 420, 717), [left(350, 649, 404), box(650, 649, 404)],
  ], [2, 0, 1])
  for (const action of ['sipping', 'drinking', 'brewing coffee']) add(['beside', action], drinks, null, true)

  // Shared objects cover the lower portions of both actors equally.
  // The central overlap is intentional. It reads as one object between
  // two participants, even when the subjects are only heads.
  const book = stage('reading together', [
    left(307, 342, 575), box(500, 725, 804), box(685, 378, 521),
  ], [1, 0, 2], [-7, 0, -7])
  add(['beside', 'reading'], book, [0, 2, 1])
  for (const tail of ['recipient', 'beside']) add(['reading', tail], book)
  add(['writing', 'recipient'], { ...book, name: 'writing a note' })
  const talk = stage('a shared microphone', [
    left(231, 455, 689), box(493, 629, 658), box(761, 461, 694),
  ], [1, 0, 2], [-4, 0, -4])
  add(['interviewing', 'recipient'], talk)
  add(['interviewing', 'singing'], talk, [0, 2, 1])
  add(['interviewing', 'holding'], talk, [0, 2, 1])
  add(['beside', 'singing'], talk, [0, 2, 1])
  add(['singing', 'beside'], talk)
  add(['beside', 'singing on stage'], talk, [0, 2, 1])
  add(['singing on stage', 'beside'], talk)
  add(['beside', 'dancing'], stage('dance partners', [
    left(283, 569, 714), box(723, 529, 730), box(469, 198, 387),
  ], [2, 0, 1], [18, 18, 0]))
  add(['beside', 'taking a selfie'], stage('a selfie for two', [
    box(396, 422, 578), box(746, 447, 633), box(219, 597, 651),
  ], [2, 1, 0], [8, -7, 0]))
  const photo = stage('posing for a picture', [
    left(232, 392, 686), left(397, 632, 486), box(763, 493, 666),
  ], [1, 2, 0])
  add(['holding', 'photographing'], photo)
  add(['photographing', 'holding'], photo, [0, 2, 1])
  add(['beside', 'photographing'], stage('taking a photo together', [
    left(287, 407, 663), box(707, 392, 641), box(486, 740, 561),
  ], [2, 1, 0], [-8, -8, 0]))
  const embrace = stage('group hug', [
    left(240, 441, 676), box(753, 454, 680), box(502, 613, 573),
  ], [2, 0, 1], [-12, -12, 0])
  add(['beside', 'hugging'], embrace)
  add(['hugging', 'beside'], embrace, [2, 0, 1])
  if (has('high-five')) {
    const hands = stage('high five together', [
      left(232, 566, 624), box(500, 478, 519), box(768, 566, 624),
    ], [1, 0, 2])
    add(['high five', 'recipient'], hands)
    add(['giving', 'high five'], hands, [0, 2, 1])
    add(['beside', 'high five'], hands, [0, 2, 1])
  }

  const shelter = stage('sheltering a pair', [
    left(387, 689, 445), box(500, 460, 1000), box(637, 688, 449),
  ], [1, 0, 2])
  add(['covering', 'beside'], shelter, [1, 0, 2])
  add(['sheltering', 'beside'], shelter)
  add(['sheltering', 'holding'], shelter)
  add(['beside', 'under'], shelter, [0, 2, 1])
  add(['beside', 'sheltering'], shelter, [0, 2, 1])

  // A sleeping or hidden subject takes the lower left. The dream has
  // clear sky in the opposite corner, including room for its own outline.
  const dream = stage('dreaming in a hiding place', [
    left(305, 525, 565), left(284, 766, 687), box(714, 317, 525),
  ], [1, 0, 2], [-10, 0, 7])
  add(['peek', 'dreaming of'], dream)
  add(['inside', 'dreaming of'], dream)
  const nap = stage('a bedside dream', [
    left(345, 477, 543), box(376, 720, 887), box(733, 304, 506),
  ], [0, 1, 2], [14, 0, 7])
  add(['lying on', 'dreaming of'], nap)
  add(['on', 'dreaming of'], nap)
  const distance = stage('a dream in the distance', [
    left(266, 589, 695), box(442, 361, 259), box(740, 338, 635),
  ], [1, 0, 2], [-16, -8, 0])
  add(['sleeping', 'dreaming of'], distance)
  add(['sleeping', 'beside'], distance)
  if (has('thought-bubble')) add(['peek', 'dreaming of', 'thought'], stage('a dream above the cup', [
    left(254, 538, 508), left(258, 779, 579), box(669, 380, 973), box(685, 325, 428),
  ], [3, 1, 0, 2]))

  const magic = stage('the hat trick', [
    box(704, 396, 717), box(324, 643, 813), box(333, 422, 496),
  ], [1, 2, 0])
  if (has('magic-hat')) {
    add(['performing a magic trick', 'recipient'], magic)
    add(['performing a magic trick', 'holding'], magic)
  }
  add(['pulling', 'peek'], magic, [0, 2, 1])
  const branch = stage('hanging upside down', [
    box(509, 620, 717), box(479, 288, 1102), box(251, 684, 386),
  ], [2, 0, 1], [-9, 0, -10])
  add(['hanging', 'holding'], branch)
  add(['hanging from a branch', 'holding'], branch)
  const hurdle = stage('horse and rider clearing a fence', [
    box(496, 389, 545), box(500, 780, 899), box(541, 203, 309),
  ], [0, 2, 1])
  add(['jumping a fence', 'recipient'], hurdle)
  add(['holding', 'jumping a fence'], hurdle, [0, 2, 1])
  const flight = stage('flying over an obstacle', [
    box(428, 367, 574), box(436, 328, 1027), box(671, 732, 446),
  ], [0, 1, 2])
  add(['flying with wings', 'jumping over'], flight)
  add(['flying with wings', 'over'], flight)
  add(['serving', 'holding'], stage('bringing a tray', [
    box(666, 458, 792), box(330, 665, 907), box(389, 526, 386),
  ], [2, 1, 0]))
  add(['fighting', 'holding'], stage('defending against a rival', [
    left(198, 482, 606), box(774, 513, 702), box(445, 533, 555),
  ], [2, 0, 1], [7, -12, 0]))
  add(['pulling', 'holding'], stage('pulling a cart', [
    box(256, 483, 720), box(701, 632, 709), box(695, 361, 456),
  ], [1, 2, 0], [12, 0, 0]))
  add(['climbing', 'holding'], stage('carrying while climbing', [
    left(334, 470, 660), box(689, 503, 987), box(264, 706, 343),
  ], [2, 0, 1], [-15, 0, 0]))
  add(['hiding', 'holding'], stage('hiding a keepsake', [
    left(311, 456, 701), box(648, 541, 997), box(349, 679, 360),
  ], [2, 1, 0]))
  add(['balancing', 'on'], stage('balancing a stack', [
    box(500, 733, 545), box(500, 173, 343), box(500, 377, 435),
  ], [1, 2, 0]))
  add(['lifting', 'over'], stage('lifting over an obstacle', [
    left(272, 533, 786), box(642, 236, 438), box(697, 728, 587),
  ], [1, 0, 2]))
  add(['falling', 'peek'], stage('landing in a basket', [
    box(491, 410, 548), box(723, 175, 245), box(498, 718, 900),
  ], [2, 0, 1], [-20, 0, 0]))
  const workstation = stage('a tool at work', [
    box(693, 367, 703), box(318, 654, 725), box(485, 572, 391),
  ], [2, 1, 0], [-8, 0, -10])
  for (const task of ['repairing', 'painting', 'cutting', 'woodworking']) {
    add([task, 'holding'], workstation)
    add(['holding', task], workstation, [0, 2, 1])
  }
  add(['cutting', 'inside'], workstation)
  add(['pouring', 'beside'], stage('filling a cup', [
    left(245, 480, 650), left(478, 347, 450), box(658, 688, 649),
  ], [1, 2, 0], [-9, 28, 0]))

  // Two-player compositions. Split boxes reuse a single learned prop on
  // both halves when the game calls for a pair of controllers or rackets.
  const table = stage('playing across a table', [
    left(317, 370, 598), box(680, 368, 592), box(500, 723, 870),
  ], [2, 0, 1])
  add(['beside', 'playing chess'], table)
  add(['playing chess', 'recipient'], table, [0, 2, 1])
  add(['beside', 'playing cards'], stage('a hand of cards', [
    left(241, 427, 691), box(756, 426, 694), [left(359, 684, 353), box(644, 684, 358)],
  ], [2, 0, 1]))
  add(['beside', 'gaming'], stage('two players', [
    left(258, 405, 697), box(737, 405, 693), [left(277, 680, 485), box(722, 680, 482)],
  ], [2, 0, 1]))
  const tennis = stage('opponents on court', [
    left(176, 516, 533), box(826, 524, 539), [left(351, 541, 515), box(653, 566, 516)],
  ], [2, 0, 1])
  add(['beside', 'playing tennis'], tennis)
  add(['playing tennis', 'recipient'], tennis, [0, 2, 1])
  add(['beside', 'playing soccer'], stage('meeting at the goal', [
    left(175, 577, 532), box(819, 526, 571), box(493, 576, 740),
  ], [2, 1, 0]))
  add(['beside', 'shooting hoops'], stage('under the hoop', [
    left(205, 615, 578), box(803, 623, 560), box(510, 420, 818),
  ], [0, 1, 2]))
  // Pursuit scenes read from right to left. Both wheels share a baseline,
  // even when the trailing vehicle is larger than the one ahead of it.
  const rides = {
    driving: [box(538, 345, 557), box(500, 644, 1391), true],
    piloting: [box(538, 345, 557), box(500, 644, 1391), true],
    sailing: [box(538, 345, 557), box(500, 644, 1391), true],
    sitting: [box(526, 348, 525), box(500, 666, 887), true],
    skating: [box(497, 457, 668), box(500, 762, 971), false],
    surfing: [box(497, 435, 703), box(500, 759, 1112), false],
  }
  function ride(key, x, baseline, scale) {
    const [actor, vehicle, front] = rides[key]
    const project = ([u, v, z]) => box(Math.round(x + (u - 500) * scale / 1.5),
      Math.round(baseline + (v - 876) * scale), Math.round(scale * z))
    return { actor: project(actor), vehicle: project(vehicle), front }
  }
  for (const action of ['driving', 'sitting', 'skating']) {
    const ahead = ride(action, 265, 793, .602)
    const behind = ride(action, 695, 816, .684)
    add(['chasing', action], stage('chasing a rider', [
      box(747, 522, 765), ahead.actor, ahead.vehicle,
    ], ahead.front ? [2, 1, 0] : [1, 2, 0], [-4, 0, 0]))
    add([action, 'chasing'], stage('in pursuit', [
      behind.actor, behind.vehicle, box(190, 589, 549),
    ], behind.front ? [1, 0, 2] : [0, 1, 2], [0, 0, -5]))
  }
  for (const action of ['driving', 'piloting', 'sailing']) {
    const pair = stage('driver and passenger', [
      box(383, 407, 483), box(500, 651, 1372), box(639, 399, 446),
    ], [1, 0, 2])
    add([action, 'passenger'], pair)
    add([action, 'holding'], pair, null, true)
  }
  if (has('bus')) {
    const bus = stage('two on a bus', [
      box(262, 416, 374), box(510, 653, 1318), box(448, 363, 348),
    ], [1, 0, 2])
    for (const tail of ['passenger', 'holding']) add(['driving a bus', tail], bus)
    add(['beside', 'driving a bus'], bus, [0, 2, 1])
  }
  if (has('taxi')) {
    const taxi = stage('sharing a taxi', [
      box(358, 437, 448), box(500, 651, 1388), box(623, 419, 441),
    ], [1, 0, 2])
    for (const tail of ['passenger', 'holding', 'beside']) add(['driving a taxi', tail], taxi)
    add(['beside', 'driving a taxi'], taxi, [0, 2, 1])
  }
  if (has('tandem-bicycle')) {
    const tandem = stage('pedaling in tandem', [
      box(386, 258, 465), box(500, 663, 1373), box(614, 258, 465),
    ], [0, 2, 1])
    add(['beside', 'riding tandem'], tandem, [0, 2, 1])
    for (const tail of ['passenger', 'holding', 'beside']) add(['riding tandem', tail], tandem)
  }
  function race(a, connection, b) {
    const chasing = connection === 'chasing'
    const sky = a === 'piloting'
    const x = ride(a, chasing ? 729 : 249, sky ? 580 : 808, .57)
    const y = ride(b, chasing ? 241 : 752, sky ? 872 : 774, .543)
    add([a, connection, b], stage(chasing ? 'vehicle pursuit' : sky ? 'flying in formation' : 'side by side',
      [x.actor, x.vehicle, y.actor, y.vehicle],
      [...(x.front ? [1, 0] : [0, 1]), ...(y.front ? [3, 2] : [2, 3])]))
  }
  for (const key of Object.keys(rides)) race(key, 'beside', key)
  for (const a of ['driving', 'sitting']) {
    race(a, 'beside', a === 'driving' ? 'sitting' : 'driving')
    for (const b of ['driving', 'sitting']) race(a, 'chasing', b)
  }
  for(const a of ['sitting','skating','surfing','scooting','driving']){
    for(const b of ['sitting','skating','surfing','scooting','driving']){
      if(!rides[a]||!rides[b])continue
      for(const link of ['beside','chasing','facing','driving'])race(a,link,b)
    }
  }

  add(['beside','pulling'],stage('a tug of war',[left(190,486,578),box(800,494,588),box(503,612,737)],[2,1,0],[7,-7,90]))
  add(['hanging','hanging laundry'],stage('hanging the laundry',[box(749,511,745),box(378,456,333),box(323,548,994)],[1,0,2]))
  add(['hanging','on'],stage('pinning a keepsake',[box(739,480,717),box(337,429,393),box(337,607,895)],[1,0,2]))
  add(['on','spinning a plate'],stage('a balancing act',[box(481,383,640),box(493,837,332),box(742,253,356)],[2,0,1]))
  add(['tying a bow','on'],stage('tying a ribbon',[left(217,555,638),box(628,609,398),box(707,467,853)],[1,0,2]))
  add(['lowering','on'],stage('lowering a load',[box(615,398,993),box(341,612,474),box(320,785,747)],[1,0,2]))
  add(['delivering mail','recipient'],stage('making a delivery',[left(213,529,632),box(441,591,439),box(738,492,750)],[1,0,2]))
  for(const a of ['riding','sitting','on'])for(const b of ['riding','sitting','on']){
     add([a,b],stage('a stack of riders',[box(523,186,360),box(502,476,542),box(500,754,652)],[0,1,2]))
  }

  // Paired performances share one stage but retain individual scales.
  // Position instruments towards the center while keeping horns, bows
  // and microphones clear of the opposite performer.
  const music = {
    'playing music': [238, 409, 625, 255, 657, 674],
    'singing': [174, 431, 564, 360, 618, 559],
    'singing on stage': [166, 422, 526, 385, 628, 485],
    'playing drums': [250, 414, 597, 250, 667, 602],
    'playing piano': [250, 413, 595, 250, 675, 682],
    'playing saxophone': [216, 422, 618, 294, 629, 482],
    'playing trumpet': [177, 411, 566, 314, 557, 639],
    'playing violin': [205, 427, 627, 276, 640, 544],
    'playing cello': [173, 420, 552, 323, 574, 683],
    'playing accordion': [249, 407, 578, 250, 644, 599],
  }
  function musician(name, right) {
    const [x, y, scale, u, v, size] = music[name]
    return right ? [box(1000-x, y, scale), box(1000-u, v, size)] :
      [left(x, y, scale), left(u, v, size)]
  }
  for (const role of ['playing music', 'playing drums', 'playing piano', 'playing saxophone']) {
    const [actor, instrument] = musician(role, false)
    const [partner, other] = musician(role, true)
    add(['beside', role], stage('a pair of musicians', [
      actor, partner, [instrument, other],
    ], [2, 0, 1]), null, true)
    add([role, 'beside'], stage('playing to a friend', [
      actor, instrument, box(749, 489, 701),
    ], [1, 0, 2]))
  }
  function duet(a,b) {
    add([a, 'beside', b], stage('performing a duet', [
      ...musician(a, false), ...musician(b, true),
    ], [1, 3, 0, 2]))
  }
  for (const [a,b] of [
    ['playing music','playing drums'], ['playing music','playing piano'],
    ['playing music','playing accordion'], ['playing music','playing saxophone'],
    ['playing music','playing trumpet'], ['playing saxophone','playing violin'],
    ['playing saxophone','playing drums'], ['playing saxophone','playing piano'],
    ['playing saxophone','playing trumpet'], ['playing violin','playing cello'],
    ['playing violin','playing piano'], ['singing','playing piano'],
    ['singing','playing music'], ['singing','playing drums'],
    ['singing','playing saxophone'], ['playing piano','playing drums'],
    ['singing on stage','playing piano'], ['singing on stage','playing drums'],
    ['singing on stage','playing music'],
  ]) {
    duet(a,b)
    duet(b,a)
  }
  for (const key of ['playing music', 'singing', 'playing saxophone', 'playing violin']) duet(key,key)
}
