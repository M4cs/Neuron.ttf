# Varmix scene labels

[Pelican transfer cases](pilot/pelican.png) · [16 other-action references](pilot/train.png) · [Matching reserved actors](pilot/transfer.png) · [All 26 withheld pairs](pilot/all-held.png)

These pictures are source labels for joint training. They are deterministic compositions of original local foreground, portrait and world artwork. They show the expected result before quantization, fitting, denoising or font shaping. No prompt file or legacy raster enters this builder.

## Access

From the parent diffusion directory, after building the arrays, use

```python
import varmix
rows, x = varmix.load("train")
assert x.shape == (8424, 128, 192)
assert x.dtype.name == "uint8"
item = rows[0]
```

Use the training split for fitting. Read `varmix.load('test_transfer')` only for evaluation. Use the local list position to index the corresponding memory map. Row id is global and starts at 8424 in the transfer split. `load(None)` returns both partitions in that global order for audit. The positions are grouped by actor, so shuffle the training indices before selecting a minibatch. The 16 colors come from `varmix.manifest()['palette']`.

Each row carries noun, legacyId, family (feathers or mammals), action, gesture, color, design (body), layout (portrait index), setting, worldLayout, light, variant, caption, source and split. The nested proof keys identify each input bank and its global row. Face and neck are given in the half-size 96 by 64 coordinate system. Foreground and frame hashes use 192 by 128 native bytes. A scene ID or hash is a provenance key and must stay out of model conditioning.

## Split and diversity

The [plan](plan.json) assigns one withheld action to each of 26 nouns before palette, pose or scenery expansion. The source roster covers 12 birds and 14 mammals. Every noun receives the same ten possible actions. For each noun-action pair the builder uses three training portraits, six training gestures and two settings or light combinations. Each foreground appears once in daylight and once at sunset. Colors follow the portrait's intended body palette. Mammal sleep poses use closed-eye portraits. Birds keep their ordinary portraits.

| Count | Train | Transfer |
| --- | ---: | ---: |
| Noun-action combinations | 234 | 26 |
| Distinct foregrounds | 4,212 | 468 |
| Distinct 192×128 scenes | 8,424 | 936 |
| Distinct source portrait labels including eye state | 117 | 78 |
| Distinct body-bank rows including color | 2,274 | 408 |
| Distinct world labels | 383 | 338 |

The full corpus has 9,360 unique frames and 4,680 unique foregrounds. The image bytes were grouped globally by SHA-256 before materializing the partitions. There were zero duplicates. Frame hashes, foreground hashes, captions and noun-action pairs are disjoint. The same 78 portrait identities, 282 body rows, 338 world images and ten actions intentionally occur on both sides. Some sleeping portraits reuse identities with a different expression. All sources have training-only provenance. The original banks' reserved designs and body gestures remain outside both partitions. The split tests the joint denoiser's exposure to combinations. Its validity as a model test depends on upstream provenance and any additional data used by the fitter. It does not establish unseen artist, unseen actor or open-ended language generalization.

The scene choices favor physically plausible settings but are authored. All surfing rows use a beach. Snow sports favor snowy mountains. Backgrounds have independent daylight and sunset palettes while a given foreground keeps its ink. There is no learned relighting in this dataset.

## Audit

An [independent reconstruction](audit.json) placed opaque portrait samples between the two body layers over each world. It reproduced every frame. The source checks found all eye anchors clear and retained at least 70.79% of the source portrait area. At 7,020 equipment landmarks over the 4,680 unique foregrounds, the visible extremity lay within one native pixel of the corresponding pre-occlusion equipment. A negative control reading the extremity mask 24 pixels away missed every target at tolerance two. The car door covered the hip in 468 of 468 unique drivers. These are geometric proxies for the source, with no image-based claim about a fitted model.

Each of the nine withheld pelican cycling rainbow references retains all eight band labels. Of 1,170 rainbow cases, the foreground covers the innermost violet label completely in [five scenes](pilot/edge.png). All seven outer bands remain visible. The proof sheets use the first pose and portrait in each listed pairing or the complete subset named on the sheet. [Proof index](pilot/index.json) lists exact row IDs and hashes.

## Reproduction

Use the original local banks in [Varbirds](../varbirds/README.md), [Varmuzzles](../varmuzzles/README.md), [Varplume](../varplume/README.md), [Varfur](../varfur/README.md), [Varweather](../varweather/README.md) and [Varvalley](../varvalley/README.md). Their array manifests, plans and loader digests are pinned in [freeze.json](freeze.json). [Varskeleton](../varskeleton/README.md) supplies the empty equipment masks for the independent audit. Follow each project's own source record and notices. This folder grants no new license.

Run in this directory with Python 3.11, NumPy and Node 22. No GPU, outside data, server or browser is needed.

```
python -B build.py
python -B audit.py --check
node proof.mjs
node verify.mjs
```

A repeat build compares the reconstructed data to the existing arrays without overwriting them. [Expected hashes and true counts](expected.json) include all rows, frame bytes and detailed exposure totals. Generated arrays and full row metadata remain local. Only the private source, evidence and proof sheets appear in include.txt.
