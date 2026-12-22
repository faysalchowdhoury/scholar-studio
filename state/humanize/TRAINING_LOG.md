# Training log

Written by `scholar-humanize live --mode adaptive` after every run. Newest run first.

- **Step:** 47  
- **Last run:** 2026-12-22T14:10:05+00:00  
- **Replay buffer:** 621 pairs (cap 2000)  
- **Cadence (EMA):** mean 16.9 words, CoV 0.51, MATTR 0.88  
- **Sources this run:** bluesky, hackernews, mastodon

| Step | Timestamp (UTC) | Buffer | Mean len | CoV | MATTR | Critic pass | Fetched | Accepted |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 47 | 2026-12-22T14:10:05+00:00 | 621 | 16.9 | 0.51 | 0.88 | 100% | 416 | 13 |
| 46 | 2026-12-22T00:41:32+00:00 | 608 | 16.8 | 0.51 | 0.88 | 100% | 415 | 17 |
| 45 | 2026-12-21T15:32:15+00:00 | 591 | 16.8 | 0.51 | 0.88 | 100% | 418 | 19 |
| 44 | 2026-12-21T05:46:40+00:00 | 572 | 16.9 | 0.51 | 0.88 | 100% | 415 | 9 |
| 43 | 2026-12-20T21:40:14+00:00 | 563 | 16.8 | 0.50 | 0.88 | 94% | 417 | 15 |
| 42 | 2026-12-20T12:26:19+00:00 | 548 | 16.7 | 0.50 | 0.88 | 100% | 410 | 6 |
| 41 | 2026-12-20T05:09:06+00:00 | 542 | 16.8 | 0.51 | 0.88 | 100% | 414 | 7 |
| 40 | 2026-12-19T21:24:13+00:00 | 535 | 16.8 | 0.51 | 0.88 | 100% | 415 | 13 |
| 39 | 2026-12-19T12:18:35+00:00 | 522 | 16.6 | 0.51 | 0.88 | 92% | 415 | 12 |
| 38 | 2026-12-19T05:19:17+00:00 | 510 | 16.7 | 0.51 | 0.88 | 100% | 412 | 12 |
| 37 | 2026-12-18T22:03:45+00:00 | 498 | 16.6 | 0.52 | 0.88 | 100% | 416 | 17 |
| 36 | 2026-12-18T12:53:12+00:00 | 481 | 16.6 | 0.51 | 0.88 | 100% | 412 | 9 |
| 35 | 2026-12-18T05:29:14+00:00 | 472 | 16.7 | 0.51 | 0.88 | 100% | 416 | 5 |
| 34 | 2026-12-17T22:09:56+00:00 | 467 | 16.7 | 0.51 | 0.88 | 83% | 415 | 20 |
| 33 | 2026-12-17T13:14:11+00:00 | 447 | 16.8 | 0.51 | 0.88 | 92% | 417 | 12 |
| 32 | 2026-12-17T05:57:58+00:00 | 435 | 16.8 | 0.51 | 0.88 | 100% | 414 | 7 |
| 31 | 2026-12-16T21:08:07+00:00 | 428 | 16.8 | 0.51 | 0.88 | 92% | 416 | 24 |
| 30 | 2026-12-16T08:38:22+00:00 | 404 | 16.8 | 0.51 | 0.88 | 100% | 419 | 27 |
| 29 | 2026-12-15T14:01:23+00:00 | 377 | 16.7 | 0.52 | 0.88 | 100% | 269 | 22 |
| 28 | 2026-12-14T14:17:24+00:00 | 355 | 16.7 | 0.51 | 0.88 | 89% | 410 | 25 |
| 27 | 2026-12-13T21:45:49+00:00 | 330 | 16.8 | 0.51 | 0.88 | 100% | 412 | 17 |
| 26 | 2026-12-13T04:33:09+00:00 | 313 | 16.9 | 0.51 | 0.88 | 93% | 414 | 13 |
| 25 | 2026-12-12T09:40:15+00:00 | 300 | 16.9 | 0.50 | 0.88 | 67% | 411 | 4 |
| 24 | 2026-12-11T15:14:31+00:00 | 296 | 17.0 | 0.50 | 0.88 | 81% | 416 | 13 |
| 23 | 2026-12-10T22:54:07+00:00 | 283 | 16.9 | 0.51 | 0.88 | 92% | 410 | 12 |
| 22 | 2026-12-10T03:11:37+00:00 | 271 | 16.9 | 0.51 | 0.88 | 86% | 416 | 12 |
| 21 | 2026-12-09T11:33:03+00:00 | 259 | 17.0 | 0.51 | 0.88 | 92% | 413 | 11 |
| 20 | 2026-12-08T18:36:33+00:00 | 248 | 17.0 | 0.51 | 0.88 | 100% | 416 | 13 |
| 19 | 2026-12-08T02:07:46+00:00 | 235 | 16.8 | 0.51 | 0.88 | 100% | 416 | 7 |
| 18 | 2026-12-07T08:22:20+00:00 | 228 | 16.9 | 0.50 | 0.88 | 100% | 415 | 15 |

## Top exemplars

### 1. reward 1.00 (bluesky)

- **Before (AI-bloated, score 0.47):** It is important to note that research into schizophrenia over the past ~15 years keeps suggesting support for the theory that our brains are just a predictive model, and hallucinations, psychosis, and delusions are the result of predictive coding errors in the mind; furthermore, sound familiar? Bad predictive models hallucinating... Ultimately, this serves as a testament to the intricate interplay of multiple factors.
- **After (human, score 0.00):** Research into schizophrenia over the past ~15 years keeps suggesting support for the theory that our brains are just a predictive model, and hallucinations, psychosis, and delusions are the result of predictive coding errors in the mind... Sound familiar? Bad predictive models hallucinating...

### 2. reward 1.00 (mastodon)

- **Before (AI-bloated, score 0.45):** Furthermore, it should be emphasized that five international bestsellers, and notably, one transformative library. Explore the complete Evidence First Books collection: five groundbreaking investigations into cancer, cellular metabolism, red light therapy, therapeutic bathing and methylene blue. Thousands of scientific references. Decades of research. One guiding principle: follow the evidence wherever it leads. Independent research. Evidence first. These findings shed light on the multifaceted landscape of contemporary research.
- **After (human, score 0.00):** Five international bestsellers. One transformative library. Explore the complete Evidence First Books collection: five groundbreaking investigations into cancer, cellular metabolism, red light therapy, therapeutic bathing and methylene blue. Thousands of scientific references. Decades of research. One guiding principle: follow the evidence wherever it leads. Independent research. Evidence first.

### 3. reward 1.00 (mastodon)

- **Before (AI-bloated, score 0.45):** Furthermore, it should be emphasized that industrial robots learn factory tasks by watching humans, not manual programming Hyundai WIA has integrated CarbonSix’s imitation learning system into its range of industrial robots, and notably, this... These findings shed light on the multifaceted landscape of contemporary research.
- **After (human, score 0.00):** Industrial robots learn factory tasks by watching humans, not manual programming Hyundai WIA has integrated CarbonSix’s imitation learning system into its range of industrial robots. This...
