# Context decoder verification

This snapshot uses the 192 × 128 PairPos context model with the original 48 × 32 grid, 2,048 latent codes, 15,800 decoder leaves and nine PLAY settings. One leaf can produce the same patch as another. The count measures decoder decisions, with no claim that every leaf is visually distinct.

The raw font measures 39,007,292 bytes and has SHA-256 `1367c17d39a9042f0043a764d4cae8dc1fedd64a39094d2c94b9709f83ffb59c`. The 4,337,720-byte WOFF2 has SHA-256 `9cd9d1a0df80daaaaaf8a9fde4303b3007de800e57a74848e4dd6fdcad9428f5`. All 17 tables outside `head` were byte-identical. The checksum adjustment and WOFF2 normalization bit were verified separately.

The numerical sampler agreed with HarfBuzz on all nine opening states, covering 13,824 latent codes and 221,184 output pixels. The browser syntax index recognizes 331,650 spellings for 1,728 combinations. The separate shaper audit checked 129 listed variants. The headline grammar count refers to the complete UI parser test.

## Screen measurements

The seam matrix uses seed 0 and PLAY 8 for the robot fishing at sunset. Each row aggregates eight browser viewport and density combinations. The control uses a flat translateZ transform on the same text.

| Windows headless browser | Exact centers | Uniform pixels | Gaps with control | Gaps with lab CSS |
| --- | ---: | ---: | ---: | ---: |
| Chrome 159.0.8154.113 | 196,608 | 2,221,295 | 75,469 | 0 |
| Firefox 162.0.2 | 196,608 | 2,096,690 | 122,960 | 0 |

The additional 1× handset sweep matched all centers on both browsers. The original 375px test exposed fractional rounding at real color boundaries. An integer headline line height eliminated the discrepancy. Chrome also checked the editor and proof at every PLAY value, all 12 preset prompts, seed and prompt editing and the embedded offline editor. Firefox checked the same opening editor and proof at steps 4 and 8 and a changed prompt and seed at 390px and 2× in the offline editor. One disposable Firefox session timed out at WebDriver startup before page load. A fresh session completed the full matrix.

Chrome with page scripts disabled rendered all six gallery entries at PLAY 0, 4 and 8 and the offline script-free proof. On Firefox the proof contains zero scripts and blocks script execution with CSP. Its separate browser diagnostics used WebDriver BiDi.

## Timing

Local headless runs at 1440 × 920, 1×, measured the first usable proof page and 27 step changes. Each step includes two animation frame callbacks. These times depend on the machine, browser and system load. They are separate from the user-facing playback interval.

| Browser | Local ready | Median step | 95th percentile step | Median raw HarfBuzz |
| --- | ---: | ---: | ---: | ---: |
| Chrome | 531.4 ms | 40.1 ms | 52.38 ms | 9.073 ms |
| Firefox | 380 ms | 150 ms | 167 ms | 11.133 ms |

On the separate 192 × 128 local-block prototype, the Firefox raster sweep found median steps of 400 ms at 8 CSS pixels per model pixel and 134 ms at 4. The smaller layer retained exact centers and no uniform gaps, with some extra interpolation on real edges. The current Firefox rule uses that intermediate size for stage widths up to 960 CSS pixels.
