# Changelog

Each version is a git tag on `main`. Release notes are on GitHub Releases.

## v0.1.1 (unreleased)

From the first outside install.

- **Install: the agent runs every step.** The user only approves permission prompts ("allow once"). Before, the agent
  sometimes gave the user long hook commands to type, and a pasted line break or curly quote broke them.
- **Install: budgets agreed at install.** Step 5 measures each always-loaded file and proposes its size + 1,000 B,
  rounded up to the next 500, for the user to confirm. The Claude Code adapter no longer hardcodes `MEMORY.md=5500`,
  which put a larger existing `MEMORY.md` over budget on day one.
- **`kb_health.py`: the memory-drift check takes the KB's own folder name.** It used to assume `kb/`, so an install
  in a different folder got false drift findings.

## v0.1.0 (2026-11-25)

First public release: `CHARTER.md`, `METHOD.md`, `INSTALL.md`, `template/`, `skills/memory-health/`, and adapters for
Claude Code and OpenClaw.
