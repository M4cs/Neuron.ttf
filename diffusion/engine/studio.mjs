// Reusable actions for learned props. The aliases here describe how a
// noun is used. The noun on its own keeps its normal still-life sense.
import fs from 'node:fs'
const poses=JSON.parse(fs.readFileSync(new URL('./poses.json',import.meta.url)))

const terms={
 frying:'frying|fries|fried|frying an|frying up|frying eggs|making eggs|making an omelette|making an omelet|making pancakes|flipping pancakes|flipping a pancake|sauteing|pan frying|stir frying|cooking breakfast',
 painting:'painting a landscape|painting a picture of|painting a masterpiece|painting on canvas|painting a canvas|paints a picture|painting with|holding a paintbrush|drawing on|doodling|sketching a portrait|making a painting|painting at an easel',
 fishing:'fishes for|catching fish|catching a fish|casting a rod|casting a fishing rod|fishing off|fishing on|fishing in|on a fishing trip|holding a fishing rod|going fly fishing|fishing from|casting its line|reeling in a fish',
 reading:'reading a story|reading a bedtime story|reads a story|reading a newspaper|reading a comic|reading quietly|reading aloud|reading in|learning to read|studies|looking at the pages of',
 photographing:'snapping a picture|snapping pictures|shooting photos|taking a photograph of|taking a photo of|taking a picture of|taking photographs|takes photos|takes a picture|taking a snapshot|making a movie|recording a video|taking a video|posing for a selfie|using a camera',
 swinging:'on the swings|on a swing set|riding a swing|swinging on a swing|swaying|playing on a swing|swinging from a rope|swinging on a rope',
 'shooting hoops':'shooting hoops|playing basketball|playing hoops|making a basket|scoring a basket|taking a free throw|shooting baskets|slam dunking|slam dunk|dunking|dunks|dunking a basketball|playing ball at the gym',
 'playing soccer':'playing soccer|playing football|kicking a goal|kicking a soccer ball|playing a soccer game|taking a penalty kick|taking a penalty|soccer practice|scoring a goal|scoring goals|kicking a football|shooting a goal|practicing soccer|scoring a penalty|plays soccer',
 'playing tennis':'serving in tennis|hitting a ball with a racket|swinging a racket|plays tennis|playing lawn tennis|playing squash|playing racquetball|practicing tennis',
 'playing baseball':'hitting a baseball|playing softball|stepping up to bat|swinging a baseball bat|swinging a bat|playing rounders|batting a ball|plays baseball',
 'playing saxophone':'playing sax|playing a sax|playing the sax|playing jazz|playing smooth jazz|playing the saxophone|playing saxophone|playing a saxophone|playing a sax solo|blowing a saxophone|playing a saxophone solo|jamming on sax',
 'playing trumpet':'playing trumpet|playing a trumpet|playing the trumpet|blowing a trumpet|blowing the trumpet|blowing a horn|playing the horn|playing brass|trumpeting',
 'playing violin':'playing violin|playing a violin|playing the violin|playing a fiddle|playing fiddle|playing the fiddle|fiddling|bowing a violin|practicing violin',
 sipping:'sipping a soda|having a milkshake|sipping a milkshake|drinking a smoothie|drinking juice|drinking through a straw|sipping through a straw|sipping on|having a soda|drinking a soda|sipping juice|drinking lemonade|drinking boba',
 woodworking:'woodworking|wood carving|doing woodwork|carving wood|cutting wood|sawing|sawing wood|sawing a board|chopping wood|building a table|doing carpentry|working with wood|making furniture|doing woodwork|using a saw',
 stirring:'stirring|stirs|stirring a pot|stirring soup|stirring a pot of soup|cooking soup|making soup|boiling|boiling water|cooking stew|making stew|brewing|brewing a potion|brewing potions|cooking in a pot|cooking ramen|cooking noodles|whisking|simmering',
 writing:'writing a letter|writes a letter|writing a story|writing a poem|keeping a diary|writing in a diary|journaling|taking a test|doing math|marking papers|doing schoolwork|doing its homework|using a pen|holding a pencil|practicing calligraphy|making a list|filling out a form',
 singing:'singing karaoke|singing on|singing into a microphone|singing to a crowd|singing in|singing a ballad|singing in a band|performing on|playing a show|on vocals|giving a talk|singing opera|doing stand up comedy|doing stand up|telling jokes|giving a lecture|broadcasting|podcasting',
 weightlifting:'lifting weights|lifting a weight|lifting a barbell|lifting heavy weights|lifting dumbbells|weightlifting|powerlifting|weight training|working out|working out at|working out in|exercising|doing a workout|bench pressing|doing squats|pumping iron|deadlifting|doing deadlifts|at the gym lifting weights',
 skipping:'skipping rope|skipping with a rope|jumping rope|jumping a rope|jumping with a rope|doing jump rope|playing jump rope|jump roping|jumping over a rope',
 skiing:'skiing|skis down|going skiing|skiing down|skiing down a mountain|skiing downhill|water skiing|ski jumping|cross country skiing|on skis|on a pair of skis|hitting the slopes|snow skiing',
 'flying a kite':'flying a kite|flying the kite|flying kites|flying his kite|flying her kite|flying its kite|flying a little kite|playing with a kite|holding a kite|flies a kite|launching a kite',
 baking:'baking|bakes|baking a|baking a cake|baking cakes|baking a birthday cake|baking cookies|making a cake|making cookies|decorating a cake|frosting a cake|baking bread|icing a cake|cooking a cake|making dessert|making cupcakes|baking cupcakes',
 watering:'watering|waters|watering the plants|watering plants|watering a plant|watering a garden|watering the garden|watering flowers|watering the flowers|watering a flower|tending the plants|taking care of plants|doing gardening|working in the garden|watering a tree|gardening with',
 experimenting:'experimenting|doing science|in the laboratory|doing chemistry|conducting an experiment|conducting experiments|doing experiments|doing a science experiment|performing an experiment|mixing chemicals|mixing potions|making potions|making a potion|mixing a potion|holding a test tube|doing research|testing a sample|doing lab work',
 stargazing:'stargazing|star gazing|looking through a telescope|looking through the telescope|looking at the stars|observing the stars|watching stars|watching the stars|watching the night sky|gazing at the stars|studying the stars|doing astronomy|using a telescope|looking at planets|searching the stars|looking into space',
 'mixing music':'mixing music|mixing records|mixing beats|mixing tracks|mixing songs|making beats|dropping the beat|dropping a beat|spinning records|spinning vinyl|playing records|playing turntables|on the decks|djing|doing a dj set|playing a dj set|being a dj|playing at a rave|scratching records|producing music',
 casting:'casting a spell|casting spells|conjuring magic|casting a magic spell|casting a fireball|casting a magic missile|doing a magic trick|doing magic tricks|performing a magic trick|holding a wand|waving a magic wand|waving its wand|using magic|performing sorcery|casting a curse|casting a charm',
 sweeping:'sweeping|sweeps|sweeping the floor|sweeping up|sweeping with|sweeping the street|cleaning the floor|cleaning the house|sweeping with a broom|brushing the floor|dusting|tidying up|sweeping leaves',
 grilling:'grilling|grills|grilling out|grilling burgers|grilling a steak|grilling hot dogs|grilling meat|barbecuing|barbequing|having a barbecue|having a bbq|cooking on a grill|making burgers|flipping burgers|cooking burgers|having a cookout|hosting a barbecue|roasting meat',
 'playing cello':'playing the cello|playing a cello|playing cello|practicing cello|bowing a cello|performing a cello solo',
 'playing accordion':'playing an accordion|playing the accordion|playing accordion|playing a concertina|squeezing an accordion|playing a squeeze box|playing folk music'
}
const settings={
 painting:'artstudio',fishing:'fishingpier',swinging:'playpark','playing soccer':'soccerpitch',
 singing:'backstage',weightlifting:'gym',skipping:'playpark',baking:'bakerycounter',experimenting:'labbench',
 stargazing:'moonwood','mixing music':'dancefloor',grilling:'firelightcamp'
}
export function studio(spec,rules){
 const names=new Set(spec.subjects),results=[]
 for(const pose of poses){
    if(!names.has(pose.name))continue
    const name=pose.role
    const setting=settings[name]||pose.scene
    if(!spec.scenes.includes(setting))throw Error('Unknown setting for '+name+' / '+setting)
    const existing=rules.find(k=>k.name===name)
    const row={name,a:pose.a,b:pose.b,firstInFront:pose.firstInFront,setting,implicit:pose.name,
       phrases:[...new Set([...(existing?.phrases||[]),...terms[name].split('|')])],angles:[0,0]}
    if(existing)Object.assign(existing,row)
    else rules.push(row)
    results.push({...pose,setting})
 }
 return results
}
export function bindStudio(poses,add){
 const other={
    frying:'cooking',sipping:'drinking',stirring:'cooking',playing:'playing music',singing:'holding',
    'flying a kite':'piloting',casting:'casting a spell',reading:'holding',writing:'holding',
    sweeping:'cleaning',watering:'gardening',weightlifting:'lifting',skiing:'sliding',
    woodworking:'repairing'
 }
 for(const pose of poses){
    const role=pose.role
    const actions=[role]
    if(other[role])actions.push(other[role])
    if(role.startsWith('playing ')||['mixing music','shooting hoops'].includes(role))actions.push('playing music','holding')
    const names=[...pose.targets,pose.name]
    add([...new Set(actions)].join('|'),names.join('|'),role,pose.setting,pose.name)
 }
}
