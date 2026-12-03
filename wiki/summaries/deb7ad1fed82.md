# Show HN: Sophon-Realtime-4B – open full-duplex voice model for a 24 GB GPU

_type: news-summary · created: 2026-11-29 · updated: 2026-12-03 · confidence: high_

`hacker-news` `compute-buildout`

## Summary

Adventists AI released Sophon-Realtime, an open full-duplex voice model family, and the HN post highlights the 4B build for a single 24 GB GPU or a 16 GB Mac. The README describes three 32B builds (Tag, Flash, E2E) that share one model listening to speech, deciding when the user has finished, and writing the reply, differing only in how the reply becomes sound; the 4B builds keep turn-taking, back-channels, barge-in and sound tags but reason far less (VoiceBench 62.4 versus 82.8 for 32B, Big Bench Audio 44.3% versus 81.8%) and do not support tool calling. Code and weights are Apache-2.0, a hosted API speaks the OpenAI Realtime protocol with three free hours, and installing without TensorRT is about three times slower under load (first audio roughly 2.4 s versus 0.75 s at 16 users). Benchmark numbers are the developer's own runs on an H100 and an M4 Max with memory capped to the 24 GB and 16 GB targets, not yet on physical cards, and the project notes it changed its Full-Duplex-Bench scorer on 27 November to the official window rule, which moved earlier figures. Treat the claim of leading open models on turn-taking as vendor-reported.

## Highlights

- Sophon-Realtime is an Apache-2.0 open full-duplex voice family; the 4B build targets one 24 GB GPU or a 16 GB Mac.
- The 4B keeps turn-taking, back-channels and barge-in but scores VoiceBench 62.4 versus 82.8 for the 32B and cannot call tools.
- Without TensorRT the voice runs about 3x slower under load (first audio ~2.4 s versus ~0.75 s at 16 users).
- The developer re-scored Full-Duplex-Bench on 27 November under the official window rule, which changed earlier numbers.
- All results are self-run on capped H100 and M4 Max setups, not yet on physical 24 GB cards or 16 GB Macs.

## Source

[Read the original story](https://github.com/adventists-ai/sophon-realtime)

## Related pages

[Compute and the data-center build-out](../concepts/compute-buildout.md)
