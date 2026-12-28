# Matched seed results for varjoint10

All 80 numerical outputs match native TTF shaping. All five prompts use the same 16 tapes. Each row summarizes 120 unordered pairs of different seeds.

| Subject | Pixel change | Layout only | Noise only | Foreground IoU | Edge F1 | Similar pairs at 0.90 | Separated subset at 0.90 |
|---|---:|---:|---:|---:|---:|---:|---:|
| robot | 47.1% | 44.2% | 7.6% | 75.0% | 79.7% | 13 | 7 |
| rabbit | 48.3% | 45.5% | 7.9% | 75.6% | 80.0% | 10 | 8 |
| fox | 36.3% | 32.0% | 10.0% | 72.6% | 78.4% | 6 | 10 |
| toad | 39.6% | 36.1% | 8.0% | 96.0% | 94.4% | 120 | 1 |
| cat | 24.9% | 21.5% | 6.8% | 93.0% | 93.7% | 110 | 2 |

## Controls and sensitivity

| Subject | Foreground rows | World rows | Similar at 0.85 | Similar at 0.90 | Similar at 0.95 | Field vs rendered difference IoU |
|---|---:|---:|---:|---:|---:|---:|
| robot | 10 | 2 | 25 | 13 | 6 | 91.2% |
| rabbit | 10 | 2 | 25 | 10 | 6 | 87.9% |
| fox | 10 | 2 | 6 | 6 | 6 | 86.8% |
| toad | 10 | 2 | 120 | 120 | 39 | 92.5% |
| cat | 10 | 2 | 120 | 110 | 30 | 91.5% |

## Lower rider and vehicle band

The band spans output rows 76–127. It includes the lower rider as well as the bike. An independent component mask for the motorcycle is unavailable.

| Subject | Upper IoU | Lower IoU | Lower edge F1 | Similar pairs at 0.95 | Front axle positions |
|---|---:|---:|---:|---:|---:|
| robot | 73.8% | 76.4% | 81.4% | 25 | 4 |
| rabbit | 74.6% | 76.9% | 81.7% | 25 | 4 |

[View the evidence chart](evidence.png) · [Inspect the metric details](metrics.json) · [Methods](../README.md)
