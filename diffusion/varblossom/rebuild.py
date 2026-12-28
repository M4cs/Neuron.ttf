"""Fresh end-to-end numeric repeat on the local research volume, with no in-place rewrite."""
import argparse,re,time
import inputs

def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('name', help='Short new directory name underneath blossom/rechecks.')
    ap.add_argument('--compare',action='store_true',help='Compare new arrays and row hashes with the original frozen cohorts.')
    opts=ap.parse_args()
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,32}',opts.name):raise ValueError('Use a lowercase slug')
    origin=inputs.dst
    target=origin/'rechecks'/opts.name
    if origin.resolve() not in target.resolve().parents:raise ValueError('Path leaves the research folder')
    target.mkdir(parents=True,exist_ok=False)
    (target/'LICENSE.txt').write_bytes((inputs.src/'LICENSE.txt').read_bytes())
    inputs.dst=target
    # Import all stages only after binding this fresh run's output folder.
    import identify,segment,curate,quality,screen,freeze,expand,blend,radial,cohort,stems,stalks
    from inputs import source,digest,read,write,json,collections
    train,data=source()
    write(target/'source.json',dict(trainCounts=dict(collections.Counter(r['category'] for r in train.values())),trainRows=digest(json.dumps(train,sort_keys=True).encode()),license=digest((target/'LICENSE.txt').read_bytes())))
    start=time.monotonic()
    identify.fit(train,data)
    segment.run()
    curate.prepare()
    screen.run()
    quality.export()
    freeze.main()
    expand.expand()
    blend.scan()
    radial.radial()
    cohort.save(target/'v2')
    write(target/'v2'/'LOCK.json',freeze.verify(target/'v2'))
    stems.find()
    stalks.pack()
    write(target/'stems'/'LOCK.json',stalks.check(target/'stems'))
    print('Elapsed',round(time.monotonic()-start,2),'s')
    result={}
    for sub in ['.','v2','stems']:
        actual=read(target/sub/'summary.json')['sha256']
        if opts.compare:
            expected=read(origin/sub/'summary.json')['sha256']
            assert actual==expected,(sub,actual,expected)
        result[sub]=actual
    write(target/'repeat.json',dict(sha256=result,matchedOriginal=opts.compare))
    print('All artifacts match' if opts.compare else 'Verified fresh training inputs',target)
if __name__=='__main__':run()
