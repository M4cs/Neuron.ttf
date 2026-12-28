"""Shared left-facing riding kinematics. All landmarks are in native x,y pixels."""
import numpy as np
ACTIONS=('riding',)
DESIGNS=('wizard','robot','fox','rabbit','cat','red panda','toad','dog','bear','bird','pelican')
COLORS=dict(zip(DESIGNS,('purple','silver','red','blue','golden','red','green','brown','brown','blue','white')))
GESTURES=(0,1,2,3,4)
TRAIN=(0,1,2,3)
HELD=(4,)
NAMES=('steady','gallop','balance','tucked','forward seat')
PALETTE=np.array([[23,20,38],[56,50,81],[116,73,151],[187,131,217],[119,56,70],[222,87,72],[255,150,84],[255,210,119],[255,241,201],[23,75,99],[37,138,150],[99,206,191],[182,231,219],[82,132,78],[178,207,95],[250,148,171]],dtype='u1')
def controls(row=None,seed=0,**kw):
    v={**(row or {}),**kw}
    d=v.get('design',v.get('actor','wizard'));g=int(v.get('gesture',seed%5));action=v.get('action','riding')
    if action not in ACTIONS or d not in DESIGNS or g not in GESTURES or v.get('color',COLORS.get(d))!=COLORS[d]:raise ValueError((action,d,g))
    def pick(*args):return args[g]
    frog=d=='toad';wide=d in ('bear','red panda','toad');bird=d in ('bird','pelican');robot=d=='robot';robe=d=='wizard'
    # Palette and profile change anatomy, never the shared contact targets.
    x=pick(102,94,108,100,98)+(6 if bird else (2 if wide else 0))
    y=pick(34,38,34,40,36)+(2 if frog else 0)-(2 if d=='pelican' else 0)
    if robot:y+=2
    if robe:y-=2 if g in (1,3) else 0
    # Seat center stays fixed while rider shifts weight into knees and wrists.
    hy=pick(66,63,66,67,64);hx=pick(99,104,98,100,103)
    anchor=[96,70];hand=[72,66];foot=[92,94]
    sx=round(.5*x+.5*hx)+pick(6,2,8,7,3)
    sy=y+(18 if bird else (12 if robot else 15))
    if robe:sy=y+23;sx+=4
    elif d in ('dog','bear'):sy+=5;sx+=4
    elif d in ('red panda','toad','bird','pelican'):sy+=3;sx+=2
    else:sy+=2;sx+=1
    kx=pick(85,80,83,87,81)+(2 if frog else 0)
    ky=pick(78,73,80,75,76)+(1 if frog else 0)
    # The far limb either grips the other side of the neck or counterbalances in mid-turn.
    fe=[round(x-22),56];fh=[68,63]
    if g==2:fe=[x-35,39];fh=[x-42,18]
    if g==3:fe=[x-19,60];fh=[74,60]
    if g==4:fe=[x-10,59];fh=[68,64]
    u=[pick(96,88,100,94,93),pick(62,59,60,66,58)]
    if d in ('dog','bear','wizard'):u[1]+=3
    if d in ('toad','red panda','pelican','bird'):u[1]+=1
    if d in ('bear','toad'):u[0]+=2
    if bird:u[0]+=2
    anchors=dict(face=[x,y],saddleBack=anchor,hand=hand,foot=foot,contact=hand,hip=[hx,hy],neck=[x+1,y+14],
        nearShoulder=[sx,sy],farShoulder=[x-9,y+15],nearElbow=u,farElbow=fe,nearGrip=hand,farGrip=fh,
        nearKnee=[kx,ky],nearFoot=foot,farKnee=[kx-4,ky-4],farFoot=[92+pick(1,7,3,-2,4),90])
    return dict(id=DESIGNS.index(d)*len(GESTURES)+g,action=action,gesture=g,pose=NAMES[g],design=d,color=COLORS[d],
                face=anchors['face'],saddleBack=anchor,hand=hand,foot=foot,contact=hand,contacts=[anchor,hand,foot],anchors=anchors,
                split='test' if g in HELD else 'train',facing='left')

