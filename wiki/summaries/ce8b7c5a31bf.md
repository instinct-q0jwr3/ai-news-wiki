# What's Left for Robot Learning?

_type: news-summary · created: 2026-12-31 · updated: 2027-01-02 · confidence: high_

`tldr-ai`

## Summary

In 3 hours on a single GPU, SuperMimic surpasses the return of a state-of-the-art motion tracker baseline trained for 7 days on 128 GPUs.

It reduces GPU-hours by more than 1000× and fails on only 25 of 129,514 benchmark motions, versus 179 failures for the baseline.

After 9.8 hours on two GPUs, SuperMimic achieves zero failures.

## Highlights

- From 1 to 264 hours of motion, the world model's prediction error stays stable, and GPU-hours to a target return grow slowly.
- Our policy transfers to a physical Unitree G1 across diverse and acrobatic motions.
- SuperMimic removes compute as the bottleneck to scaling humanoid whole-body control, making it practical to measure motion-tracking scaling laws.
- Chris Paxton Dec 30, 2026 44 15 3 Share The robotics community has been in an unusually bleak mood the last few months.
- Here’s the concern: robotics progress by frontier models has proceeded so quickly that it often seems inevitable that robotics researchers will be rendered completely superfluous.
- Certainly, it seems like a lot of robotics is being eaten by large frontier models.
- This isn’t new - there’s been a trend for many years, which arguably started with Google’s SayCan paper and the Code-as-Policies work by Liang et al ., to use frontier models as a key part in building robot capabilities.
- What problems are left to solve, and is there a point to robot learning or should we all be fishing for jobs at OpenAI?

## Source

[Read the original story](https://itcanthink.substack.com/p/is-robot-learning-over) · [TLDR AI issue](https://tldr.tech/ai/2026-12-31)

## Related pages

_No related entity or concept page yet._
