# Latent patch decoder, shaper capacity and browser checks

This lab isolates the final projection of the learned VQ codebook. It measures how costly it is to decode **already supplied spatial codes** inside a font. A model must still predict the codes. These runs say nothing about how good the predictor is, whether it understands a prompt, or what diffusion contributes.

## Recommended implementation

Copy `layers.mjs` alongside `latent/decoder.mjs`. It imports `../../glyph/binary.mjs`, `../engine/layout.mjs` and `../engine/address.mjs`. Its input is the existing `make()` context, and it replaces the final projection function. It leaves any earlier sampling and PLAY programs intact. The compiler should arrange for exactly one contiguous learned symbol per patch in row-major order followed by the ordinary end glyph.

```js
import {layers} from './layers.mjs'
const {gpos,info} = layers(c)
```

Readback uses `[info.xs[tileX], info.ys[tileY], info.symbols[code]]` per tile and the terminating `info.end`. The third glyph has its actual GPOS offset in design units, `(tileX*B*f.scale, -tileY*B*f.scale)`. All three glyphs have zero advance. No full image is in the font.

The implementation groups each learned local row by palette address. A color layer references a reusable mask of the cells with that color. Masks are independent of color, patch location and scene. For example, all top-left-only cells use a single outline across the entire dictionary. Adjacent cells merge only when their color is identical. There is no extra lossy quantization. The 1,024 × 4 × 4 learned table uses 3,372 COLR layers and 1,277 masks. GSUB expands each token to three glyphs and counts columns and rows. Two GPOS passes choose the displacement of the code glyph from the two counters.

Assumptions: the decoder receives a standalone, named, contiguous symbol alphabet that can be painted, an empty image list, whole blocks and row-major inputs. If an earlier phase reuses these symbols, ensure none escape at display time. For 16-bit palette addresses supply `c.decoder` or `{book}` as Uint16Array, one palette index per cell. Inputs are already the learned code addresses. All contours are squares or rectangular runs. If mask count, COLR layer count, or glyph capacity exceeds budget, use `compact.mjs`, which emits `[tileX,tileY,ink×B²]` and moves each pigment independently. It requires `2+B² ≤ 64`. A color-dependent local decoder or stochastic per-cell output could also require that more flexible path.

## Shaping results

Tests used actual TTFs and HarfBuzz 15.0.0 via uharfbuzz, one cold call followed by seven timed warm shapes, timing only `hb.shape`. The figures are medians on one shared machine, rounded in milliseconds. At 96 × 64 the input is from a real VQ corpus. Larger canvases tile distinct actual 96 × 64 latent grids. They exercise scaling without claiming improved reconstruction quality. The triple path uses the original `[x,ink,y]` per pixel. Every cell, the complete address sequence and every advance were checked. The layer test independently reconstructs all learned dictionary rows from the actual COLR, CPAL and glyf contours. A screenshot match can miss a code that never appeared in the selected scene, which is why this matters.

| K × B² | Canvas | Triple ms | Compact ms | Layers ms | Layers TTF bytes | Layers glyphs |
|---|---|---:|---:|---:|---:|---:|
| 512 × 2² | 96 × 64 | 4.440 | 1.344 | 1.236 | 46,276 | 675 |
| 512 × 2² | 384 × 256 | 243.31 | 26.88 | 19.59 | 75,756 | 915 |
| 512 × 2² | 768 × 512 | 2,206.33 | 139.17 | 86.08 | 115,052 | 1,235 |
| 1,024 × 4² | 96 × 64 | 1.972 | 0.609 | 0.175 | 148,496 | 2,409 |
| 1,024 × 4² | 384 × 256 | 44.76 | 11.92 | 3.86 | 163,240 | 2,529 |
| 1,024 × 4² | 768 × 512 | 277.25 | 61.36 | 14.38 | 182,888 | 2,689 |
| 1,024 × 4² | 1,152 × 768 | 888.94 | 126.09 | 29.84 | 202,544 | 2,849 |
| 2,048 × 4² | 96 × 64 | 2.934 | 0.952 | 0.327 | 262,108 | 4,150 |
| 2,048 × 4² | 384 × 256 | 73.85 | 13.11 | 4.76 | 276,852 | 4,270 |
| 2,048 × 4² | 768 × 512 | 428.34 | 62.04 | 22.19 | 296,500 | 4,430 |

The smaller 2 × 2 blocks generate four times as many tokens at fixed resolution. K alone is a poor proxy for cost. At K = 1,024, 96 × 64, raw TTF sizes are 149,528 bytes for triple, 80,340 for compact and 148,496 for layers. The number of output glyphs falls from 18,433 to 6,913 to 1,153. At 1,152 × 768 the literal input has 110,593 ASCII characters including the separator. Corresponding output counts are 2,654,209, 995,329 and 165,889. These are the largest tested values, not hard ceilings.

## Browser evidence

Chrome 159.0.8154.113, isolated headless profile, ordinary file-backed HTML, no external requests, JavaScript disabled. Every screenshot was sampled at the center of every 3 × 3 pixel cell and compared against the learned palette and reference decoder. Each layout uses one literal text string in a single preformatted element. No canvas, scripted rasterization, or shadow DOM. The 512 and 2,048 dictionaries both passed at 96 × 64 and 384 × 256. The 1,024 layer variant passed all 884,736 cells at 1,152 × 768. The 1,024 compact variant passed all 393,216 cells at 768 × 512.

The paired test at 384 × 256 used all three projections on the same learned input, rotating the order over three rounds. All **884,736 cell centers** matched. The table separates median page load from subsequent screenshot wait. A screenshot wait includes paint, scheduling, capture and PNG encoding. It does not measure frame rate.

| Variant | Median load ms | Screenshot waits ms | Median screenshot ms |
|---|---:|---|---:|
| Triple | 35.7 | 6,384.1 / 6,042.8 / 5,794.9 | 6,042.8 |
| Compact | 39.5 | 6,558.7 / 6,060.0 / 5,656.4 | 6,060.0 |
| Layers | 40.3 | 286.9 / 260.4 / 309.2 | 286.9 |

This is about a 21-fold local reduction in screenshot wait from grouping local cells into colored masks. Repeated browser timings are noisy. Full sampling plus display, other browsers and interactive frame changes require separate checks. The crossover also depends on the number of unique colors in each learned patch.

Raw samples live in `scale/results.json`, `scale/layers.json`, `variants/results.json`, `comparison.json`, `scale/chrome.json` and `scale/chrome-layers.json`. Tests write the actual HTML and screenshots beside each font.


## Capacity and negative controls

- HarfBuzz uses configurable limits. On 15.0.0, the normal requested capacity threshold is the greater of 65,536 and 256 times input length. Its operation budget is the greater of 65,536 and 4,096 times input length. These are distinct controls. An allocation can have extra usable space because the backing buffer grows in chunks. All sampled fanouts through 256× passed. Above that, success depended on lengths. A 512× test passed for 184 input letters but the binding raised MemoryError for 185. Avoid designing around allocator slack. [HarfBuzz limits](https://github.com/harfbuzz/harfbuzz/blob/15.0.0/src/hb-limits.hh) and [buffer implementation](https://github.com/harfbuzz/harfbuzz/blob/15.0.0/src/hb-buffer.cc).
- Chaining 64 contextual wrappers around a single substitution succeeded. A 65th failed to reach the terminal substitution. This is distinct from the number of glyphs in an input context, also 64 by default in this version. Sequential passes are a separate dimension. Real fonts with 6,554 independent one-subtable lookups executed all 6,554. The simple 1,024-letter stream took about 143 ms in the recorded run. Production `Layout.add` caps at 5,300 for safety. Test-only code bypasses that local writer policy. With one eight-byte header per lookup and two bytes per offset, the last header starts at `2 + 2N + 8(N−1)` relative to LookupList. This is 65,534 at 6,554 and too wide at 6,555. Multipart headers lower the practical count. Reused lookup addresses and other encodings can change this arithmetic. [OpenType Layout](https://learn.microsoft.com/en-us/typography/opentype/spec/chapter2).
- The writer reserves room by limiting glyph count to 65,534. A 96 × 64 compact decoder with 64,401 pigments fit exactly and passed both HB and Chrome. One more failed during compilation. [TrueType maxp](https://learn.microsoft.com/en-us/typography/opentype/spec/maxp) uses a 16-bit count including .notdef. This lab did not change that writer. Original broad-coverage GPOS at 8,000 pigments applied both positioning passes. By 8,192 both disappeared in this test despite valid GSUB output. Representing the alphabet as 256-color pages restored positioning through 64,401. This is consistent with a table-size-dependent sanitizer workload, but that causal mechanism was not isolated. [HarfBuzz sanitization](https://github.com/harfbuzz/harfbuzz/blob/15.0.0/src/hb-sanitize.hh).
- The [COLR v0](https://learn.microsoft.com/en-us/typography/opentype/spec/colr) and [CPAL](https://learn.microsoft.com/en-us/typography/opentype/spec/cpal) count fields admit 65,535 layer records and 65,535 palette entries. `0xffff` is reserved for foreground. The synthetic `rainbow/full.ttf` has 4,096 rows of 16 cells, all 65,535 distinct opaque RGB colors and exactly 65,535 layers. The first two cells share a mask. Every palette address occurs. The 256 × 256 image passed 65,536/65,536 cells in Chrome and HB. One legitimate color equals the magenta page background, so the diagnostic `blank` count is one while the mismatch count is zero. TTF length 772,824 bytes, 4,309 glyphs. This is a capacity stress test. The real learned models use 32 colors. Separately, `banked/layers-96-1024-p65535.ttf` places those 32 actual learned colors at the end of a full CPAL, and also passed Chrome and HB. Ordinary CPAL entries carry 8-bit RGBA channels. “16-bit” refers to palette addresses.
- These tests do not establish a universal byte limit for web fonts or a ceiling on resolution. For example, lookups on a dependency path, total lookups in a table, generated glyph count, number of distinct outlines, and raster work can dominate in different regimes. Browser and shaper versions should always accompany timing claims.

## How this fits the paper

The local `Neuron-paper/Neuron.ttf.html` reports a sampler over a learned conditional field. Its evidence for numeric fidelity and its limited claim about perceptual benefit are appropriately distinct. In particular its 0.16844 versus 0.16556 validation cross-entropy result concerns the whole residual branch. It cannot establish how much visible structure came from neighboring values alone. Keep the proposed no-neighbor ablation and held-out relationship checks. A latent decoder changes the final projection. Separate the quality ceiling of decoding a true code grid from the loss due to predicted codes, then compare a code prior, a no-neighbor reverse model and a full reverse model under the same split. Compare ordinary draws and deterministic output at fixed tape, palette and geometry. The older paper's Max 4,524 reported lookups belong to one named snapshot. The numbers above concern isolated probes, with no implicit extension to that snapshot.

[ShaperNet's author description](https://github.com/alesha-pro/weird-silicon/blob/main/06-shaper-net/README.md) reports a trained discrete recurrent sentiment model represented within a font. It is a useful precedent for compiling learned finite-state tables and context. Its accuracy and runtime were not independently checked here. No code or assets from that repository are used.

## Reproduce

Run from `work/press/diffusion/shapebench` with the project dependencies available. These include Node, Python, NumPy, FontTools, uharfbuzz, Pillow, Playwright and installed Chrome. The lab reads `../latent/{decoder.mjs,b4k1024,b4k2048,b2k512}`, `../type.mjs` and the existing compiler modules. It uses the trained `codec.json`, `decoder.u8` and `codes.u16` from each directory.

```powershell
$env:PYTHONPATH=(Resolve-Path ../../../packages).Path
node limits.mjs
python -X utf8 limits.py
node build.mjs 96,144,192,288,384,576,768,1152 compact,triple,layers
python -X utf8 scale.py --match 'compact-*-1024.json' --result compact-only.json -n 7
python -X utf8 scale.py --match 'triple-*-1024.json' --result triple-only.json -n 7
python -X utf8 scale.py --match 'layers-*-1024.json' --result layers.json -n 7
node build.mjs 96,192,384,768 layers,compact,triple 0 ../latent/b2k512 variants
node build.mjs 96,192,384,768 layers,compact,triple 0 ../latent/b4k2048 variants
python -X utf8 scale.py --dir variants --match '*-*-*.json' -n 7
node build.mjs 96 compact 8192,16384,32768,49152,60000,64401 ../latent/b4k1024 banked
node build.mjs 96 layers 65535 ../latent/b4k1024 banked
python -X utf8 scale.py --dir banked --match '*-p*.json' -n 5
node rainbow.mjs
python -X utf8 scale.py --dir rainbow --match full.json
python -X utf8 chrome.py 'rainbow/full.json' 'banked/layers-96-1024-p65535.json' 'variants/layers-96-*.json' 'variants/layers-384-*.json' 'scale/layers-384-1024.json' 'scale/compact-384-1024.json' 'scale/triple-384-1024.json' 'scale/compact-384-1024.json' 'scale/triple-384-1024.json' 'scale/layers-384-1024.json' 'scale/triple-384-1024.json' 'scale/layers-384-1024.json' 'scale/compact-384-1024.json' --out comparison.json
```

For the early single-range negative control, call `compact(c,{bank:65535})` in a local copy of the build script and write the stress sizes to `palettes/`. `palette.py` records whether GPOS applied. The recommended implementation defaults to 256-entry pages for large palettes.
