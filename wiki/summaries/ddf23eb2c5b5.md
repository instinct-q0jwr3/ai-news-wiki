# Amazon Bedrock Introduces Managed Agents for OpenAI

_type: news-summary · created: 2026-12-29 · updated: 2026-12-29 · confidence: high_

`tldr-ai` `openai` `amazon` `agentic-systems`

## Summary

With Amazon Bedrock Managed Agents for OpenAI (BMA), you can build and run stateful, long-running agents with OpenAI models.

Inference and session state stay on Amazon Bedrock, tool execution stays on compute you control, and your existing identity and permissions apply.

BMA provides that loop as a managed offering, running OpenAI’s Codex harness on Amazon Bedrock.

## Highlights

- Building an agent usually means writing and running the agent loop, establishing a safe place for it to run code, and maintaining storage for its sessions.
- In this post, we explain what an agent is and show how BMA works through one representative example: an invoice that initially arrives 15% over its approved purchase order.
- An agent checks it, then checks it again in the same session when the supplier later corrects it.
- Then, we walk you through starting your first agent and session .
- Around that loop are the parts that make an agent yours: With BMA, you create an agent with these, such as an invoice checker.
- BMA runs the Codex harness, the agent loop behind OpenAI’s Codex products, as a managed capability on Amazon Bedrock.
- The agent can also call remote MCP tools through Amazon Bedrock AgentCore gateway, with or without an execution environment.
- With Amazon Bedrock Managed Agents for OpenAI, you can focus on what makes your agent yours.

## Source

[Read the original story](https://aws.amazon.com/blogs/machine-learning/introducing-amazon-bedrock-managed-agents-for-openai-preview) · [TLDR AI issue](https://tldr.tech/ai/2026-12-29)

## Related pages

[OpenAI](../entities/openai.md) · [Amazon](../entities/amazon.md) · [Agentic systems](../concepts/agentic-systems.md)
