# 04: Rehearsal, watch a bundle run before submitting (never run)

**The problem it attacks.** With one submission a day, a bundle that silently breaks (zero tool calls, empty
patches, broken edit calls) wastes a day and tells you nothing. I wanted to see the agent behave before spending a
slot.

**Approach.** On Kaggle with **GPU L4 x4** (same hardware as the scorer) the notebook installs the official
wheelhouse, serves Gemma 4 31B with the scorer's vLLM settings, and runs each bundle in `ARM_ORDER` (default
`gate_g3`, `lean_g3`, embedded in the notebook) on `TASK_IDS`, one task at a time. Per task it prints time taken,
empty patches, zero-call runs and broken edit calls. Total budget is about 1.6 hours.

**How to use.** Attach the competition data, the wheelhouse dataset and the Gemma 4 model, set accelerator to GPU
L4 x4, run all cells. Submit a bundle only if it shows no zero-call runs and no empty patches.

**Limits.** The six tasks are FastAPI and Rich, so it cannot test the Google-style rules in `gate_g3`. It answers
"does the agent do what the prompt says?", not "how will it score?".

## Status

Never run: no GPU was available. It is the next step, not a result.

*Builds on:* prvsiyan's *Gemma and the Dress Rehearsal* notebook (Apache-2.0), with four spots changed.
