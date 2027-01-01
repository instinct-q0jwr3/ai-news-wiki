# Giving Coding Agents Their Own GitHub Identity

_type: news-summary · created: 2026-12-30 · updated: 2027-01-01 · confidence: high_

`tldr-ai` `agentic-systems` `ai-coding-agents`

## Summary

A few times this year I came back to my desk to find that a coding agent had finished the task I'd given it, run the tests, reviewed its own work, pushed a branch and opened a pull request.

As far as anyone else was concerned, I'd opened the pull request.

Some would say this is the intended behaviour: massive productivity gains from letting agents work independently.

## Highlights

- Agents can be incredibly productive, but where I do draw the line is my identity.
- If they're going to post comments and open PRs as if they were me, then I should get a say before the code leaves my machine.
- My first solution was to generate an SSH key on my YubiKey.
- Pushing over SSH now required a physical touch and so far coding agents haven't developed fingers.
- For Pact , my own agent harness, I wanted to take a more permissive approach.
- I'd quite like an agent to be able to push a branch while I'm away from my desk.
- So I gave my agents their own GitHub account, alexghr-bot , and a separate SSH key.
- When the agent runs git commit , Git calls pact-git-sign , which sends the unsigned commit over HTTP to a broker running on the host .

## Source

[Read the original story](https://www.alexghr.me/blog/coding-agent-identity) · [TLDR AI issue](https://tldr.tech/ai/2026-12-30)

## Related pages

[Agentic systems](../concepts/agentic-systems.md) · [AI coding agents and the software pipeline](../concepts/ai-coding-agents.md)
