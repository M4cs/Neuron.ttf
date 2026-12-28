# Pixel Art Atlas screening and local training test

**Keep existing high-resolution artwork isolated.** A small screened sprite branch added noun-specific information. Mixing the tiny images into a fixed-size shared patch dictionary reduced accuracy on unseen Cast designs. These measurements come from a small numerical study. No model or source art from this study ships with a font.

## Sources and rights

The [Atlas card](https://huggingface.co/datasets/Angais/pixel-art-atlas-1.4m/blob/bf78f8c8cbafa6d07718111a94d41e2dd79ddaa7/README.md) describes native 16 × 16 synthetic art generated with Krea 2 Turbo and a pixel-art LoRA. Its generator prompts are approximate descriptions. The inherited validation split can repeat training nouns. No artist identifiers or model-training lineage for the LoRA were supplied. The [uploader's CC0 dedication](https://huggingface.co/datasets/Angais/pixel-art-atlas-1.4m/blob/bf78f8c8cbafa6d07718111a94d41e2dd79ddaa7/LICENSE) covers rights the uploader holds. It does not resolve third-party designs, trademarks or model terms. The [Krea agreement](https://www.krea.ai/krea-2-licensing) distinguishes model rights from generated outputs and addresses commercial use of outputs in §2.3, including a revenue threshold. The [acceptable use policy](https://www.krea.ai/acceptable-use-policy) is also referenced. Downstream applicability to this proposed use remains unresolved. Treat these assets as private research material.

Two comparison sources had a terms-only check. No images or model files came from them.

- The [PixelGPT card](https://huggingface.co/datasets/unstonio/pixelgpt-24x24-20k) and [citation](https://huggingface.co/datasets/unstonio/pixelgpt-24x24-20k/blob/011632ac9e14b04cb667d4509fe81edfbda227c5/CITATION.cff) describe CC BY 4.0. The linked [license file](https://huggingface.co/datasets/unstonio/pixelgpt-24x24-20k/blob/011632ac9e14b04cb667d4509fe81edfbda227c5/LICENSE.txt) is an unfinished template that says no license has been chosen. Exclude pending clarification.
- The [PixelSprite v3 notice](https://huggingface.co/datasets/ihor-umanets/pixelsprite-dataset-v3/blob/55aa25a60bea56ae3248a54df517b42b9eb6c213/NOTICE.txt) describes CC BY-NC 4.0 and additional noncommercial [Qwen terms](https://huggingface.co/datasets/ihor-umanets/pixelsprite-dataset-v3/blob/55aa25a60bea56ae3248a54df517b42b9eb6c213/LICENSE_QWEN.txt) for restyled derivatives. Its sources overlap Atlas. Exclude from this test and any commercial pool.

## Sampling and screening

The [official manifest](https://huggingface.co/api/datasets/Angais/pixel-art-atlas-1.4m/revision/bf78f8c8cbafa6d07718111a94d41e2dd79ddaa7?blobs=true) contains 15 training Parquet shards and one validation shard. A seeded random row group per shard yielded 30,550 training examples and 2,048 validation examples. The stratum is a shard. This is a cluster sample with validation deliberately oversampled, so it cannot establish population accuracy or rarity. One bounded metadata range and one contiguous compressed group per shard totaled 11,105,738 bytes. The full shards and archive were never materialized. The exact ranges, upstream object IDs and independent range digests are in `sample-manifest.json`.

All 32,598 images decoded as 16 × 16 RGBA with binary transparency and nonempty foreground. Training sprites filled 60.8% of cells on average. The 6,120 observed training subjects had a median of 5 examples, with 257 singletons and 207 subjects with at least 10. Only 19 sampled validation rows had a subject missing from sampled training.

The sample contained no exact RGBA duplicates, including after visible-color normalization and horizontal reflection. It had 2,096 repeated alpha masks up to reflection. Of 88,093 within-noun pairs, 68 met a strict near-duplicate test and 8 of those crossed the provided train/validation split. The test requires at least 90% mask IoU and RGB mean absolute error at most 20 over the foreground union in one orientation. A missing foreground pixel costs 255. This excludes translations and cross-noun approximate matches. Distinct drawings from a single image generator do not establish independent artist generalization.

A single model reviewer first guessed the depicted objects in a caption-hidden sample of six images per group. Of 96 guesses, 53 matched the broad object, 19 matched only a related family or shape and 24 were unclear or different. These are subjective recognition judgments. A missed guess can reflect ambiguity at this size. This does not establish the accuracy of fine attributes. An apparent empty star was filled. Of three images with the exact subject “toad”, two depicted a recognizable mushroom-capped game character. Neither passed the screen. A keyword search missed both and returned seven generic sound-themed objects. Automatic filtering alone was insufficient.

The separate positive list started with 126 visually reviewed examples across 18 exact subjects. It retained 102 examples across 16 generic nouns. Every within-noun pair has mask IoU below 95% in both orientations. The source's validation sprites were reserved for testing. Where unavailable, the final retained training-source row became the test example before any fitting. There are 86 training sprites and one test sprite per noun. Only the generic noun is used. Five Cast actor names overlap. The other eleven subjects are new to this experiment's six-actor conditioning vocabulary. Some are props visible in the source artwork. All accepted and rejected images stay local.

## Three-seed numerical test

Sample 120 original 192 × 128 Cast training scenes and 120 held designs, four per seen actor/action pair. A held design never appears in training. Train a 256-code, 4 × 4 categorical patch dictionary with color-sensitive Hamming cost. Cast contributes full scenes and separate transparent foreground examples. Map Atlas colors to the Cast palette and retain an additional transparent state. Vary the total loss weight assigned to Atlas. The isolated case freezes the existing 256 codes and learns an additional 128 for tiny sprites. No test images contribute to the codebooks, weights or mode predictions.

| Training | High-res agreement | High-res edge F1 | Held sprite visible ink | Held sprite mask IoU |
|---|---:|---:|---:|---:|
| Cast alone | 89.19% | 0.663 | 60.03% | 90.41% |
| Shared, 10% Atlas | 88.31% | 0.648 | 61.54% | 94.38% |
| Shared, 50% Atlas | 84.95% | 0.593 | 60.57% | 95.93% |
| Frozen Cast plus 128 sprite codes | 89.19% | 0.663 | 55.20% | 95.27% |

This first table measures reconstruction with a target-side encoder. It is a compression test. High-res numbers are for a deliberately smaller matched dictionary, separate from the production model. The isolated case preserves high-res outputs by construction and increases model capacity.

A second experiment fits categorical probabilities over a 4 × 4 latent grid. Each site uses the training examples for a noun plus two pseudo-observations drawn from the pooled training distribution. Compare mode outputs with the eleven held images of new nouns. The pooled control sees exactly the same sprites. It has no noun conditioning. All three seeds use the same held designs.

| Tiny model | Mask IoU | Exact visible ink | Edge F1 | Pixel loss, nats |
|---|---:|---:|---:|---:|
| Pooled sprites, frozen Cast dictionary | 68.25% | 28.08% | 0.296 | 1.741 |
| Noun priors, frozen Cast dictionary | 79.52% | 35.90% | 0.335 | 1.701 |
| Noun priors, shared 10% | 81.69% | 37.74% | 0.387 | 1.655 |
| Noun priors, shared 50% | 82.78% | 38.50% | 0.453 | 1.620 |
| Pooled sprites, separate 128 codes | 66.86% | 28.21% | 0.323 | 1.798 |
| Noun priors, separate 128 codes | 82.12% | 37.85% | 0.458 | 1.714 |

The independent branch produced eleven distinct modes for eleven novel labels. The highest training-image agreement was 83.6% including transparent cells, with no exact matches. The loss evaluates the predicted palette probabilities at each held pixel with 2% uniform smoothing. The noun-conditioned loss beat all 10,000 random label permutations for each dictionary seed. This is a small few-shot experiment in a restricted representation. Single-test-per-label estimates are unstable. Neither open vocabulary, relational composition, high-resolution detail transfer nor native font inference was demonstrated here.

## Reproduce privately

The source list in `include.txt` contains only scripts, checksums, row indices, reviewer annotations and numerical results. It excludes all images, raw captions, generated samples, palettes learned from external data and trained weights. `raw/` and `out/` are private scratch directories. No images are sent to an outside service.

Use Python 3.11+ with NumPy, requests, zstandard and Pillow. Browser review also needs Playwright and installed Chrome. The first three commands make bounded direct HTTPS reads of official metadata, license text and sampled ranges. Later commands work offline. The corpus comparison uses the existing `../caststudy/out2x` files and pins their digests.

```sh
python -B inspect_source.py
python -B terms.py
python -B ranges.py
python -B decode.py
python -B audit.py
python -B screens.py --audit
python -B review.py
python -B select_rows.py
python -B screens.py
python -B experiments.py
python -B controls.py
```

The local vetted tensor `out/screened.u8` has shape [102,16,16,4] in unsigned RGBA order. Read `out/screened.jsonl` in parallel and use only `split=train` for fitting. `selected.json` pins both hashes. The associated local `out/screened.png` uses only original PNGs in script-disabled Chrome. All 26,112 pixel centers were checked against the input colors with a fixed background for transparent cells. No sprite, local screenshot or model output belongs in the source list.
