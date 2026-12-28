"""Fixed before any seed draws. The last two primary layout families in each row are held out."""
PALETTE=[[23,20,38],[56,50,81],[116,73,151],[187,131,217],[119,56,70],[222,87,72],[255,150,84],[255,210,119],[255,241,201],[23,75,99],[37,138,150],[99,206,191],[182,231,219],[82,132,78],[178,207,95],[250,148,171]]
LAYOUTS={
 'mountains':['ice-teeth','snow-cone','red-mesas','tram-pass','hanging-falls','ember-caldera','karst-spires'],
 'pine lake':['fir-islet','lantern-lodge','glacier-shelf','reed-valley','timber-crossing','fishers-hut','crooked-pine'],
 'sea cliffs':['white-beacon','tidal-arch','terraced-villas','basalt-cascade','cliff-viaduct','wreck-sands','cape-fort'],
 'city':['tower-express','glass-skywalk','clock-quarter','bay-suspension','spire-gardens','orbit-deck','festival-wheel'],
 'cherry grove':['snow-roofs','old-sakura','vermilion-gate','moon-bridge','pagoda-steps','paper-lights','bamboo-path'],
 'cherry pond':['reed-pool','white-teahouse','curved-crossing','willow-garden','bell-pavilion','floating-lanterns','mill-race'],
 'canal':['gable-row','tile-canal','arcade','locks','neon-market','glass-waterfront','swing-bridge'],
 'harbor':['schooner','breakwater','cargo-wharf','red-light','mast-forest','trawler','shore-resort']}
DESIGNS={name:dict(train=items[:5],test=items[5:]) for name,items in LAYOUTS.items()}
assert len({x for v in LAYOUTS.values() for x in v})==56

