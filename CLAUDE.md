# How to work on this project

Hama.Provider is a custom metadata provider for Plex. What it covers is in `README.md`.

Python, standard library only so far. Tests: `python -m unittest`.

## Where things go

Write each rule in one place, next to what it's about, and link to it from elsewhere. Add a file only when there's something to put in it:

- Product decisions: `docs/spec/<topic>.md`, one file per area of the product, with a short `SPEC.md` that links to each.
- Open work: `TODO.md`.
- Rules for one folder only: a few lines in that folder's `CLAUDE.md`.

## Rules

- When behavior or a decision changes, update its doc in the same commit.
- When an AI makes the same mistake twice, add a test or lint check that catches it, or else a rule where it would have seen it.
- Never put passwords, API keys or personal details in docs or rule files.
- A change is done when its tests pass and code-reviewer has no "Must fix" items.

## Reviewers

Agents in `.claude/agents/` check a finished change with fresh eyes. Each one's description says when to use it. Run the ones a change needs
side by side, fix what they found, then run docs-keeper last, before the commit.

Give each agent the specific files and goal: they don't see the conversation. Check their reports before acting on them; they can be wrong.

@.claude/pstack-models.md
