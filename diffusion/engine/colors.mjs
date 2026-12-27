import fs from 'node:fs'
// Sixteen outputs per image, split into a pair of eight-ink banks.
// Generic color words are print treatments. No shape enters the compiler.
const light={
 paper:'171b38 3e4770 7683ad c6cee5 dfdef6 e9e8f4 f9f6ed ffffff',
 sunset:'190f2d 522245 963351 e65044 703478 ee5a5e ff994d fff398',
 night:'060c23 131c43 29387c 425ba7 0b1748 233472 4c69a7 bfeaff',
 sunrise:'251647 633664 aa526f ec946a 675699 a7709f fda984 fff4a5',
 aurora:'071128 142f50 1a6172 38998f 151148 174564 28cea7 d2ffaf',
 eclipse:'1c0e2a 4d1537 7c234c 993b47 370e39 791b39 e1403a ffbc67',
 twilight:'180c34 341350 763385 bc5897 392982 884baf ff7b82 ffe79b',
 day:'141f45 23477b 447abc 82bde0 3c88df 64bcf0 a6e6fb fff9d2',
 neon:'110927 321049 6a2494 cf348c 260b48 421580 842ca2 6affea',
 cosmic:'0b0823 241659 552f91 9964e6 0a0b29 26135d 582f9c ffedb5',
 underwater:'03112c 052f52 085881 28adbd 0e618d 10a9c3 6bf5ed d0ffe4',
 fire:'200d28 5b183d a52c38 ec4b2e 891b37 b82637 ff702c ffe387',
 winter:'101a48 244376 4775b2 a6d2e6 4967b5 8accec bedff8 f6ffff',
 violet:'170e36 371a60 663497 a962d4 302458 603983 8c57b7 fadde1',
 overcast:'0e1a34 26385a 536487 8293b1 5e7292 819bbb b6c6d6 ffebce',
 forest:'061629 0b3943 176355 349862 1a606c 56beb2 bbdc73 ffffba',
 leaf:'0a1830 12505a 298757 79bd53 2f94c5 64d4dd c1efb3 ffffa2',
 sand:'2c1231 6f2641 b3503b ef8f42 e54b34 fe8649 ffb759 fff9ae',
 wood:'291327 542233 96483c cd7b48 79445c ce624c f8ad55 fff4b5',
 ocean:'08143b 103a83 1462ad 2aa9d7 088edc 4fc5ee 89edfc fff9bd',
 blossom:'391533 763350 d55284 fa82a3 8b79c1 f79ab8 ffbab9 fffabe'
}
const defaults={
 paper:'paper',mountains:'sunset',castle:'twilight',city:'neon',islands:'ocean',desert:'sand',forest:'forest',beach:'ocean',ocean:'ocean',meadow:'leaf',snow:'winter',space:'cosmic',moon:'night',mars:'fire',underwater:'underwater',jungle:'forest',volcano:'fire',canyon:'sunset',cave:'violet',lake:'aurora',swamp:'forest',park:'leaf',garden:'blossom',village:'sunrise',farm:'leaf',road:'sunset',temple:'sunset',ruins:'sunrise',pyramids:'sand',bridge:'sunset',harbor:'twilight',cabin:'wood',camp:'night',waterfall:'ocean',savanna:'sand',graveyard:'violet',room:'wood',kitchen:'sunrise',library:'wood',lab:'neon',stage:'twilight',street:'neon',cafe:'wood',school:'day',factory:'fire',airport:'day',station:'sunset',stadium:'leaf',sky:'day'
}
const colors={
 red:'210f26 531834 891d37 c62736 f33a38 ff7560 ffb278 fff4bc',
 orange:'231126 681f34 a13433 da512c f68136 fca84a ffd475 fff7c8',
 yellow:'25122e 6e2630 a64722 ce7619 f8b722 ffd83c fff59b fffedf',
 green:'071427 08353c 085641 148951 42be58 89e350 dbff81 f7ffce',
 blue:'091333 192059 28338f 2755d9 277cf7 54b6ff a4e8fb edfdfe',
 purple:'170b2a 321050 491b86 722bb5 9d48e3 c889f6 f1bdff fff5ea',
 pink:'240b27 570e43 922362 c82a78 f15492 ff89ae ffbebc fff1ba',
 black:'07091c 16172b 262840 35354f 4a5067 5d677e 8893a7 c3ccd3',
 white:'162140 465478 8a9abd a6b6d0 c1d3e3 dde8f2 f3f4f4 ffffff',
 cyan:'051728 0b324c 0a5865 0e858f 1ed3d3 66ecde a2f7e6 ecfff8',
 brown:'22141d 4b2227 763331 9e4d30 bc693e d38b50 eec088 fff0be',
 gold:'211229 54213a 8b3527 c06422 e59426 fcc454 ffea86 fffab6'
}
export function paint({dir,spec,vocab}){
 const {bank,objects}=JSON.parse(fs.readFileSync(dir+'inks.json'))
 const ramps=objects.map(row=>row.map(i=>bank[i]).join(' ')).concat(vocab.colors.map(k=>colors[k]))
 const banks=spec.scenes.map(k=>light[defaults[k]]||light[vocab.sceneInks?.[k]]||vocab.sceneInks?.[k]).concat(vocab.lights.map(k=>light[k]))
 return {ramps,banks}
}
