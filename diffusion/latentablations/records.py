"""Read the exact Four Shores split without modifying its generated artifacts."""
from common import (np, SOURCE, FIT, BANK, POSE, check, load, json, hashlib)
from collections import Counter

def records():
    meta=load(FIT/"inputs.json")
    for key,name in [("metadata","rows.jsonl"),("source","scenes.u8"),("masks","masks.u8")]:
        check(SOURCE/name,meta[key])
    original=[json.loads(s) for s in (SOURCE/"rows.jsonl").read_bytes().splitlines()]
    # Mirror the fit-only exclusion in prepare.py and check against its frozen byte digest.
    for i,r in enumerate(original):
        assert r["id"]==i
        if r["split"]=="train" and (r["actor"],r["action"],r["color"])==("fox","flying","purple"):
            r["split"]="test_color"
    canonical="".join(json.dumps(r,sort_keys=True,separators=(",",":"))+"\n" for r in original)
    assert hashlib.sha256(canonical.encode()).hexdigest()==meta["selection"]
    assert Counter(r["split"] for r in original)==meta["split"]
    train=np.array([r["split"]=="train" for r in original])
    with np.load(POSE/"training.npz",allow_pickle=False) as data:
        assert np.array_equal(np.flatnonzero(train),data["rows"])
    assert {r["design"] for r in original if r["split"] in ("test_design","test_both")}.isdisjoint(
        {r["design"] for r in original if r["split"]=="train"})
    assert not any(r["split"]=="train" and (
        (r["actor"],r["action"],r["setting"]) in [
            ("robot","reading","pine lake"),("fox","playing guitar","harbor"),("toad","flying","canal")] or
        (r["actor"],r["action"],r["color"])==("fox","flying","purple")) for r in original)
    shape=len(original),64,96
    images,masks=[np.memmap(SOURCE/name,mode="r",dtype="uint8",shape=shape)
                  for name in ["scenes.u8","masks.u8"]]
    return original,train,images,masks

def truth_codes(original,images,test,allow_cache=True):
    # The legacy cache may be omitted on a clean checkout. Use the same centroid encoder.
    expected="97d6ccd1bc03f4512ee19e4d2de12cab3d3af4ac44ebc1c99bca6be7efd0b13e"
    if allow_cache and (BANK/"codes.u16").is_file():
        check(BANK/"codes.u16",expected)
        return np.memmap(BANK/"codes.u16",mode="r",dtype="<u2",shape=(len(original),32,48))[test]
    from codec import chunks, distinct, encode, rebuild, report
    import torch
    torch.set_num_threads(1)
    check(BANK/"encoder.npz","e9b5f4f16f620a7dcbf173f5b1eca48bf536d1413748bac18f7afa95f503367c")
    m=load(BANK/"codec.json")
    pal=np.array(m["palette"],dtype="uint8")
    patches=chunks(images[test],2)
    keys=np.unique(distinct(patches))
    centers=np.load(BANK/"encoder.npz")["centroids"]
    codes=encode(keys.view("uint8").reshape(-1,4),centers,pal,"cpu")
    z=codes[np.searchsorted(keys,distinct(patches))].reshape(len(test),32,48)
    decoder=np.fromfile(BANK/"decoder.u8","uint8").reshape(2048,4)
    assert report(images[test],rebuild(z,decoder),pal)==m["test"]
    return z
