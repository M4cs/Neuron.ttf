# Matched seed results for varjoint50

All 80 numerical outputs match native TTF shaping. All five prompts use the same 16 tapes. Each row summarizes 120 unordered pairs of different seeds.

| Subject | Pixel change | Layout only | Noise only | Foreground IoU | Edge F1 | Similar pairs at 0.90 | Separated subset at 0.90 |
|---|---:|---:|---:|---:|---:|---:|---:|
| robot | 46.6% | 44.1% | 6.7% | 75.0% | 79.8% | 13 | 7 |
| rabbit | 47.8% | 45.4% | 7.1% | 75.6% | 80.2% | 10 | 8 |
| fox | 39.3% | 33.7% | 12.4% | 72.9% | 78.9% | 6 | 10 |
| toad | 38.8% | 35.6% | 6.5% | 96.0% | 94.3% | 120 | 1 |
| cat | 29.7% | 25.3% | 10.1% | 93.0% | 93.8% | 112 | 2 |

## Controls and sensitivity

| Subject | Foreground rows | World rows | Similar at 0.85 | Similar at 0.90 | Similar at 0.95 | Field vs rendered difference IoU |
|---|---:|---:|---:|---:|---:|---:|
| robot | 10 | 2 | 25 | 13 | 6 | 91.0% |
| rabbit | 10 | 2 | 25 | 10 | 6 | 88.2% |
| fox | 10 | 2 | 6 | 6 | 6 | 86.1% |
| toad | 10 | 2 | 120 | 120 | 37 | 92.5% |
| cat | 10 | 2 | 120 | 112 | 28 | 90.5% |

## Lower rider and vehicle band

The band spans output rows 76–127. It includes the lower rider as well as the bike. An independent component mask for the motorcycle is unavailable.

| Subject | Upper IoU | Lower IoU | Lower edge F1 | Similar pairs at 0.95 | Front axle positions |
|---|---:|---:|---:|---:|---:|
| robot | 73.7% | 76.4% | 81.4% | 25 | 4 |
| rabbit | 74.6% | 76.9% | 81.6% | 25 | 4 |

[View the evidence chart](evidence.png) · [Inspect the metric details](metrics.json) · [Methods](../README.md)
