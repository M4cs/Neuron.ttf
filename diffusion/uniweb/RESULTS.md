# Unified browser and native checks

Frozen 28 December 2026 UTC. The opening caption is “a purple rabbit riding a motorbike through the mountains at sunset” with seed zero. The eight held-out panels share the complete random tape.

| Program | 96 × 64 | 192 × 128 |
| --- | ---: | ---: |
| TTF bytes | 27,109,272 | 27,285,952 |
| WOFF2 bytes | 4,023,520 | 4,067,212 |
| Native hidden sites | 1,536 | 1,536 |
| Matching states across 250 runs and 9 stages | 3,456,000 | 3,456,000 |
| Median HarfBuzz shape time under mixed CPU load | 8.51 ms | 8.55 ms |

The 192 × 128 SHA-256 is `a26a4e2e14fcd364f3b882c872a000aa7214cc2bde3c68a5f76e720c9bd8ee45`. The 96 × 64 SHA-256 is `789fe140221e863743eb4ae6fc7ad64737f4f82711b560d59d409a4d8136bd0d`. Both GSUB tables are byte-identical at `d6493b053e7b8349d19ae771c29ec7302bc0ab96486f65ae689047df8de4ce5d`.

## Grammar and execution

- 184 character, color and action entries including seven scenery controls, each usable at 52 placements. This produces 9,568 combinations, including 286 variants of held-out semantic triples. The finite grammar accepts 17,503,200 spellings under the four article options. These counts describe accepted inputs, not distinct images.
- The independent JS parser checked every spelling, every combination and input length. The longest accepted caption has 114 characters. The complete native foreground and background selector at 192 passed every spelling, one rotating first digit per spelling. The two native selector programs also passed all 306,176 canonical combinations and layout digits each.
- Independent numerical sampling checked 250 lines including all foreground entries, selected aliases, scenery, fixed inputs and 35 opening seeds. It compared all nine stages with HarfBuzz, checked 69,120,000 color sites across both sizes and confirmed matching latent states. The opening masks counted 1,536, 1,320, 1,141, 967, 797, 608, 423, 212 and 0 sites. All 35 seeds produced different output bytes. This alone does not establish 35 distinct poses.
- The program has 12,480 conditions, 81 context classes, 12,288 visual codes, eight effective quantiles and 999 shared boundary rows. There are 3,467 foreground and 612 background arrangements. These quantities are independent of the number of recognized spellings.

## Actual browser output

| Surface | Captures or panels | Exact pixel centers | Uniform-region samples | Gaps |
| --- | ---: | ---: | ---: | ---: |
| Chrome 159.0.8154.113 | 83 | 1,486,848 | 16,978,226 | 0 |
| Firefox 162.0.2 | 56 | 915,456 | 10,190,027 | 0 |
| Eight-panel gallery in both browsers | 48 | 1,179,648 | 2,152,348 | 0 |
| Total | 187 | 3,581,952 | 29,320,601 | 0 |

The browser captures use the actual WOFF2 files, served locally or embedded in the offline HTML. The expected colors come from independently shaped original TTF files. A center is exact only when all RGB channels agree. Flat neighborhoods omit color transitions and flag a gap above four intensity levels. The transport test checked all five embedded model font instances, both served WOFF2 files and both raw TTFs. Seventeen tables match exactly in each model transport. Only the head checksum adjustment and the required WOFF2 normalization flag can differ.

The editor and editable proof ran at both resolutions and all PLAY values. The gallery ran at 0, 4 and 8. Chrome disabled JavaScript for the proof and gallery. Firefox loaded pages with no script elements and a policy denying page scripts. Out-of-page test code selected CSS controls and read back screenshots. Checks also cover typed alternate wording, invalid inputs, matching download hashes, playback and pause, copy, link restoration, fullscreen when available, the color menus for all 49 actor/action options, camera availability, and 30 pose/background controls. Desktop and mobile checks span 320 through 1,440 CSS pixels and device ratios from 1 to 3.

These measurements establish rendering parity. Some contacts, fingers, ears, wheel rims and thin props remain rough. A recognized caption can describe a richer action than the output depicts. No inference about a new language model or release replacement follows from these tests.
