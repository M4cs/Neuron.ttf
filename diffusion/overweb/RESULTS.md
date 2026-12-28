# Overland audit

Measured on 28 December 2026 UTC. The same wording and random characters are used at both resolutions.

| Test | Measurement |
| --- | ---: |
| Accepted grammar strings | 3,675,600 |
| Native selector routes per resolution | 41,472 |
| Canonical UI configurations | 1,296 |
| Original action pairings held out, including all setting and color choices | 432 |
| Independent numerical traces | 86 text lines × 9 stages × 2 fonts |
| Matching latent IDs per font | 1,188,864 |
| Matching native decoded cells across both fonts | 23,777,280 |
| Median HarfBuzz time for 96 × 64 | 5.58 ms |
| Median HarfBuzz time for 192 × 128 | 5.67 ms |
| Editor and editable proof captures | 78 Chrome and 56 Firefox |
| Matching browser centers for editor and editable proof | 2,279,424 |
| Uniform-region samples for editor and editable proof | 25,198,000 |
| Matching browser centers for one-letter proof | 1,769,472 |
| Uniform-region samples for one-letter proof | 3,134,884 |

The guide and picker parser enumerate the full cross product. The 192 selector was checked once for each accepted spelling, rotating structural letters. The two selector fonts separately matched all 1,296 canonical controls × 32 structural characters. These are recognition tests. The 86 full trace inputs exercise every character/action/color row and every setting, the featured examples, aliases, the seed boundary and all 32 structural letters on the opening caption. The full image test does not enumerate every spelling with every seed.

Both fonts have 12,288 output codes, 9,216 conditioning rows, 81 neighborhood classes, 32 draw characters and eight effective quantiles. Their GSUB tables match byte-for-byte. The 96 × 64 TTF contains 29,444,128 bytes and the 192 × 128 TTF contains 29,615,832 bytes. Their web transports contain 2,517,460 and 2,555,092 bytes. Repacking preserves all 17 non-head tables plus the head table outside its checksum and normalization bit. Shape-only timings exclude compression, loading, paint and the device refresh cycle.

The one-letter test keeps the opening sentence and every random pair byte-identical. Against A, letters B through J changed 5,168, 5,338, 5,505, 4,433, 5,895, 5,774, 2,836, 5,484 and 3,299 cells, respectively. K and U changed 4,859 and 5,374. All twelve finished rasters were distinct. This shows control of a finite pose and landscape bank. The measurement is a cell count and does not separate geometry from color.

Chrome 159.0.8154.113 ran the standalone proof and comparison with page JavaScript disabled. Firefox 162.0.2 loaded the same pages with no script elements and a script-blocking policy. No tested center differed from the native shape and no sampled interior gap exceeded four channel levels. The mobile layout test ranged down to 320 CSS pixels. These observations cover the tested versions and display scales.
