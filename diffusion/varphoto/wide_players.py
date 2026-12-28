"""Independent, unoccluded pose curriculum for the factorized animal student.

Each group is two different natural-language descriptions with independent
noise centers. The clear, flat ground is a deliberate intervention for
learning complete silhouettes. Nothing here selects an inference result.
"""
SUBJECTS={
 'wolf':('gray timber wolf with silver fur','wild black wolf with amber eyes'),
 'fox':('red fox with a white tipped tail','silver fox with a bushy white tipped tail'),
 'rabbit':('tawny brown rabbit with a white belly','fluffy white rabbit with pink ears'),
 'dog':('black and white border collie','floppy eared golden retriever'),
 'cat':('ginger tabby cat','sleek black and white cat with green eyes'),
 'tiger':('orange Bengal tiger with black stripes','white tiger with dark stripes'),
 'lion':('male lion with a rich tawny mane','golden African lioness'),
 'bear':('large brown grizzly bear','stocky American black bear'),
 'deer':('spotted fallow deer stag with antlers','white tailed doe'),
 'elephant':('young gray African elephant with large fan ears','Asian elephant with a curved trunk'),
 'horse':('chestnut horse with a long flowing mane','white Arabian horse'),
 'goat':('bearded white goat with curved horns','little brown mountain goat'),
 'raccoon':('silver raccoon with a bushy striped tail','plump gray raccoon with a black face mask'),
 'toad':('stocky brown warty toad','olive green common toad with golden eyes'),
 'frog':('small bright green tree frog','brilliant blue poison dart frog with black spots'),
 'panda':('rusty red panda with a ringed tail','fluffy cinnamon red panda with white cheeks'),
 'giraffe':('adult reticulated giraffe','young giraffe with cinnamon patches'),
 'penguin':('emperor penguin with gold neck markings','small black and white gentoo penguin'),
 'zebra':('striped plains zebra with a dark mane','young slender zebra with bold black stripes')}
POSE={
 'sleeping':('fast asleep, curled into a round ball, muzzle resting on the ground, eyes shut',
             'asleep on its side with eyes closed, its head resting on crossed paws'),
 'walking':('walking to the right in profile, one front leg lifted, other feet on level ground',
            'walking briskly to the left, one front foot ahead, head turning slightly toward the camera'),
 'running':('running at full speed to the right, long stride, hind legs kicking back',
            'running toward the camera on a diagonal, forelegs driving forward'),
 'jumping':('jumping to the right in midair, stretched out sideways, rear legs extended',
            'leaping upwards, forelegs raised high, hind legs streaming below'),
 'sitting':('sitting still and looking directly into the lens, front feet planted apart',
            'sitting upright turned a little to the right, front feet on the ground')}
# Additional coverage, plus a controlled replacement for the snow-buried
# wolf and log-occluded sleeping fox seen in the first pose transfer test.
ROSTER={
 'sleeping':'fox wolf rabbit frog toad',
 'walking':'wolf fox dog cat rabbit tiger lion bear deer horse goat raccoon giraffe',
 'running':'cat bear lion raccoon panda',
 'jumping':'wolf dog cat rabbit frog toad fox',
 'sitting':'wolf tiger toad raccoon'}
LABELS=['pose-'+n+'-'+k for k,names in ROSTER.items()for n in names.split()]
def pair(label,slot):
    assert label in LABELS and slot==0
    _,name,act=label.split('-')
    out=[]
    for i in range(2):
        what=SUBJECTS[name][i]
        article='An' if what[0].lower() in 'aeiou' else 'A'
        where=('smooth pale sandstone','flat light gray stone')[i]
        light=('soft daylight','bright overcast daylight')[i]
        pose=POSE[act][i]
        if name in ('toad','frog'):
            if act=='sleeping':
                pose=('sleeping with eyes closed and legs tucked tightly to its sides','resting with eyes shut, its chin flat on the stone')[i]
            if act=='jumping':pose=pose.replace('rear legs','long hind legs').replace('forelegs','front legs')
        text=(f'Full length natural wildlife photograph, {light}. {article} {what} {pose}. '
              f'Side lighting reveals clear texture. Broad open {where} below, blurred muted landscape far away. '
               'The entire animal is visible with clear space all around it, including the feet. Crisp detail, low camera at eye level.')
        out.append(dict(prompt=text,tags=[act]))
    return out
if __name__=='__main__':
    from wide_roster import ANIMALS
    from wide_active import ACTION
    assert all(n in ANIMALS and a in ACTION for _,n,a in [p.split('-')for p in LABELS])
    prompts=[p['prompt'] for l in LABELS for p in pair(l,0)]
    assert len(prompts)==len(set(prompts))
    print(len(LABELS),'poses',len(prompts),'captions',max(len(p.split())for p in prompts),'max words')
