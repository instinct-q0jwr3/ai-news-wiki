# Connect to a livestream and make a robot toss balls

_type: news-summary · created: 2026-11-28 · updated: 2026-12-09 · confidence: high_

`hacker-news`

## Summary

Comma.ai hosts a public robot demo: connect to a livestream and drive one of three robot arms to toss balls, with a reservation ID and API token shown once at session start. The exposed page documents the interface: raw 20 fps H.264 video and a 10 fps JSON overlay are public without a token, while control needs targets sent at least every 400 ms to keep the session alive, plus recording, result and cancel endpoints. The page itself is a connection shell, so no latency, reliability or safety behavior was exercised here. This is a live hardware demo offered by the company; nothing about its availability or behavior under load was verified.

## Highlights

- Public demo: drive a comma.ai robot arm over a livestream to toss balls.
- Video and overlay feeds are public; control requires a one-time-shown token.
- Control sessions need targets at least every 400 ms or they stop.
- Page is a connection shell; no demo behavior was exercised or verified here.

## Source

[Read the original story](https://balltoss.comma.ai/)

## Related pages

_No related entity or concept page yet._
