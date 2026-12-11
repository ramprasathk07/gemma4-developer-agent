# 05: GPU lab, LoRA probe, local eval, RFT training (never run)

**The problem it attacks.** Prompt changes moved results by a task or two, inside noise. Fine-tuning Gemma 4 31B with
a LoRA adapter was the one route whose upside was unknown. But the forum evidence was bad: the scorer's patched vLLM
0.19.1 registers each decoder layer twice and the second registration resets adapter weights, and several LoRA
submissions scored 0.00. So the lab proves the adapter has an effect before anything else is spent on it.

**Approach.** Runs on Kaggle **GPU L4 x4** or one 48 GB GPU (such as an A6000). Set `STAGE` and run all cells, one
stage per session.

| `STAGE` | What it does | Why |
|---|---|---|
| `probe` | Serves random-noise adapters on the scorer's exact vLLM build and checks whether outputs change. If not, reads vLLM's debug log for the aliased layer names and retries with the adapter tensors duplicated under those names. Also measures the slowdown. Verdict in `lab/lora_probe.json`. | **If LoRA has no effect, stop here.** No point training an adapter the scorer resets. |
| `eval` | Runs bundles (`EVAL_BUNDLES`) on `EVAL_MAX_TASKS` public tasks with the official harness for `EVAL_SEEDS` seeds, then prints a paired win/loss table with a sign test. | Ranks variants without spending daily submissions; solved runs become training data. |
| `train` | Rejection-sampling fine-tuning on the agent's own solved trajectories: traces converted to chat with the harness's exact tool schemas, loss only on the agent's thoughts and tool calls, QLoRA rank 16 on an unquantized 31B checkpoint. Needs internet on. | Teaches the model its own successful behaviour in this exact harness. The int4 competition checkpoint cannot be trained. |
| `package` | Converts the adapter to the scorer's key layout, checks shapes, adds it to `PACKAGE_BASE_BUNDLE` (default `gate_fast`), runs the official validator, serves it, and refuses to write `submission_lora.zip` if the adapter does not change outputs. | A silent no-op adapter would waste a slot and add 15–20% time per call. |

## Status

The pure helpers (key normalization, alias handling, shape checks, trace conversion, loss masking, packaging) were
unit-tested offline on CPU. The GPU stages were never run: no GPU was available. It is the next step, not a result.
