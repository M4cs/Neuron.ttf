# One structural letter versus random draws

Run `python probes/oneletter.py` from the sibling Overland lab after its build. This diagnostic never writes to the frozen editor, release, or latent project. It saves all 1,800 input lines in `oneletter/inputs.jsonl.gz` and their frozen design in `design.json` before loading either model. Repeated runs require byte-identical inputs. The two unmodified fonts shape all text at PLAY 8. The 192 × 128 frames also match the numerical sampler.

The twelve featured captions include both seen and source-art-held action pairings. Each gets seed 0 through 29 under five treatments. **Routing** changes only the first structural letter. **Noise** changes only the remaining 3,072 digits. **Timing** and **draw** replace just their respective half of that noise suffix. **Combined** is the ordinary editor seed. The original image for every comparison is the same caption at seed zero.

For each treatment, the table reports medians. Pose-only and matched noise have nine alternatives per caption. Backdrop-only has the two alternate worlds with pose 0. The remaining rows use all 29 nonzero inputs.

| Treatment at 192 × 128 | Comparisons | Changed colors | Changed patches | Boundary loss | Beyond 2 px |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pose B–J | 108 | 19.15% | 29.56% | 15.18% | 0.70% |
| Noise seeds 1–9 | 108 | 6.49% | 7.29% | 10.60% | 0.54% |
| Backdrop K or U | 24 | 23.17% | 42.06% | 23.59% | 5.53% |
| All alternate routes | 348 | 35.05% | 57.42% | 34.25% | 4.80% |
| Noise only | 348 | 6.42% | 7.29% | 10.48% | 0.52% |
| Timing only | 348 | 2.49% | 1.56% | 4.23% | 0.13% |
| Draw only | 348 | 5.99% | 6.77% | 9.69% | 0.50% |
| Ordinary seeds | 348 | 35.78% | 57.81% | 35.96% | 4.98% |

A changed patch has at least sixteen changed color indexes in a non-overlapping 8 × 8 block. A boundary site differs in color from its right or lower neighbor. Boundary loss is one minus exact-site F1 between edge masks. The last column counts edge sites without a corresponding site in the other mask within Chebyshev radius two, summed symmetrically. A consistent palette permutation alone leaves both edge measures unchanged. They still respond to texture, appearance and contrast and do not isolate anatomical motion.

The per-caption medians of changed colors are always higher for B–J than the matched nine noise alternatives. Even pure noise produced ten different pixel arrays on all twelve prompts. Counting distinct arrays alone therefore overstates structural variety. At low resolution the corresponding median changed-color percentages are 19.10% and 6.55%. The study uses a selected panel, with several prompts sharing actors. The measurements are descriptive.
