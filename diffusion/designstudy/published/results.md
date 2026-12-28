# Landmark errors

Values are mean Euclidean distance in native pixels. Paired accuracy requires both contact points within two pixels in the same scene. Flight uses wing roots. A dash means that the relevant action is absent.

## standard-controls

The fit uses 8,640 examples and stores 790 bytes including the calibration and means.

| Split | Rows | Authored | Train means | Float | Int8 | Int8 contacts | Paired accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|
| train | 8,640 | 4.448 | 4.283 | 4.287 | 4.287 | 4.188 | 15.9% |
| test_design | 2,160 | 4.382 | 4.204 | 4.203 | 4.203 | 4.097 | 16.4% |
| test_combo | 576 | 4.584 | 4.438 | 4.435 | 4.435 | 4.428 | 14.2% |
| test_both | 144 | 4.578 | 4.334 | 4.336 | 4.335 | 4.321 | 12.5% |

Each part below reports authored / train means / int8 error in that order.

| Part | train | test_design | test_combo | test_both |
|---|---:|---:|---:|---:|
| hip | 4.19 / 4.14 / 4.15 | 4.10 / 4.04 / 4.04 | 4.42 / 4.39 / 4.39 | 4.29 / 4.22 / 4.23 |
| neck | 4.31 / 4.16 / 4.17 | 4.22 / 4.04 / 4.04 | 4.48 / 4.39 / 4.39 | 4.39 / 4.22 / 4.23 |
| eye | 4.76 / 4.36 / 4.37 | 4.84 / 4.38 / 4.38 | 4.84 / 4.53 / 4.53 | 5.31 / 4.54 / 4.55 |
| farGrip | 4.45 / 4.19 / 4.19 | 4.35 / 4.09 / 4.09 | 4.74 / 4.44 / 4.44 | 4.54 / 4.29 / 4.30 |
| nearGrip | 4.38 / 4.22 / 4.23 | 4.31 / 4.14 / 4.14 | 4.63 / 4.50 / 4.49 | 4.60 / 4.33 / 4.33 |
| farFoot | 4.31 / 4.23 / 4.23 | 4.22 / 4.13 / 4.13 | 4.50 / 4.44 / 4.44 | 4.38 / 4.30 / 4.30 |
| nearFoot | 4.31 / 4.23 / 4.24 | 4.22 / 4.14 / 4.14 | 4.52 / 4.46 / 4.46 | 4.54 / 4.32 / 4.32 |
| rodTip | 5.06 / 4.95 / 4.96 | 5.01 / 4.96 / 4.93 | — | — |
| float | 5.19 / 5.12 / 5.12 | 5.13 / 5.12 / 5.10 | — | — |
| farWingRoot | 4.35 / 4.29 / 4.29 | 4.24 / 4.20 / 4.20 | 4.34 / 4.30 / 4.31 | 4.82 / 4.85 / 4.84 |
| wingRoot | 4.50 / 4.29 / 4.29 | 4.42 / 4.20 / 4.20 | 4.43 / 4.30 / 4.29 | 4.78 / 4.85 / 4.85 |
| bookSpine | 4.71 / 4.29 / 4.30 | 4.60 / 4.14 / 4.15 | 5.06 / 4.64 / 4.63 | 4.39 / 3.78 / 3.84 |
| peg | 4.57 / 4.34 / 4.35 | 4.52 / 4.26 / 4.26 | 4.56 / 4.32 / 4.32 | 4.52 / 4.25 / 4.24 |
| soundhole | 4.40 / 4.37 / 4.38 | 4.34 / 4.30 / 4.29 | 4.40 / 4.39 / 4.39 | 4.37 / 4.24 / 4.22 |

## novel_pair-controls

The fit uses 6,912 examples and stores 790 bytes including the calibration and means.

| Split | Rows | Authored | Train means | Float | Int8 | Int8 contacts | Paired accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|
| test_combo | 576 | 4.584 | 4.513 | 4.491 | 4.491 | 4.467 | 12.3% |
| test_both | 144 | 4.578 | 4.435 | 4.418 | 4.418 | 4.372 | 9.7% |

Each part below reports authored / train means / int8 error in that order.

| Part | test_combo | test_both |
|---|---:|---:|
| hip | 4.42 / 4.39 / 4.40 | 4.29 / 4.25 / 4.28 |
| neck | 4.48 / 4.39 / 4.40 | 4.39 / 4.25 / 4.28 |
| eye | 4.84 / 5.22 / 4.74 | 5.31 / 5.26 / 4.86 |
| farGrip | 4.74 / 4.43 / 4.49 | 4.54 / 4.31 / 4.38 |
| nearGrip | 4.63 / 4.49 / 4.60 | 4.60 / 4.36 / 4.43 |
| farFoot | 4.50 / 4.44 / 4.45 | 4.38 / 4.32 / 4.34 |
| nearFoot | 4.52 / 4.46 / 4.47 | 4.54 / 4.34 / 4.35 |
| rodTip | — | — |
| float | — | — |
| farWingRoot | 4.34 / 4.29 / 4.42 | 4.82 / 4.84 / 4.87 |
| wingRoot | 4.43 / 4.29 / 4.29 | 4.78 / 4.84 / 4.85 |
| bookSpine | 5.06 / 4.61 / 4.64 | 4.39 / 3.88 / 3.97 |
| peg | 4.56 / 4.32 / 4.36 | 4.52 / 4.23 / 4.22 |
| soundhole | 4.40 / 4.39 / 4.41 | 4.37 / 4.22 / 4.23 |

## standard-profile

The fit uses 8,640 examples and stores 2,070 bytes including the calibration and means.

| Split | Rows | Authored | Train means | Float | Int8 | Int8 contacts | Paired accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|
| train | 8,640 | 1.651 | 1.117 | 0.665 | 0.688 | 0.412 | 99.9% |
| test_design | 2,160 | 1.789 | 1.367 | 1.060 | 1.096 | 0.638 | 98.8% |
| test_combo | 576 | 1.473 | 0.892 | 0.482 | 0.502 | 0.423 | 100.0% |
| test_both | 144 | 1.608 | 1.081 | 0.741 | 0.822 | 0.623 | 100.0% |

Each part below reports authored / train means / int8 error in that order.

| Part | train | test_design | test_combo | test_both |
|---|---:|---:|---:|---:|
| hip | 1.21 / 1.00 / 0.53 | 1.28 / 1.23 / 0.82 | 1.22 / 0.98 / 0.52 | 1.25 / 1.13 / 0.80 |
| neck | 1.60 / 1.03 / 0.53 | 1.67 / 1.25 / 0.99 | 1.64 / 0.98 / 0.49 | 1.72 / 1.13 / 0.75 |
| eye | 2.45 / 1.20 / 0.87 | 3.08 / 1.70 / 2.32 | 2.25 / 1.17 / 1.00 | 3.09 / 1.62 / 2.09 |
| farGrip | 1.55 / 0.74 / 0.33 | 1.63 / 0.98 / 0.56 | 1.54 / 0.69 / 0.32 | 1.60 / 0.85 / 0.64 |
| nearGrip | 1.33 / 0.83 / 0.46 | 1.40 / 1.04 / 0.65 | 1.45 / 0.75 / 0.49 | 1.46 / 0.93 / 0.65 |
| farFoot | 1.27 / 0.95 / 0.40 | 1.34 / 1.17 / 0.59 | 1.35 / 0.92 / 0.38 | 1.37 / 1.05 / 0.53 |
| nearFoot | 1.25 / 0.74 / 0.27 | 1.32 / 0.97 / 0.38 | 1.30 / 0.69 / 0.29 | 1.35 / 0.84 / 0.39 |
| rodTip | 4.33 / 4.08 / 4.02 | 4.35 / 4.10 / 4.01 | — | — |
| float | 4.26 / 4.09 / 3.65 | 4.20 / 4.07 / 4.11 | — | — |
| farWingRoot | 1.67 / 1.02 / 0.51 | 1.99 / 1.41 / 0.55 | 1.58 / 0.91 / 0.46 | 1.58 / 1.03 / 0.41 |
| wingRoot | 1.68 / 1.02 / 0.45 | 1.96 / 1.41 / 0.69 | 1.56 / 0.91 / 0.44 | 1.86 / 1.03 / 0.67 |
| bookSpine | 1.22 / 0.76 / 0.36 | 1.27 / 1.02 / 0.51 | 1.28 / 0.51 / 0.41 | 1.27 / 0.49 / 0.60 |
| peg | 0.24 / 0.59 / 0.35 | 0.23 / 0.79 / 0.68 | 0.21 / 1.08 / 0.40 | 0.21 / 1.40 / 0.64 |
| soundhole | 1.37 / 1.20 / 0.79 | 1.34 / 1.26 / 2.12 | 1.40 / 1.26 / 0.84 | 1.41 / 1.51 / 1.47 |

## novel_pair-profile

The fit uses 6,912 examples and stores 2,070 bytes including the calibration and means.

| Split | Rows | Authored | Train means | Float | Int8 | Int8 contacts | Paired accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|
| test_combo | 576 | 1.473 | 3.303 | 1.174 | 1.174 | 1.215 | 66.1% |
| test_both | 144 | 1.608 | 3.074 | 1.338 | 1.324 | 1.164 | 73.6% |

Each part below reports authored / train means / int8 error in that order.

| Part | test_combo | test_both |
|---|---:|---:|
| hip | 1.22 / 3.12 / 1.09 | 1.25 / 2.83 / 1.19 |
| neck | 1.64 / 3.12 / 1.41 | 1.72 / 2.83 / 1.69 |
| eye | 2.25 / 4.56 / 2.28 | 3.09 / 4.93 / 2.83 |
| farGrip | 1.54 / 3.09 / 0.96 | 1.60 / 2.82 / 0.93 |
| nearGrip | 1.45 / 3.13 / 0.90 | 1.46 / 2.82 / 0.95 |
| farFoot | 1.35 / 3.18 / 0.61 | 1.37 / 2.85 / 0.65 |
| nearFoot | 1.30 / 3.09 / 0.69 | 1.35 / 2.82 / 0.88 |
| rodTip | — | — |
| float | — | — |
| farWingRoot | 1.58 / 1.57 / 1.16 | 1.58 / 1.14 / 1.09 |
| wingRoot | 1.56 / 1.57 / 2.42 | 1.86 / 1.14 / 2.06 |
| bookSpine | 1.28 / 2.89 / 0.40 | 1.27 / 2.85 / 0.97 |
| peg | 0.21 / 4.95 / 1.23 | 0.21 / 4.50 / 0.99 |
| soundhole | 1.40 / 4.99 / 1.49 | 1.41 / 4.59 / 1.88 |
