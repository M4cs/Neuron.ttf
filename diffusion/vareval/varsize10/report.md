# Matched seed results for varsize10

All 80 numerical outputs match native TTF shaping. All five prompts use the same 16 tapes. Each row summarizes 120 unordered pairs of different seeds.

| Subject | Pixel change | Layout only | Noise only | Foreground IoU | Edge F1 | Similar pairs at 0.90 | Separated subset at 0.90 |
|---|---:|---:|---:|---:|---:|---:|---:|
| robot | 27.7% | 25.6% | 5.3% | 92.8% | 92.1% | 89 | 2 |
| rabbit | 27.9% | 25.9% | 5.4% | 91.2% | 92.5% | 72 | 3 |
| fox | 34.7% | 31.8% | 8.2% | 72.5% | 78.7% | 6 | 10 |
| toad | 35.4% | 31.8% | 8.4% | 96.0% | 94.3% | 120 | 1 |
| cat | 22.4% | 19.4% | 5.7% | 93.0% | 93.9% | 110 | 2 |

## Controls and sensitivity

| Subject | Foreground rows | World rows | Similar at 0.85 | Similar at 0.90 | Similar at 0.95 | Field vs rendered difference IoU |
|---|---:|---:|---:|---:|---:|---:|
| robot | 10 | 2 | 120 | 89 | 16 | 91.4% |
| rabbit | 10 | 2 | 120 | 72 | 8 | 89.7% |
| fox | 10 | 2 | 6 | 6 | 6 | 89.0% |
| toad | 10 | 2 | 120 | 120 | 40 | 88.6% |
| cat | 10 | 2 | 120 | 110 | 30 | 93.7% |

## Lower rider and vehicle band

The band spans output rows 76–127. It includes the lower rider as well as the bike. An independent component mask for the motorcycle is unavailable.

| Subject | Upper IoU | Lower IoU | Lower edge F1 | Similar pairs at 0.95 | Front axle positions |
|---|---:|---:|---:|---:|---:|
| robot | 85.3% | 99.8% | 99.1% | 120 | 1 |
| rabbit | 82.1% | 99.8% | 99.2% | 120 | 1 |

[View the evidence chart](evidence.png) · [Inspect the metric details](metrics.json) · [Methods](../README.md)
