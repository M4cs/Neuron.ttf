# Compact photographic compiler

The private compiler builds one ordinary OpenType font. All prompt parsing, sampling of the scene and subject, assignment of latent priors, 16 local sampling rounds, and color decoding still happen in native shaping. Python and Node run offline. Only the real 70-class canonical study below contains the measured subject fits under their own labels. The larger runs measure capacity with repeated fields and deliberately mismatched labels. They provide no evidence for recognition or broader generalization.

## Integration

Use `wide_compact.compile_compact(out)` after producing the same source directory as the Wide compiler, including `wide-plan.json`. Use a fresh directory. The compiler accepts the binary six-region grammar with `ring.pack = 4`, `ring.S = 6`, `ring.V = 2`, `ring.byScene`, `ring.wings`, and no tiled basis. It accepts an entirely new class registry or preserved Harbor rows.

Each of the 33 subject distributions contains 32 absolute style indices. The first distribution is the default. The remaining distributions correspond to the cue order in `ring.atmospheres`. The center quantile is the original third vertex draw. Every emitted node stays within its style. The input binary files remain little-endian unsigned 16-bit words. Keep all four pair rows per style in `clusters.u16` even when the compiler will omit two.

Set `ring.M` to 1–64. Each `ring.background` row maps 32 independent noise symbols to scene indices in the range from 0 to M−1. There is one row for the default and one per cue. More than 32 scenes requires multiple distributions if all should be accessible. Each of the M fields in `world.u16` contains 64 × 96 prior indices below R. In the foreground each latent site can instead contain the sentinel R. These sites receive the sampled world's prior at the same position. This happens before the same shared denoising process. Transparency controls are part of the fitted foreground field. The compiler does not learn object masks or interactions.

### What changes the model

* The compiler shares exact repeated subject and cue distributions. When more than 4,608 distinct requests remain, it splits the noise alphabet into banks.
* Each pair of local states has four possible ordered combinations. For both center outcomes, the compiler checks every wing quantile and every same-endpoint bridge quantile. A style can use two diagonal rows only when each of those decisions returns its own center. Other styles keep all four rows. This proof applies to every possible input tape.
* Larger spatial tables use two address alphabets. One bank bit travels alongside the independent scene ID. Both banks share the same typed substitution children. Each bank boundary falls between complete styles.
* When every style passes the agreement proof, `ring.compactFlat = true` permits broadcasting the one sampled state to all sites. This is automatic above 2,304 styles when all styles agree. It preserves the draw position, distribution and outcomes. For this model the six regional draws have no independent visual effect beyond their shared center.
* The separate optional `stabilize(ring, agreement=31, start=608)` **changes model probabilities**. It clips a wing tail of at most 1/32 only when both centers, both wings, and all like-endpoint bridges meet the threshold or lock requirements. Use `start=0` for an entirely new registry. The default threshold of 32 preserves every probability. Apply this before hashing or writing the prior and record the returned report. No call is needed for a model that was already trained with locked wings. With exactly 31/32 agreement on each independently drawn wing, at least one wing would have differed on 63/1024 of tapes. The change can reduce splicing of unrelated subjects and also removes a source of variation. This study made no perceptual claim about that tradeoff.

The earlier 96-subject guard was a compiler policy. The 1,172-style budget followed from four spatial decisions per style and roughly 600 other lookups under the writer's 5,300 guard. Actual limits also depend on the cue distributions, number of mixed styles, available glyph IDs, and lookup offsets. The unchanged font writer continues to enforce its bounds.

## Reproduction

From `diffusion/varphoto`, use the project Python dependencies including NumPy, SciPy, uharfbuzz, Pillow, Playwright, local Chrome, and Node with module hooks. Set `PYTHONPATH` to the project packages directory when necessary. This requires the private source fits `broad/native-test/all-canonical-fit` and parent Harbor. Keep each output name fresh. No network or GPU is needed.

```powershell
$env:NEURON_PHOTO_PROFILE = 'lumen'
$env:OPENBLAS_NUM_THREADS = 2
$env:OMP_NUM_THREADS = 2
& ./PhotoStorage.ps1 -PlannedGiB 3
python -B -X utf8 -u wide_compact.py candidate --source all-canonical-fit --agreement 31 --test deep
python -B -X utf8 -u wide_compact.py control --classes 70 --slots 8 --agreement 32
python -B -X utf8 -u wide_compact.py matched --classes 70 --slots 8 --agreement 31
python -B -X utf8 -u wide_compact.py twohundred --classes 200 --slots 8 --agreement 31 --test standard
python -B -X utf8 -u wide_compact_world.py separate --subjects 144 --slots 16 --worlds 64 --depth all
python -B -X utf8 -u wide_compact_world.py tied --subjects 200 --slots 14 --worlds 64 --dense --depth all
python -B -X utf8 -u wide_compact_browser.py tied
```

The scripts place private results under `broad/compact-study` on the research drive. The scene harness exercises each requested quantile through native text, then verifies sampled tokens via the trace TTF and exact final colors and positions via the main TTF. The browser harness uses one visible line, scripts disabled, a local font file, no network requests and software rendering in headless Chrome. Screenshots at stages 0, 8 and 16 must agree pixel for pixel with numerical inference. These are desktop checks.

## Observations on 2026-12-28

| Study | Styles | Stored rows | Bytes | Glyphs | Lookups | Native stages | Chrome frames |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Real 19 inherited plus 51 single-slot additions, threshold 31 | 659 | 2,534 | 47,118,312 | 36,664 | 3,134 | 559 | — |
| Matched 70-class fixture, threshold 32 | 1,016 | 4,064 | 66,820,360 | 43,243 | 4,664 | 28 | — |
| Same 70-class fixture, threshold 31 | 1,016 | 3,248 | 56,548,740 | 41,611 | 3,848 | 28 | — |
| 19 inherited plus 181 × 8, one world | 2,056 | 5,328 | 84,031,456 | 55,918 | 4,985 | 515 | 18 |
| New registry fixture 144 × 16, 64 worlds | 2,304 | 4,608 | 75,808,580 | 54,414 | 5,273 | 136 | 21 |
| New registry fixture 200 × 14, 64 worlds, 6,600 distinct cue tables | 2,800 | 5,600 | 86,043,764 | 47,748 | 3,917 | 136 | 21 |

The real canonical run matched all 323 saved Harbor frames across 19 subjects and 17 stages, plus 236 native checks of the additional classes and language forms. The median final-font shaping time was 79.70 ms. The TTF had SHA-256 `fe59bfa546e14bcb583905191873fa719445850b69a65f6e1489f6ec1ac89d6a`.

The two 70-class stress runs share the same fields. Their 10,271,620-byte difference includes the effect of clipping wing tails. On the large dense fixture the median final-font shaping time was 92.65 ms in the 136-stage test, with concurrent CPU work. Timings are machine-dependent. The last TTF had SHA-256 `9aefef3066aac463f076f8b58f7befa3eb0e194de0a9abd7c4d6b3184b8cee99`. All images in that fixture are deliberate test data.

Two failed experiments identified a correctness hazard. Sharing the second address range with decoded symbols made later posterior substitutions modify already sampled positions. Stage 1 matched, then the trace lost tokens at stage 2. Reusing the old left and right temporary ranges without skipping the first 64 bridge inputs caused a typed-table collision. The current graph code reserves those 64 IDs. The broadcast path allocates a separate second address range. World substitution can use the output symbol range only as a private temporary address space that is fully consumed before sampling.
