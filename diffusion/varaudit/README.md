# Unified high-resolution training audit

Run from `work/press/diffusion/varaudit` after each corpus's `record.json` is sealed. Requires Python 3.10+ and NumPy. Uses one CPU thread, no GPU, read-only memory maps and a small local JSON report per corpus.

```powershell
python -B audit.py strong10
python -B audit.py joint10 joint50
```

The inputs are the 3,456 original train rows from `latent/detail/unibank/split.json` plus each corpus's aligned actor and world under `latent/detail/vardata`. The original and 3,888 selected historical test frames come from `caststudy/out2x` and `scenestudy/out2x`. Source names beginning with `base/` or `test/` use the zero-based historical row ID. Names beginning with `extra/` use the zero-based corpus row, including when the foreground was copied from a legacy train row. The script validates recorded hashes and recomposes all fresh frames with transparent actor label 16. Train-vs-test comparisons cover the fixed historical subset only.

## Findings

| Corpus | Training frames | Distinct full frames | Distinct colored foregrounds | Distinct binary foregrounds | Test rows sharing a mask |
| --- | ---: | ---: | ---: | ---: | ---: |
| strong10 | 10,000 | 10,000 | 9,196 | 9,142 | 3 |
| joint10 | 10,000 | 10,000 | 9,579 | 9,554 | 1 |
| joint50 | 50,000 | 50,000 | 46,849 | 20,549 | 9 |

Every corpus had **zero pairs under 1% changed labels** among its full training frames and between training and the selected test frames. Each 10k run covers 49,995,000 training pairs and 38,880,000 cross-split pairs. The 50k run covers 1,249,975,000 and 194,400,000 respectively. The 50k run retained all 10,000 joint10 frames. It took about 17 seconds here, including input validation. No test foreground matched a training foreground in color and occupancy.

**Shape reuse is substantial.** In joint50 each motorcycle branch has 15,360 colored foregrounds but reaches 2,400 rider design, bike design and pose tuples. These yield 2,395 unique robot masks and 2,396 rabbit masks. The closest distinct masks in each differ by a single pixel. For example, extra/varhare rows 17,498 and 15,918 have 1 mask pixel, 2,954 colored foreground pixels and 14,009 full-frame labels different. Occupancy includes the vehicle or other props. These measurements do not establish independent designs, poses or perceptual novelty.

**Holdouts.** The nine joint50 binary mask matches are historical driving rabbits. In each reported pair the train example uses Velvet and the held-out example uses Snowcap. Foregrounds differ at 1,261–4,480 pixels. These pairs share an outline despite belonging to different design IDs. The nine globally reserved actor, action and setting triples, legacy source train splits, design lists, motorcycle pair restrictions, rider pose codes 0–199 and world design splits all passed. `crossSourceSemanticExposure` reports actions reserved within one legacy source yet available in another. For example, Varcast teaches robots riding, an action withheld for Overland robots. The applicable global exclusion is specifically a robot riding by the pine lake. A source-specific action holdout alone cannot establish globally unseen actions.

## Why the threshold is exhaustive

One percent of 24,576 labels is 245.76. A pair under this threshold differs at most at 245 positions. A fixed permutation assigns every label to one of 256 disjoint 96-position groups. At least 11 groups must match exactly. Equal groups always yield equal 64-bit fingerprints. Sorting each column and enumerating every pair inside each tied run captures all potential matches. A collision can only add a candidate. Every pair sharing 11 or more fingerprints is checked directly against all labels. The self-test covers boundary distances and forced collisions.

`exactNearestDistinctMask` is the closest pair of different binary masks within each source. The script sorts by occupied area, skips pairs whose area gap cannot improve the best distance, then bounds the pixel difference by the sum of absolute occupancy-count differences across disjoint 8×8 tiles. It compares surviving packed masks by XOR and population count. Exact-reuse counts use SHA-256. Only `sampledNearestFrame` uses a sample of up to 128 distinct masks per source. This sample does not affect the exhaustive 1% test.

