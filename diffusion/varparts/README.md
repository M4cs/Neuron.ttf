# Varparts

A CPU experiment in transferring actions across designs. [The comparison](report/transfer.png) alternates source target and symbolic prediction at the same 24 controls used for the earlier neural panel. [Predictions alone](report/generated.png), [the visibility comparison](report/probes.png) and [the eight weakest results](report/worst.png) accompany [the scores](report/metrics.json).

This model reuses labeled pixels from Wondercast training drawings. Its visibility selector was learned from training subsets. It is an offline teacher for possible later distillation. No font was generated here. These results do not establish anything about free latent generation, open-vocabulary inference or a model deployed in an OpenType shaper.

## Experimental boundary

The training bank contains exactly 1,120 left-facing rows from the train split and 280 matching canvas swaps, all with gesture 0 through 6. The training image SHA-256 is `5b8e3f7af419a022d8752b2bac8c1e6b9f40b79727ff9e7f1226d9f1b0edc926`. It matches the neural run in latent/detail/vardata/verbs/plan.json. This experiment additionally uses visible part labels and training landmark annotations. That extra supervision and direct reuse of artwork matter when comparing approaches.

The trainer and predictor import no drawing code. The training extractor requests only named train rows with the approved pose range. It stores anchors, visible parts and colors for each training control. At inference, the query consists of actor, familiar design, action, supported color, gesture and optional canvas. The code learns placements from training landmarks and receives neither target geometry nor target samples. The model fits the same art style and finite design vocabulary as the training set.

The original Wondercast artist and the author of this experiment are the same agent. The source artwork and the earlier neural panel had already been inspected during that work. This is a test of the data boundary in code, rather than a blinded artist-independent experiment. The complementary training groups determine which actions are missing. All 560 forecasts, including both canvases for every painting control, were written and hashed before evaluation loaded the targets. The benchmark selects the same 448 test_action rows as the neural reference. The held design and calibration splits are outside this measurement.

## Inference

1. For every gesture, least squares fits an additive design and action offset on training landmarks. The horizontal and vertical coordinates of wrist and elbow offsets each select their most stable reference. A separate reference minimizes dispersion of prop centers.
2. Actor parts vote in body and face coordinates. Prop donors share action, canvas and gesture and minimize error in predicted grip separation. Hands register at each predicted wrist. Local arm coordinates transfer sleeve pixels between two-segment supports. Apparel similarity is estimated from coat and arm color histograms in shared training actions.
3. Nine candidate appearances and a transparent alternative compete. For a training query, the builder removes that entire actor-action pair from candidate generation. A 571-node classification tree learns which branch should appear in front from 360,000 sampled training pixels. It sees part, color, agreement and appearance statistics. The tree's leaf votes for branches that predict the same color are summed.
4. The output is an unsigned byte mode and a float vote per pixel. The 17 channels in the alternative output represent summed branch votes. They are not calibrated probabilities. A unanimous vote can still be wrong when candidates share an error.

The manually selected part groupings, candidate transformations and allowed controls are assumptions. The geometry offsets, appearance matches, body shapes and visibility choices use empirical training data. A fixed baseline draws the body, face, arms, prop and hands in that order with a majority requirement. The fitted model adds candidates for apparel, arm transport and visibility. Its improvement over fixed voting includes those differences.

## Results

Each group has 56 matched queries. Ink exactness counts color matches on target nontransparent samples. Mask IoU counts overlap of visible silhouettes. The final two columns use target labels to restrict scoring to the prop and character separately.

| Held combination | Earlier neural ink | Fixed ink | Fitted ink | Fitted IoU | Prop exact | Character exact |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Red panda eating | 85.35% | 90.00% | 97.67% | 98.88% | 100.00% | 97.00% |
| Robot pouring | 60.86% | 86.97% | 88.66% | 99.56% | 100.00% | 83.42% |
| Robot painting | 64.12% | 92.32% | 93.96% | 99.76% | 100.00% | 85.89% |
| Fox pouring | 76.15% | 93.78% | 96.81% | 99.98% | 100.00% | 95.60% |
| Toad painting | 90.86% | 91.67% | 97.99% | 99.78% | 100.00% | 95.22% |
| Wizard holding | 87.48% | 85.54% | 92.90% | 97.14% | 88.69% | 94.25% |
| Cat eating | 78.77% | 88.74% | 98.38% | 99.72% | 100.00% | 97.80% |
| Rabbit holding | 95.39% | 84.47% | 97.51% | 98.83% | 100.00% | 96.82% |
| Mean by group | 79.87% | 89.19% | 95.49% | 99.21% | 98.59% | 93.25% |

The earlier scores are the parent run's archived [neural summary](report/neural.json), not a fresh fit. With the eight groups weighted by their number of visible samples, the fitted selector achieves 95.46% ink exactness. It misses 0.43% of target ink and adds 0.30% as excess ink relative to target ink count. In the probe sheet, each row shows target, fixed baseline, fitted prediction, disagreements in red, and predicted ink with vote below 0.95 in yellow.

| Minimum vote | Target ink retained | Exact on retained ink |
| ---: | ---: | ---: |
| 0.90 | 96.63% | 96.89% |
| 0.95 | 95.64% | 97.16% |
| 0.99 | 90.81% | 97.91% |
| 1.00 | 76.86% | 98.07% |

All eight fitted ink scores beat the archived reference. There are meaningful failures. The fixed model trails the neural baseline on wizard and rabbit holding. Robot near-arm color matches only 49.1% when pouring and 45.1% when painting. The beard in wizard holding reaches 78.0%. The weakest full example reaches 81.03% ink exactness. A perfect score on a shared prop means its visible target pixels could be recovered from training channels. This is compatible with extensive reuse of a common prop and carries no implication of novel prop synthesis.

[Additional diagnostics](report/local.json) show all 112 paired painting controls change 2,201 to 2,205 pixels between the wizard portrait and landscape, with no changes outside the labeled canvas or paint. This intervention measures localization for two authored pictures.

## Reproduce

The original environment used Python 3.13.13, NumPy 2.3.4, scikit-learn 1.7.2, Pillow 13.0.0 and Node 22+. Only NumPy is required to query a built CPU package. Use the adjacent Wondercast source and follow its README to build the original out2x dataset before evaluating. From this directory in a clean checkout run the following commands.

```sh
python extract.py
python forecast.py
python check.py --refit --full --bundle
python evaluate.py
python diagnostics.py
```

The bundled selector is the original checkpoint. A fresh fit can replace it in a separate clean copy with `python parts.py`. The source list excludes the large generated training bank, forecasts and local ZIP. The check script compares generated arrays with [recorded hashes](recorded.json). Bitwise reproduction can depend on the bundled Python packages. An existing forecast directory is locked against overwriting. The dryrun script samples training pairs used to develop the selector and has no independent test status.

```python
from varparts import Model
m = Model()
q = dict(actor="robot", design="harbor", action="pouring",
         color="silver", gesture=0, canvas=None)
idx, confidence = m.predict(q)
posterior = m.probabilities(q)
assert idx.shape == confidence.shape == (128, 192)
assert posterior.shape == (128, 192, 17)
```

Use canvas equal to wizard or landscape for painting. Only the seven observed gestures, fourteen familiar designs and their supported colors are in scope. The held prediction benchmark took 20.85 ms per frame on the local CPU, including output storage and fixed voting. This timing excludes bank creation. The archive contains training labels and templates plus the model, with no held examples or drawing code.
