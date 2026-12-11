# Finding and fixing Android memory leaks with Perfetto, SQL, and AI agents

_type: news-summary · created: 2026-12-01 · updated: 2026-12-11 · confidence: high_

`hacker-news` `agentic-systems`

## Summary

The Perfetto blog post shows a workflow in which an AI agent analyzes an Android heap dump with SQL queries over a Perfetto trace, finds that a destroyed fragment is retained through an ActivityResultRegistry callback (about 142 MB across five instances), and traces it to the register call in the source code. The shown dialogue is an illustrative example from the Perfetto team, not a measured case study, and the fix details were cut off in the readable text.

## Highlights

- Perfetto shows an AI agent running SQL over a heap dump to find a leak: five destroyed fragments retained via an ActivityResultRegistry callback, about 142 MB.
- The agent then locates the register call in source code that keeps the fragment reachable.
- The dialogue is an illustrative example from the Perfetto team and the text was cut off before the fix.

## Source

[Read the original story](https://perfetto.dev/blog/hunting-android-memory-leaks)

## Related pages

[Agentic systems](../concepts/agentic-systems.md)
