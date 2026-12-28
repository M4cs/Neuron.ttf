# Matched seed results for varnarrow10

All 80 numerical outputs match native TTF shaping. All five prompts use the same 16 tapes. Each row summarizes 120 unordered pairs of different seeds.

| Subject | Pixel change | Layout only | Noise only | Foreground IoU | Edge F1 | Similar pairs at 0.90 | Separated subset at 0.90 |
|---|---:|---:|---:|---:|---:|---:|---:|
| robot | 40.3% | 37.2% | 7.5% | 83.6% | 87.5% | 47 | 4 |
| rabbit | 31.5% | 27.3% | 9.6% | 91.2% | 92.6% | 72 | 3 |
| fox | 36.5% | 32.5% | 10.2% | 72.6% | 78.5% | 6 | 10 |
| toad | 41.2% | 37.1% | 8.8% | 96.0% | 94.4% | 120 | 1 |
| cat | 28.9% | 24.8% | 9.3% | 92.9% | 93.7% | 106 | 2 |

## Controls and sensitivity

| Subject | Foreground rows | World rows | Similar at 0.85 | Similar at 0.90 | Similar at 0.95 | Field vs rendered difference IoU |
|---|---:|---:|---:|---:|---:|---:|
| robot | 10 | 2 | 61 | 47 | 12 | 90.3% |
| rabbit | 10 | 2 | 120 | 72 | 8 | 86.0% |
| fox | 10 | 2 | 6 | 6 | 6 | 87.6% |
| toad | 10 | 2 | 120 | 120 | 42 | 89.2% |
| cat | 10 | 2 | 120 | 106 | 28 | 86.9% |

## Lower rider and vehicle band

The band spans output rows 76–127. It includes the lower rider as well as the bike. An independent component mask for the motorcycle is unavailable.

| Subject | Upper IoU | Lower IoU | Lower edge F1 | Similar pairs at 0.95 | Front axle positions |
|---|---:|---:|---:|---:|---:|
| robot | 80.1% | 87.7% | 90.9% | 65 | 2 |
| rabbit | 82.1% | 99.8% | 99.3% | 120 | 1 |

[View the evidence chart](evidence.png) · [Inspect the metric details](metrics.json) · [Methods](../README.md)
