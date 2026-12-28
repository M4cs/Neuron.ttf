# Frozen noun-panel protocol

One row per approved ID, one fixed tape, original canonical framing. Both decoders should consume the same sampled latent sequence. Retain the actor-free pass at each tier with the same world and tape. Check the exact row order and settings before measuring. Use every row with a nonempty teacher. Never drop a hard case for failed detection, low visibility or duplicate shape.

## Paired observations

For each renderer let F be the isolated teacher, α the indicator F ≠ 16, B the matched actor-free scene and P the generated scene. E selects F where α is true and B elsewhere. F at 2× is the repeated native target. Report color accuracy and OKLab Euclidean error on all α pixels. Also report the blank baseline and the best possible hard motif reconstruction using the frozen dictionary. Score all images equally.

For a visible object, V is α intersected with F ≠ B. D is P ≠ B anywhere on the canvas. Compare V and D by IoU, precision, recall and boundary F1 with Chebyshev radius one native pixel, two high-resolution pixels. Repeat IoU for OKLab shifts of at least 0.10. Record changes outside α separately. A pixel equal to its background is visually undetectable even when the actor truly occupies it.

## Presence and attribute matching

Normalized energy recovery is one minus the ratio of squared OKLab error to E and squared error from B to E. A perfect isolated reproduction on the unchanged world scores one. A blank scene scores zero. Changes outside the object are penalized. Count positive recovery and report a stricter predeclared readout requiring both positive recovery and visible IoU ≥ 0.50.

Compare P against every F_j on the same B. Rank all 1,091 by sum of squared OKLab error to this composited target. At 2× the teacher is identical on each 2×2 group, so the exact energy difference reduces to group sums. Report top 1, top 5, and margin above the closest other noun. As a blank control repeat retrieval on P = B. As a mismatched control rotate the requested label by one row within each setting and light. Include shape-only IoU retrieval against the 1,055 distinct masks with optimistic ties counted separately. No threshold or hyperparameter selection on the generated panel.

These are paired teacher preservation tests with known framing and access to B. The requested noun is the original teacher's label. Retrieval success alone cannot establish independent semantic recognizability, appropriate scene integration, correct free-form parsing, native 2× detail or human preference.
