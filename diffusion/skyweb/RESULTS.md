# Sky browser and shaping audit

Measured locally on 2026-12-28 UTC. All scripts, evidence and sources live in separate packages. The portable archives contain only local pages, licenses, one unmodified TTF and these results.

| Check | Sky | Sky V |
| --- | ---: | ---: |
| Original font in bytes | 22,775,692 | 23,550,460 |
| Webfont in bytes | 1,628,956 | 1,319,980 |
| Reference lines | 104 | 104 |
| Parent symbols verified | 359,424 | 359,424 |
| Child symbols verified | 1,437,696 | 1,437,696 |
| Decoded native cells verified | 43,450,368 | 43,450,368 |
| HarfBuzz median per shape | 7.35 ms | 8.06 ms |
| HarfBuzz p95 per shape | 12.77 ms | 13.57 ms |
| Changed cells for layout A to B | 4,959 | 9,281 |
| Changed cells for coarse seed 0 to 42 | 6,012 | 3,664 |
| Changed cells for fine seed 0 to 42 | 394 | 513 |
| Preview versus final on starting line | 311 | 404 |

Each test exercised all 17 PLAY positions. The 96 canonical captions used seeds 0–7 in order. Eight extra probes varied one stream or used extreme seed values. HarfBuzz 15.0.0 timings measure shaping only and exclude font loading and screen paint. Every webfont table matched its source except the normalized flag and checksum in the head table.

The comparison rows hold two inputs fixed at zero with “flying by the cherry pond at sunset.” The fine seed changed zero pixels through frame 8 in both checkpoints. This single example measures sensitivity and does not establish visual quality or coverage of unseen concepts.

Chrome 159.0.8154.113 captured 59 frames and Firefox 162.0.2 captured 45 per model. Combined, 5,111,808 sampled cell centers matched the original font exactly. No visible seams were detected in 64,711,937 samples from uniform 3 × 3 neighborhoods. The uniform-sample count may vary with randomly shuffled inputs. Each engine exercised all 17 stages in the interactive editor and proof. Chrome disabled JavaScript in the proof browser. Firefox used zero page scripts plus the page’s script-blocking policy. Both editors also ran directly from disk.

An initial mobile check found color mismatches near edges despite no holes in flat areas. Rounding the heading line height to whole CSS pixels aligned the image origin. Repeating the checks with the corrected CSS gave exact center colors on these devices. The checks do not establish support in other browsers, operating systems or arbitrary zoom levels.
