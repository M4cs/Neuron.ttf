# Varmounts

[All 56 animals](out/gallery.png) · [Equines](out/sheet1.png) · [Heavy animals and dogs](out/sheet2.png) · [Lions and reptiles](out/sheet3.png) · [Cetaceans](out/sheet4.png)

Fourteen families of original left-facing animal art for offline visual supervision. Every label contains only a single mount. All curves, shapes, gaits and markings are authored here in JavaScript. This set uses the project's 16 inks with index 16 reserved for transparency. It contains no imported sprites, rendered font scenes, backgrounds or riders. Only the canonical noun names and legacy IDs refer to the existing vocabulary.

## API

From the parent diffusion directory, import varmounts and call `rows, x = varmounts.load('train')`. The 42 training images are uint8 arrays shaped [42,128,192]. Use local enumeration for the aligned arrays. The row ID is the global file offset and the 14 held rows interleave in the source file. `load('test')` returns the held rows. `load(None)` returns all 56 for auditing. IDS maps each canonical name to its zero-based vocabulary ID. The word dinosaur maps to sauropod 159, T. rex is t-rex 177, rhino is rhinoceros 156, and the large riding dog is dog 87.

Native pixel coordinates use x to the right and y down. Crop x=24…167 and y=32…127 inclusive. All rows have even coordinates for saddleBack [96,70], hand [72,66], foot [92,94] and their individual eye landmarks. These are registration targets for a separate rider. At x96, silhouettes begin at y67–69. The center nine columns x92…100 are clear through y64. A 21-column rider can overlap some hair, front humps or shoulder ridges, so its hips belong over the back. All 56 mounts cover both 5 × 5 hand and foot windows. Every saddle window contains at least 18 occupied samples. This checks geometry only.

## Data split and checks

plan.json defines three named training variants and a held fourth variant per species before any rasterization. There are no augmented copies. They share drawing helpers, anatomy and some gaits, so a held label tests another variant from a known family. It cannot establish unseen-species or unseen-artist generalization. All 56 images and silhouettes differ, each with one eight-connected component. Across 42 within-species train design pairs, median mask IoU is .709 and median symmetric difference is 2,073 pixels. Relative to training, held variants have median .712 IoU. [Audit data](audit.json) includes the full per-image and pair measurements.

Run in this folder with Node 22+ and Python with NumPy. The first command recomputes and byte-compares every label and metadata row without changing them. A plain build without --check rebuilds the output. The audit checks the sibling vocabulary when present.

```text
node build.mjs --check
python -B audit.py
node verify.mjs
```

The optional `node proof.mjs` rasterizes the numerical arrays for human review. The full scenes.u8 digest is d07d9286530ed5174ca088997e58a7adcf4dea294b11435ea63144fc4d87eeea. Technical checks are for these exact source labels. Any learned reconstruction or native font inference needs a separate check.
