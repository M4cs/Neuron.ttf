"""Surface layout follows Unified's physical contact lines. No foreground sprites."""
def foreground(g):
    action=g.action;F=g.floor
    q=g.rng('surface')
    if action in ('reading','fishing'):
        x=g.cx-12 if action=='fishing' else g.cx-10
        top=F if g.name in ('mountains','city','sea cliffs','cherry grove') else F-2
        step=q.choice([21,27,32])
        for u in range(x+6,195,step):
            g.r(0,u,top,7,127-top);g.r(4 if not g.night else 1,u+2,top,3,124-top)
            g.r(g.shine,u+1,top+6,1,13)
            g.r(0,u-1,top+11,9,2)
            if q.random()<.72:g.l(0,3,u+5,top+18,u+19,top+6)
        g.r(0,x-2,top,195-x,10);g.r(4,x,top+1,193-x,5);g.r(6,x-1,top,195-x,2)
        g.r(g.shine,x,top,191-x)
        for u in range(x+6,192,13):
            g.r(0,u,top+1,1,5);g.d(g.shine,u+2,top+2)
        return
    if action=='flying':
        for j in range(3):g.rock(q.randint(165,201),130,q.randint(18,33),q.randint(6,15))
        return
    road=action in ('riding','driving')
    variant=(g.idx+q.randrange(3))%6
    top=F-q.randint(10,15) if road else F-4
    shoulder=top-8 if g.high else top-5
    if road and variant in (1,3,5):
        for u in range(q.randint(-7,8),199,[27,23,18][variant//2]):
            g.r(0,u,shoulder-6,4,14);g.r(1,u+1,shoulder-5,2,10)
            g.r(6 if not g.night else 11,u+1,shoulder-5,2,2)
        g.r(0,0,shoulder-4,192,4);g.r(9,0,shoulder-3,192,2);g.r(g.shine,0,shoulder-4,192)
    if road and variant==4:
        g.r(0,0,top-7,192,8)
        for j in [0,1]:
            for u in range(-8*j,193,17):
                g.r(q.choice([9,1,4]),u,top-6+j*3,16,2)
        g.r(g.near,0,top-7,192)
    g.r(0,0,top,192,128-top)
    g.r(1,0,top+3,192,128-top-3)
    g.r(g.near,0,top+2,192)
    g.r(g.shine,0,top,192)
    if road:
        for j in range(29):
            x=q.randint(-9,191);y=q.randint(top+4,127)
            g.r(q.choice([0,1,9] if g.day or g.night else [0,1,4]),x,y,q.randint(3,16))
        if variant in (2,5):
            for x in range(0,212,21):
                g.p(0,x,top+4,x+2,top+4,x+7,top+1,x+5,top+1)
            for j in range(12):g.r(9,q.randint(0,190),q.choice([top+3,top+4]),q.randint(3,14))
        if g.night or g.weather=='overcast':
            for j in range(16):g.r(q.choice([9,2,10]),q.choice([q.randint(-2,24),q.randint(165,187)]),q.randint(top+4,126),q.randint(3,13))
        g.r(0,g.cx-69,F-1,134,3);g.r(0,g.cx-56,F+2,110,1)
        if variant in (0,2,4):
            stride=q.choice([54,62,70])
            for x in range(-q.randint(0,stride),200,stride):g.r(g.shine,x,125,stride*.56,2)
        else:
            for y,c in [(124,0),(125,7 if g.day or g.light=='sunset' else 11),(126,0)]:g.r(c,0,y,192)
    else:
        for y in range(top+4,128,6):g.r(0,0,y,192)
        for j in range(41):
            x=q.randint(-9,190);y=q.randint(top+3,127)
            g.r(q.choice([9,4,0]),x,y,q.randint(3,17))
    if g.weather=='wind' and road:
        for j in range(6):
            x=q.choice([q.randint(-4,11),q.randint(174,188)])
            g.r(g.shine,x,q.randint(top-10,125),q.randint(2,11))
    if g.name in ('cherry grove','cherry pond'):
        for j in range(27):g.r(q.choice([15,3,4]),q.randint(0,191),q.randint(top+3,126),q.choice([1,2,3]))
