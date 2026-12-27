# Blood projection benchmark

This experiment times one CPU operation in the Neuron Ultra compiler. The program sums selected rows of the integer projection matrix, splits the result across three feature groups, then writes each residue modulo 124. Both implementations produce the same group-major bytes as the reference JavaScript kernel. The experiment leaves training, font compilation and browser playback unchanged.

## Reproduce on Windows

The test machine ran 64-bit Windows on an AMD Ryzen 7 7800X3D with Clang 21.1.6 and the MSVC toolchain. Use Python 3.11 or newer, a working Windows SDK, Clang and `lld-link.exe` on the current shell's path. The compiler was the experimental Windows build of [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25). The project lists Windows prerequisites in its [Windows bootstrap guide](https://github.com/anomalyco/blood/blob/v0.0.25/docs/windows-bootstrap.md).

1. Run `node fixture.mjs` in this directory. This generates `input.bin` and `expected.bin` from the checked-in Ultra checkpoint, then times the original and optimized JavaScript kernels.
2. Place [the official Windows x86-64 ZIP](https://github.com/anomalyco/blood/releases/download/v0.0.25/blood-0.0.25-windows-x86_64.zip) beside the script. Leave the ZIP intact. Its SHA-256 digest is `5a1b0c39c73243f5371d05e60f9f9880255f1d8e3b5069a86c4c77f4bf81b914`.
3. From this directory run the following commands.

```powershell
python -I -B run.py
python -B repeat.py
```

The first command checks the pinned ZIP, verifies each extracted file, runs the compiler's checker, two unit tests and lint, then builds `lower.exe` using `--release --opt 3` and `BLOOD_CPU=native`. Tool files, cache, temporary files and generated test data stay in this directory. The commands require no installer, system path edit or network access.

The executable reads `input.bin`, compares the two kernels after each pass and writes `actual.bin`. A direct byte comparison in `verify.py` checks that file against `expected.bin`. Three further full-size tests use independent Python references with narrow and full-range coefficients, extreme biases, byte and word boundaries, and a last-position outlier that must activate the wider path. Results go to `report.json`. Running `repeat.py` uses five new processes and keeps every measurement in `repeats.json`.

## Input and output

The original sample contains the first 4,096 distinct packed embeddings in source order. The input is one uncompressed binary file with no header.

| Offset | Length | Values |
| ---: | ---: | --- |
| 0 | 974,848 | 4,096 rows, each with 1,904 feature bits in 238 bytes, lowest bit first |
| 974,848 | 487,424 | 1,904 rows of 256 signed 8-bit weights |
| 1,462,272 | 512 | 256 little-endian signed 16-bit biases |

For feature `d`, group `d % 3` receives its weight vector when the bit is active. Group zero also receives `bias + 17`. Every output is a byte in 0 through 123. The 3,145,728 bytes are ordered by group, row and tap.

| Sample | SHA-256 |
| --- | --- |
| Input | `7e0355a8ef0cd51c0a240f896c3968ce1486d7da24a02bf367c740b306e1d69a` |
| Output | `90cc33ce12e3b4ec3d2d09600955ced71e3b78738fe9d24c30a972312008660b` |

## Results

Both functions run on one thread. Each process warms each function once and interleaves three measured runs. The monotonic clock surrounds the kernel. File access, output allocation and correctness checks occur outside the measured interval. The optimized kernel includes its weight-range check.

| Kernel | 15-sample median | Minimum | Maximum |
| --- | ---: | ---: | ---: |
| Direct Blood port | 47.326 ms | 43.113 ms | 61.083 ms |
| Guarded Blood SIMD | 12.106 ms | 11.619 ms | 14.076 ms |

A separate three-trial run during competing workloads recorded 90.880 ms direct and 29.647 ms SIMD. Machine load affects these measurements. They apply only to this fixed-size projection operation. The ratio of these kernel times cannot predict end-to-end compiler speed or font rendering latency.

## Why the fast path is exact

The SIMD kernel scans 64 feature flags at once. Three masks assign each set bit to its correct group, accounting for the alignment change between consecutive words. The last word includes 48 valid bits, so the two extra bytes are explicitly masked off.

A group receives at most 22 active terms per word. If all weights lie between −5 and +5, each 8-bit partial is between −110 and +110. The kernel widens the partials before combining them. For wider coefficients it divides the features into chunks of up to 640 bits. Each chunk contributes at most 214 signed bytes per group, which fits in a signed 16-bit accumulator. The final sum and bias use 32-bit integers in both paths.


The Node 22 fixture measured 942.158 ms for the scalar loop and 86.209 ms for the packed implementation. These are medians of five runs after one warm-up. Node timings include temporary array allocation. See `javascript.json`. All four kernels produced identical bytes. The complete compiler uses the packed JavaScript path by default. The optional Blood experiment only handles this fixed sample size.
