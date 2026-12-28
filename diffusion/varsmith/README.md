# Smithsonian metadata audit

A text-only inventory of public Smithsonian Open Access catalogue records. It covers every National Zoo metadata shard and a deterministic 16 of 256 National Air and Space Museum shards. The catalogue was read on 2026-12-28. The 276 text inputs used 2,986,714 payload bytes, including both indexes and both XML listings. The downloader targets the public metadata bucket only. No media URLs were requested.

The source repository describes the line-delimited records and owning units. The AWS index points to the individual unit directories, accessed without an AWS account. [Smithsonian metadata repository](https://github.com/Smithsonian/OpenAccess), [public catalogue index](https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/index.txt), [AWS registry](https://registry.opendata.aws/smithsonian-open-access/).

The media-level CC0 field matters. For example, Skip Brown's red panda record explicitly identifies public-domain media. An archival red panda record carries reusable metadata alongside a restricted photograph. [National Zoo red panda](https://nationalzoo.si.edu/object/nzp_NZP-20191021_048SB), [archival record](https://www.si.edu/object/siris_arc_399840). Smithsonian's FAQ permits commercial reuse of designated CC0 media and flags separate third-party rights. [Smithsonian Open Access FAQ](https://www.si.edu/openaccess/faq), [CC0 terms](https://creativecommons.org/publicdomain/zero/1.0/).

## Results

| Filter | Zoo | Air and Space sample |
|---|---:|---:|
| Records | 1,061 | 54 |
| Distinct CC0 image IDs | 1,061 | 400 |
| Explicit high-resolution JPEG links | 1,028 | 358 |
| Linked, sufficiently sized, no error-title marker | 1,018 | 358 |
| Photo credit of any kind | 1,013 | 0 |
| Named contributor or team | 895 | 0 |
| Named and at least 75% retained in a 3:2 crop | 759 | 0 |

Nine Zoo records had a 404 error title and one had a 503 title. They are excluded even though they carry JPEG URLs. The other 33 unlinked records lack an explicit high-resolution JPEG resource. Air and Space includes object-level donors and acquisition details. The photo-specific credit field is absent in this sample. Its 64 linked media from aircraft records include close-ups. Nineteen captions suggest whole views of seven objects. No extrapolation to the full museum is implied.

| Zoo group | Linked | Named | Named with 75% retained | Contributor groups | Estimated sessions |
|---|---:|---:|---:|---:|---:|
| Red panda | 7 | 7 | 7 | 3 | 4 |
| Giant panda | 207 | 206 | 154 | 7 | 23 |
| Sloth and Andean bears | 7 | 7 | 5 | 3 | 4 |
| Clouded leopard, lion and tiger | 31 | 30 | 19 | 5 | 12 |
| Cheetah | 3 | 3 | 3 | 1 | 1 |
| Asian elephant | 3 | 3 | 1 | 2 | 2 |
| Birds | 95 | 68 | 59 | 18 | 38 |
| Gorillas and orangutans | 62 | 62 | 56 | 4 | 12 |
| Zebra | 30 | 30 | 30 | 3 | 4 |
| Reptiles | 128 | 72 | 67 | 8 | 22 |
| Amphibians | 40 | 16 | 13 | 6 | 8 |
| Landscape titles | 7 | 7 | 5 | 2 | 4 |

The two non-panda bear species contribute five sloth bears and two Andean bears. The large-cat group has 21 clouded leopards, six lions and four tigers before the named-credit filter. Twenty frog and four toad links have only seven and one named credits respectively. The landscape titles cover coastal prairie and winter fields.

## How to use the inventory

All evidence is private under `E:/Glyphs/Neuron-Research/smith`. This source folder contains no captured data.

- `counts.csv` provides group, subject, detail and descriptive title totals. These are different breakdowns of the same rows. Image-code-only titles use selected scientific names or exact taxonomy tags.
- `credits.csv` contains all 1,376 linked candidates. Preserve `photoCredit`, `collectionCredit`, the source institution, original record ID, `recordUrl`, `licenseUrl`, image ID, direct JPEG address, and exact metadata source and line. A donor credit must never be presented as a photographer credit.
- `nzp-media.jsonl` and `nasm-media.jsonl` contain the full CC0 image audit with rejection reasons. The corresponding `*-records.jsonl` files include empty records. `*-linked.jsonl` applies the direct-link filter.
- `red-pandas.jsonl` contains seven entries. `zoo-named.jsonl` contains 895. `zoo-reduced.jsonl` suggests 323 candidates after keeping at most one per contributor, shooting day and detailed subject, preferring uncropped area. It omits building and track-only titles. `aircraft-candidates.jsonl` keeps 19 possible whole views based on captions.
- `summary.json`, `sample-plan.json`, `transfers.jsonl` and `evidence.json` preserve counts, shard order, transport receipts and file digests. The index files were counted separately from the per-request ledger. The evidence digest for this snapshot is `22ba830e79781c2972d428c8dbfe6e4e23ad4218d3976c2ed347b198ae51515a`.

A linked candidate has media type Images, media usage CC0, an explicit HTTPS high-resolution JPEG resource on ids.si.edu matching its exact media ID, a listed width of at least 192 and height of at least 128, and no unavailable-title marker. URLs are checked syntactically. Their current HTTP status, actual image dimensions, duplicate pixels, image quality and subject visibility are unverified. A centered 3:2 crop retains an estimated fraction of the source area given by the smaller of W/(1.5H) and 1.5H/W. It may cut off a subject.

A contributor group canonicalizes a handful of likely aliases in `catalog.py` without changing source credits. Groups do not prove unique identities. Session counts use contributor and day when available. One undated named row uses an unknown-day bucket. Captures of one animal can recur on different days. One contributor alone accounts for 149 of the 206 named giant pandas. The seven red pandas come from Skip Brown, Mehgan Murphy and Abby Wood. These records are a useful small supplement, with too few disjoint contributors for a broad independent animal benchmark. If a later project acquires media, deduplicate by content and hold out contributors before creating variants.

## Reproduction

The Python 3.11 standard library is sufficient. From this directory, these commands perform only local computation on the stored snapshot.

```text
python -B catalog.py
python -B verify.py
node verify.mjs
```

`verify.py` checks all 276 metadata inputs, their schemas and saved checksums, 15 evidence files and four Python programs. It validates the supplied CC0 status and reconnects every credit and direct URL to its source row. `node verify.mjs` checks the source package alone.

For a separate future audit with a fresh empty research location, `python -B fetch.py --inventory` initializes the text indexes, XML listings and two sample metadata shards. `python -B fetch.py --fetch` completes the defined selection. The priority list sorts SHA-256 of a fixed seed plus unit and shard. The downloader reserves 2 MB of the requested 200 MB ceiling for transport overhead. These acquisition commands are separate from offline verification. Smithsonian refreshes the records periodically, so later snapshots may differ and should retain their own counts and checksums.
