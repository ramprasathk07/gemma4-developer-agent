# 01: Contract-first prompt (public 0.15)

My first own agent, submitted on 10 Nov 2026.

**The problem it attacks.** Hidden tests are written from the issue, and they check names, messages and types
exactly. Agents that paraphrased the issue fixed the right bug and still failed the test.

**Approach.** Treat the issue as a contract. Before any tool call the agent lists the issue's exact names, error
messages and types, then follows one prompt rule per failure mode the community had measured:

| Failure mode | Rule |
|---|---|
| Wrong names or strings | List them first; for a title-only issue, the title's words are the API names |
| Feature not registered | Copy the closest sibling, including `__init__`, `__all__` and dispatch tables |
| Only one of two code paths fixed | Change sync and async twins together |
| `edit_file` fails on escapes and docstrings | Short exact-match anchors, real characters, a Python heredoc after two failures |
| Context overflow | Ranged reads of at most 120 lines, `head`/`tail` on everything |
| Lost edits after `submit_patch` | Submit once, last, after all edits (the harness stores a snapshot) |
| Time sinks | One check, one repair, hard stop from call 20 or under 90 s left |

**Controlled test.** I held the configuration fixed to the best-evidenced public setup (public 0.24) so any score
difference would come from the prompt alone:

| Setting | Value |
|---|---|
| Model | `gemma-4-31b-it-qat-w4a16-ct`, six tools (no graph tools) |
| Sampling | temperature 1.0, top-p 0.95, top-k 64, thinking 4,096 tokens, thoughts kept |
| Budget | 240 s per command, 28 calls, 8 minutes, 80 turns |
| Prompt | `contract_anytime_v1`, about 5,100 characters |

**Tooling I built here and used for the rest of the competition.**

- An offline validator: the scorer's rules (allowed model, built-in tools only, no braces, no directory entries, size
  limits) plus my own policy rules (31B, thinking on, at most 8 minutes and 30 calls). It is fed broken bundles first
  and must reject them.
- A deterministic zip writer (sorted entries, fixed timestamps), so the same files always give the same archive.
- A 12-hour time-budget printout, and an optional smoke test for an interactive 4x L4 session.

## Files

- `gemma4_agent_submission.ipynb`: builds and checks `submission.zip`. `VARIANT` picks `contract_anytime_v1` or the
  reference prompt as a control (checked against its published SHA-256).
- `bundle/`: the four files that were submitted.

## Result and what it taught me

**0.15 public**, within noise of the baseline. One score cannot rank two prompts, so before trying more ideas I needed
to know how noisy the board was. That led to calibrating against strong baselines, then to
[the config lab](../02-config-lab/).

*Builds on:* the v24 configuration by Muhammed Idris bin Yacoob (Apache-2.0).
