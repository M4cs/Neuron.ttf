# Mountain visibility and scene variation

Run from `work/press/diffusion/varsights` with Python, NumPy and Pillow. The program reads the frozen robot panel in `vareval` and writes only `results.json` and `survey.png` here. Run the longer command after both joint panels exist.

```powershell
python -B probe.py
python -B probe.py unified varsize10 varnarrow10 varstrong10 varjoint10 varjoint50
```

The four-panel image rows follow the run order. Columns alternate the fixed-noise, isolated world and rendered composition at seeds 0 and 10. The composed frames in all six runs were verified against the font by vareval. Isolated backgrounds and all masks are numerical diagnostics.

## Results for the six runs

All 16 robot seeds use the same sunset camera and access **two** world rows. Seeds 0–9 share the first and 10–15 share the second. Votes below count top choices in a four-setting test. The second column of each vote pair uses a coarser probe that ignores all texture inside each 4×4 tile.

| Run | Isolated mountain votes, fine / coarse | Visible mountain votes, fine / coarse | Ridge luma drop, worlds A / B | Ridge labels changed across worlds | At fixed world, new tape |
| --- | --- | --- | --- | --- | --- |
| unified | 2 / 2 of 2 | 16 / 16 of 16 | 85 / 106 | 47.5% | 6.7% |
| varsize10 | 2 / 2 of 2 | 16 / 16 of 16 | 84 / 111 | 47.5% | 6.4% |
| varnarrow10 | 0 / 0 of 2 | 0 / 1 of 16 | 77 / 80 | 55.1% | 16.1% |
| varstrong10 | 0 / 1 of 2 | 9 / 15 of 16 | 70 / 73 | 55.8% | 15.3% |
| varjoint10 | 0 / 2 of 2 | 0 / 12 of 16 | 67 / 73 | 50.9% | 13.5% |
| varjoint50 | 0 / 2 of 2 | 2 / 5 of 16 | 77 / 74 | 47.2% | 14.1% |

The joint models retain broad mountain-like shapes under the coarse test, though the fine probe calls both isolated backdrops sea cliffs. The second joint10 coarse prediction is effectively tied with the runner-up. Visible votes diverge across the two methods. This tiny comparison gives no reliable evidence that increasing training to 50,000 frames restored mountain readability.

The newer fields change more labels, with a much higher contribution from local sampling. For Unified versus varstrong10, coarse boundary change between isolated ridges is 0.636 versus 0.651 while the same-world noise control moves from 0.198 to 0.363. Visible ridge label changes on the six matched actor pairs move from 45.1% to 52.7%, while visible pavement changes fall from 43.5% to 18.0%. Varstrong10 has lower sunset contrast, and both fixed-noise worlds resemble sea cliffs to the fine probe. Occlusion can hide confusing areas and change a prediction, particularly with roughly half the test tiles visible. These figures do not establish more independent landscapes or human preference.

## Measurement

* Fit two ridge regressions on 768 original, actor-free riding backgrounds. Balance four places and both source families equally. Use 96 Overland profile/high views and 96 Varworld profile views per place, spanning three lights. Exclude reserved prompt triples and source holdouts. No generated outputs enter the fit.
* Compare mountains with city, sea cliffs and cherry grove. Reserve 707 distinct-source evaluation rows, including Overland calibration and low-side views, Varworld side views and additional profiles. These are held from the diagnostic only. They may belong to the source model's training distribution. All held views use familiar design families.
* The fine descriptor counts horizontal, vertical and diagonal label changes at distances 1, 4 and 7 within 12×12 tiles in rows 0–71. The coarse version measures adjacent differences between 4×4 pigment histograms. A palette permutation and replacing the entire lower scene provably leave both descriptors unchanged, checked on the profile controls.
* For visible votes retain only tiles whose pixels all have alpha below 32/255 and exactly match a same-tape actor-free render. Omitted features use their training means. Score all held references under every matching visibility mask as a control. Actual images remain untouched.
* Unoccluded fine accuracy is 94–98% across the four reference sets. Through the 16 masks per run, mountain recall is about 87–88%, false-positive rate 1.6–2.8%. Coarse masked recall is 74–78%, false positives 6–10%. A horizontal mirror retains 92.5% fine accuracy on additional profiles. Sorting each row or randomly permuting it preserves palette frequencies but reduces accuracy to 27.2% or 33.6%. Shuffled texture can fool either method, especially the coarse probe. Class scores are uncalibrated and apply to this artwork only.
* Analyze sky, ridge and pavement independently at y = 0–19, 20–71 and 108–127. Report raw label change, histogram total variation, fine boundary flips and normalized L1 difference of coarse boundary strengths (sum of absolute changes divided by sum of pointwise maxima). Use fixed-noise world swaps, same-world tape changes and matched actor rows with shared visible pixels.
* For sunset, estimate a skyline transition in each of the central 160 columns using the strongest luma decrease between vertically adjacent 5×5 windows, y = 23–62. Report median drop on a 0–255 scale, height, and frequency of sudden jumps above five pixels. Clouds, trees and water reflections may influence this contrast proxy.


