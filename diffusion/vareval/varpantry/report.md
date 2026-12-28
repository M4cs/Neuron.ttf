# Matched seed results for varpantry

All 80 numerical outputs match native TTF shaping. All five prompts use the same 16 tapes. Each row summarizes 120 unordered pairs of different seeds.

| Subject | Pixel change | Layout only | Noise only | Foreground IoU | Edge F1 | Similar pairs at 0.90 | Separated subset at 0.90 |
|---|---:|---:|---:|---:|---:|---:|---:|
| robot | 43.6% | 43.4% | 0.8% | 75.0% | 78.9% | 13 | 7 |
| rabbit | 44.9% | 44.6% | 0.9% | 75.6% | 79.2% | 10 | 8 |
| fox | 36.8% | 36.2% | 1.5% | 62.0% | 70.7% | 6 | 10 |
| toad | 48.7% | 48.4% | 0.9% | 86.1% | 83.3% | 23 | 5 |
| cat | 45.0% | 44.7% | 0.8% | 72.8% | 73.2% | 6 | 10 |

## Controls and sensitivity

| Subject | Foreground rows | World rows | Similar at 0.85 | Similar at 0.90 | Similar at 0.95 | Field vs rendered difference IoU |
|---|---:|---:|---:|---:|---:|---:|
| robot | 10 | 2 | 25 | 13 | 6 | 94.7% |
| rabbit | 10 | 2 | 25 | 10 | 6 | 91.8% |
| fox | 10 | 2 | 6 | 6 | 6 | 94.1% |
| toad | 10 | 2 | 37 | 23 | 10 | 94.4% |
| cat | 10 | 2 | 14 | 6 | 6 | 95.9% |

## Lower rider and vehicle band

The band spans output rows 76–127. It includes the lower rider as well as the bike. An independent component mask for the motorcycle is unavailable.

| Subject | Upper IoU | Lower IoU | Lower edge F1 | Similar pairs at 0.95 | Front axle positions |
|---|---:|---:|---:|---:|---:|
| robot | 73.7% | 76.4% | 80.2% | 25 | 4 |
| rabbit | 74.6% | 76.9% | 80.5% | 25 | 4 |

[View the evidence chart](evidence.png) · [Inspect the metric details](metrics.json) · [Methods](../README.md)
