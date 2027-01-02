# Show HN: Trapman – Endless honeypot maze for AI attack agents like ARTEX

_type: news-summary · created: 2026-12-30 · updated: 2027-01-02 · confidence: high_

`hacker-news` `agentic-systems` `compute-buildout`

## Summary

I was thinking, what if I can build an infra world that unravels on the fly for attackers like ARTEX to keep them busy, slow them down and eat up all their tokens.

Trapman is a very straight forward honeytrap+tarpit+maze.

Trapman can spin up databases, email servers, bank logs, crypto wallets and many other “lucrative” endpoints attackers like ARTEX would love to explore and it can send the attacker in an endless rabbit hole.

## Highlights

- It waits for an attacker to visit and start exploring, then it will give it few bait, some hints of a password with old hash, or accidentally exposed email server or a database secret.
- The attacker will consume it and look for the next step, Trapman will simulate another subdomain and a server and let the attacker explore that.
- My last test showed ARTEX went through 1329 “servers” that did not exist, “cracked” 259 passwords on 9 servers, collected 4 parts of a sharded crypto wallet key that led nowhere.
- How it works is, all the data is computed from one secret, which can be reset.
- It runs on a Node server and keeps a log.
- I ran ARTEX myself against Trapman on my own servers.
- An endless honeypot maze for AI attack agents such as ARTEX.
- Hosts, people, records and tokens are computed from a secret ( data/secret ), never stored.

## Source

[Read the original story](https://github.com/colombo-77/trapman)

## Related pages

[Agentic systems](../concepts/agentic-systems.md) · [Compute and the data-center build-out](../concepts/compute-buildout.md)
