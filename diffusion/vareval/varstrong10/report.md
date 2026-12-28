# Matched seed results for varstrong10

All 80 numerical outputs match native TTF shaping. All five prompts use the same 16 tapes. Each row summarizes 120 unordered pairs of different seeds.

| Subject | Pixel change | Layout only | Noise only | Foreground IoU | Edge F1 | Similar pairs at 0.90 | Separated subset at 0.90 |
|---|---:|---:|---:|---:|---:|---:|---:|
| robot | 45.4% | 43.3% | 6.2% | 75.0% | 79.9% | 13 | 7 |
| rabbit | 30.1% | 26.6% | 8.0% | 91.2% | 92.6% | 72 | 3 |
| fox | 38.3% | 33.4% | 12.1% | 72.5% | 78.4% | 6 | 10 |
| toad | 41.0% | 36.9% | 8.3% | 96.0% | 94.3% | 120 | 1 |
| cat | 27.9% | 23.6% | 9.2% | 93.0% | 93.9% | 106 | 2 |

## Controls and sensitivity

| Subject | Foreground rows | World rows | Similar at 0.85 | Similar at 0.90 | Similar at 0.95 | Field vs rendered difference IoU |
|---|---:|---:|---:|---:|---:|---:|
| robot | 10 | 2 | 25 | 13 | 6 | 89.8% |
| rabbit | 10 | 2 | 120 | 72 | 12 | 84.1% |
| fox | 10 | 2 | 6 | 6 | 6 | 86.8% |
| toad | 10 | 2 | 120 | 120 | 40 | 90.2% |
| cat | 10 | 2 | 120 | 106 | 26 | 87.5% |

## Lower rider and vehicle band

The band spans output rows 76–127. It includes the lower rider as well as the bike. An independent component mask for the motorcycle is unavailable.

| Subject | Upper IoU | Lower IoU | Lower edge F1 | Similar pairs at 0.95 | Front axle positions |
|---|---:|---:|---:|---:|---:|
| robot | 73.8% | 76.4% | 81.1% | 25 | 4 |
| rabbit | 82.1% | 99.8% | 99.3% | 120 | 1 |

[View the evidence chart](evidence.png) · [Inspect the metric details](metrics.json) · [Methods](../README.md)
