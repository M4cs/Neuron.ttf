# Release checks

All three sizes use the same prompt controls and position rules. Their weights, grid sizes and noise lengths differ. See [release hashes](results/fonts.json).

| Edition | Complete TTF bytes | Hosted WOFF2 bytes | Tested cells in 58 renders | Tested cells in one complete strip |
| --- | ---: | ---: | ---: | ---: |
| XL | 51,782,880 | 10,507,320 | 200,448 | 58,752 |
| Ultra | 69,447,104 | 16,781,028 | 356,352 | 104,448 |
| Max | 118,341,608 | 32,764,648 | 801,792 | 235,008 |

The numerical tests compared glyph output with an independent implementation. The full strip for “a bird dreaming of a blue toad driving a red car” matched all 17 direct axis values, including the starting noise. The independent archive audit recovered all 19,660,800 cumulative probability bytes in each edition. The three compact parser fonts agreed on 288 prompts. Nine semantic checks also assert the subject order, layout and setting. Agreement alone does not establish that a prompt was understood correctly.

## Speckle metric

In the mixed object and scene evaluation, the annealed sampler reduced mean isolated errors in stable regions. The baseline and selected sampler share the same training data and noise seeds.

| Edition | Baseline | Annealed |
| --- | ---: | ---: |
| [XL](diffusion/multiscale/validation-xl.json) | 3.611 | 0 |
| [Ultra](diffusion/multiscale/validation-hd.json) | 6.68 | 0.021 |
| [Max](diffusion/multiscale/validation-max.json) | 13.396 | 0.021 |

The metric counts an incorrect center only where the target and its neighbors have consistent labels and at least three adjacent samples are correct. Higher resolutions have more sites, so compare samplers within a row. A zero can coexist with artifacts at contours, incorrect placement and near-identical outputs for different seeds. See [the evaluation script](diffusion/multiscale/measure.py) and [training split](TRAINING.md). Older results in the results directory concern earlier editions.
