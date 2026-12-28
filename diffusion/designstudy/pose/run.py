"""Fit and audit tiny pose models. Execute with python pose/run.py."""
import os
for variable in ["OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"]:
    os.environ[variable]="1"
import json
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import authored
from features import PLAN, HERE, ROOT, OUT, W, H, COUNT, labels, isolate, features, left_facing, SCALE
from learn import fit, calibrate, float_model, grouped_means
from evaluate import evaluate


def digest(path):
    with path.open("rb") as stream:
        h = sha256()
        for block in iter(lambda: stream.read(1024*1024), b""):
            h.update(block)
        return h.hexdigest()


def verify():
    frozen = json.loads((HERE/"study-lock.json").read_text(encoding="utf8"))
    for filename, expected in frozen.items():
        source = (HERE/filename).read_text(encoding="utf8").replace("\r\n","\n")
        assert sha256(source.encode("utf8")).hexdigest() == expected, filename
    for name in ["rows.jsonl","masks.u8"]:
        assert digest(ROOT/name)==PLAN["sources"][name],name
    return frozen


def store(path,b):
    (OUT/path).write_bytes(b)
    return dict(name=path, bytes=len(b), sha256=sha256(b).hexdigest())


def experiments():
    frozen = verify()
    rows = [json.loads(s) for s in (ROOT/"rows.jsonl").read_text(encoding="utf8").splitlines()]
    assert [r["id"] for r in rows] == list(range(11520))
    controls = isolate(rows)
    masks = np.memmap(ROOT/"masks.u8",mode="r",dtype=np.uint8,shape=(len(rows),H,W))
    target, valid = labels(rows)
    splits = np.array([r["split"] for r in rows])
    restricted = np.array([[a,b] in PLAN["restricted"] for a,b,_,_ in controls])
    OUT.mkdir(exist_ok=True)
    report = dict(protocol=PLAN,freeze=frozen,tests={})
    for arm in PLAN["arms"]:
        name = arm["input"]
        x, actions, right, origin2, bounds = features(controls,masks==1 if name=="profile" else None)
        assert x.dtype == np.int8 and x.shape == (11520,53 if name=="profile" else 11)
        ref = np.array([authored.points(a,b,g,bounds[i] if bounds is not None else None)
                        for i,(a,b,g,_) in enumerate(controls)])
        prior = left_facing(ref,right)
        origin = origin2[:,None,:] * .5
        estimate = lambda rel: left_facing(rel.reshape(len(x),COUNT,2)+origin,right)
        for role in PLAN["roles"]:
            experiment = role["fit"]
            key = experiment+"-"+name
            train = splits == "train"
            if experiment=="novel_pair":
                train &= ~restricted
                assert np.all(restricted[np.isin(splits, role["eval"])])
                assert not np.any(train & restricted)
            assert int(train.sum()) == role["n"]
            tc = [c for c,keep in zip(controls,train) if keep]
            xt, at = x[train], actions[train]
            yt = (left_facing(target[train],right[train])-origin[train]).reshape(len(xt),-1)
            vt = valid[train].repeat(2,axis=1)
            mean = grouped_means(tc,yt,vt,controls)
            learned, trace = fit(xt,at,yt,vt,arm["hidden"])
            model = calibrate(learned, xt)
            encoded = model.encode()
            qrel = model.infer(x,actions)
            predq = estimate(qrel/SCALE)
            qcoords = np.rint(predq*SCALE).astype("<i2")
            qcoords[~valid] = -32768
            guesses = dict(authored=prior,train_mean=estimate(mean),
                           float=estimate(float_model(learned,x,actions)),int8=predq)
            known = {a.tobytes() for a in xt}
            novel = np.array([a.tobytes() not in known for a in x])
            result = {"train":len(xt),"source":name,"d":x.shape[1],"hidden":arm["hidden"],
                      "model":store(key+".bin",encoded),
                      "coordinates":store(key+".i16",qcoords.tobytes()),
                      "train_rmse_px":trace,"known_features":len(known),"eval":{}}
            for split in role["eval"]:
                take = splits==split
                if split != "train":
                    assert not np.any(take & train)
                metrics = evaluate(rows,target,valid,actions,take,guesses,masks,novel)
                result["eval"][split] = metrics
                print(key,split,len(encoded),"bytes", {k:round(v["all"]["mean"],3)
                      for k,v in metrics["methods"].items()},flush=True)
            report["tests"][key] = result
    store("results.json",(json.dumps(report,indent=2)+"\n").encode())
    print("Wrote",OUT)


if __name__ == "__main__":
    experiments()
