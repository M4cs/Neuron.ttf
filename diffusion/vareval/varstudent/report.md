# Matched seed results for varstudent

All 80 numerical outputs match native TTF shaping. All five prompts use the same 16 tapes. Each row summarizes 120 unordered pairs of different seeds.

| Subject | Pixel change | Layout only | Noise only | Foreground IoU | Edge F1 | Similar pairs at 0.90 | Separated subset at 0.90 |
|---|---:|---:|---:|---:|---:|---:|---:|
| robot | 46.6% | 44.1% | 6.7% | 75.0% | 79.8% | 13 | 7 |
| rabbit | 47.9% | 45.4% | 7.1% | 75.6% | 80.2% | 10 | 8 |
| fox | 42.7% | 37.8% | 12.1% | 62.0% | 71.8% | 6 | 10 |
| toad | 51.3% | 49.2% | 6.6% | 86.1% | 83.6% | 23 | 5 |
| cat | 47.7% | 45.8% | 6.1% | 72.8% | 74.2% | 6 | 10 |

## Controls and sensitivity

| Subject | Foreground rows | World rows | Similar at 0.85 | Similar at 0.90 | Similar at 0.95 | Field vs rendered difference IoU |
|---|---:|---:|---:|---:|---:|---:|
| robot | 10 | 2 | 25 | 13 | 6 | 91.0% |
| rabbit | 10 | 2 | 25 | 10 | 6 | 88.1% |
| fox | 10 | 2 | 6 | 6 | 6 | 86.1% |
| toad | 10 | 2 | 37 | 23 | 10 | 92.1% |
| cat | 10 | 2 | 14 | 6 | 6 | 93.3% |

## Lower rider and vehicle band

The band spans output rows 76–127. It includes the lower rider as well as the bike. An independent component mask for the motorcycle is unavailable.

| Subject | Upper IoU | Lower IoU | Lower edge F1 | Similar pairs at 0.95 | Front axle positions |
|---|---:|---:|---:|---:|---:|
| robot | 73.7% | 76.4% | 81.3% | 25 | 4 |
| rabbit | 74.6% | 76.9% | 81.5% | 25 | 4 |

[View the evidence chart](evidence.png) · [Inspect the metric details](metrics.json) · [Methods](../README.md)
