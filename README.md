# Gemma 4 Developer Agent: Kaggle silver medal (154th of 7,142)

A coding agent for Google's **Gemma 4 Developer Agent Competition** on Kaggle, built only from configuration: one Gemma 4 31B
agent, a system prompt, sampling settings and a per-task budget. This repository is the record of how I got there: six
approaches, what each one taught me, and why the agent I shipped is the conservative one rather than my best public score.

| | |
|---|---|
| Competition | Google: The Gemma 4 Developer Agent Competition (Kaggle, closed 2 Dec 2026) |
| Result | **154th of 7,142 teams, silver medal** |
| Final agent | One `gemma-4-31b-it-qat-w4a16-ct` agent, 28 tool calls and 8 minutes per task |
| Public leaderboard of the final notebook | 0.17 (10 of 58 public tasks) |

## The challenge in one minute

- Each task is a real Python repository at an old commit plus the text of an issue. The agent works in a sandbox with
  shell, read and edit tools, and its `git diff` is applied to a fresh copy that runs **hidden tests**. Pass or fail, no
  partial credit.
- A submission is not code. It is a zip of four text files read by Google's Agent Development Kit (ADK):
  `agent.yaml` (model and tools), `prompts/system.md` (instructions), `configs/sampling.yaml` (generation settings) and
  `eval_config.yaml` (budgets). Skills, sub-agents and LoRA adapters were also allowed.
- Kaggle serves the model with vLLM on 4x L4 GPUs (32k context) and runs about 120 hidden tasks **one after another**.
  Going past **12 hours** voids the whole submission. The public board uses 58 tasks; the private board uses the rest.
- One submission per day. The same files re-run score anywhere from 7 to 13 of 58 tasks, so a single score says little.

## How I got there

| # | Approach | Public | What it taught me |
|---|---|---|---|
| 0 | **Read the scorer before writing a prompt.** Installed the official wheelhouse and read its source, then the forum's published measurements (337 threads, 66 notebooks). | - | Rules not in the docs: `submit_patch` stores a snapshot, an unsubmitted tree is still graded, output is cut at 5,000 chars, `{braces}` break the prompt, compaction at 14,336 tokens. Every later prompt is built around them. |
| 1 | [**Contract-first prompt**](experiments/01-contract-anytime/). The issue's exact names and strings are the spec; list them first, then one rule per measured failure mode. Offline validator and deterministic zips. | 0.15 | Within noise of the baselines. One score cannot rank two prompts. |
| 2 | **Calibrate against strong baselines.** Ran two well-documented community agents (a budget-aware call-schedule agent and an "LB 0.22" config) to find the real floor. | 0.17, 0.17 | Most 0.22 to 0.24 scores on the board were the lucky end of agents averaging 0.17 to 0.20. Measure noise first. |
| 3 | [**Config lab**](experiments/02-config-lab/). Five agents behind one switch: test-first, an AST `repo-graph` skill, host graph tools, contract-first, a control. | not submitted | The right file is open by call 2 to 3 in 84% of runs, so better localization was not the lever. Skill bundles kept scoring a silent 0.00. |
| 4 | [**Gate agent**](experiments/03-gate-agent/). Repro script, edit, then one command that **reverts the patch if the repro fails** and forces a different second fix. Plus Google-style (`gate_g3`) and small-model (`small_e4b`) variants. | **0.18** (`gate_fast`) | Best public score, but one task above the baseline: inside noise. The revert step is also a new way to lose a correct fix. |
| 5 | [**Rehearsal**](experiments/04-rehearsal/) and [**GPU lab**](experiments/05-gpu-lab/). Dry runs on 4x L4, LoRA probe, paired local eval, rejection-sampling fine-tuning. | not run (no GPU) | Helpers unit-tested on CPU; the GPU stages are the next step, not a result. |
| 6 | [**Final pick: the budget-aware agent.**](final_submission/) Chosen by robustness and average, not by the single best draw. | 0.17 | **Silver, 154th of 7,142** on the private board. |

## The final approach: a budget-aware single agent

[`final_submission/`](final_submission/) holds the notebook and the four files it writes:

| File | Content |
|---|---|
| [`agent.yaml`](final_submission/bundle/agent.yaml) | Gemma 4 31B (int4 QAT) and the built-in tools (the prompt forbids the three graph tools) |
| [`prompts/system.md`](final_submission/bundle/prompts/system.md) | Hard limits, a call plan, a five-step procedure and decision rules |
| [`configs/sampling.yaml`](final_submission/bundle/configs/sampling.yaml) | Temperature 0.2, top-p 0.95, thinking on (4,096 tokens) with thoughts kept |
| [`eval_config.yaml`](final_submission/bundle/eval_config.yaml) | 240 s per command, 28 tool calls, 8 minutes, 80 turns |

**The idea.** A small model cannot count its own tokens or watch the clock, and the harness warns only when 10 calls
are left. So the prompt carries its own schedule and the agent follows it:

```text
Calls 1-8: locate and read. Calls 9-12: edit. You MUST have edited a source file by call 12.
Calls 13-20: verify and correct.
Call 20 onward: no new exploration. Check, fix, submit.
```

Around that schedule: extract the spec from the issue before any tool call (exact names, messages, types, edge
cases); locate with one batched `git grep`; edit with short exact-match anchors and a Python heredoc fallback that
asserts the old text occurs once; verify with at most two calls on one named test file; then `git diff` and
`submit_patch`. Decision rules cover the stalls: take the most literal reading, edit where the wrong behaviour is
produced, and never conclude that nothing needs to change.

**Why it worked on the private tasks.** The public board could not separate it from `gate_fast` (one task apart), so
I chose on how each agent fails on code it has never seen:

- **It always leaves a patch.** The harness grades the working tree even if the run dies, and forum data showed
  forcing an edit by call 12 cut "never edited" runs from 38% to 12%. A wrong edit can still be fixed; pure reading
  scores zero.
- **It never throws work away.** The gate agent reverts any patch whose repro fails. On unfamiliar private repos a
  repro can fail for the wrong reason (odd imports, stub modules) and undo a correct fix. Here, an edit that exists counts.
- **It gives slow code room.** 240 s per command against my 60 s, so a slow import or test in an unknown repo is not
  cut off mid-check.
- **It fits the 12-hour cap.** 28 calls and 8 minutes per task kept the full ~120-task run inside the limit; going over
  voids the submission.
- **It has fewer rules to misread.** Thinking on with thoughts kept (the largest measured effect, about 2x solved
  tasks), low temperature, and a short procedure. Every extra rule is implicitly tuned on the public repos.

The prompt and budgets come from the community budget-aware agent by flexonafft (adapted from matterhorn3838's
*SuperAgent*, see [Credits](#credits)); my part was the evaluation that singled it out and the call to ship it over my
own higher-scoring variant.

The unpacked bundles under `experiments/03-gate-agent/bundles/` are exactly what was (or would have been) uploaded.
`gate_fast` is byte-identical to the bundle that scored 0.18.

## Repository layout

```
final_submission/            notebook that won silver + the four files it writes
experiments/
  01-contract-anytime/       first own prompt (notebook + bundle)
  02-config-lab/             five variants, repo-graph skill
  03-gate-agent/             reproduce/edit/check agent, 7 unpacked bundles
  04-rehearsal/              GPU dry run on public tasks
  05-gpu-lab/                LoRA probe, local eval, RFT training, packaging
tools/verify_bundle_official.py   organizers' validator + compiler on CPU
```

## Reproduce

**Build the final zip.** Import `final_submission/gemma-4-budget-aware-coding-agent-v2.ipynb` into Kaggle (accelerator
none, internet off) and run all cells; it writes `/kaggle/working/submission.zip`. Locally, run it in Jupyter with
`GEMMA_OUTPUT_ROOT` set to an output folder (needs `pyyaml`). The zip's SHA-256 depends on the zlib build; its contents
do not.

**Check a bundle with the organizers' own code (CPU, no model).** The wheels come from the competition's wheelhouse
dataset; the script takes a zip or an unpacked bundle folder.

```bash
python -m venv adkvenv && adkvenv/Scripts/pip install "google-adk==1.36.1" litellm pyyaml
kaggle datasets download metric/gemma-4-developer-agent-wheelhouse -f adk_submission-0.2.13-py3-none-any.whl
kaggle datasets download metric/gemma-4-developer-agent-wheelhouse -f adk_eval_core-0.1.0-py3-none-any.whl
kaggle datasets download metric/gemma-4-developer-agent-wheelhouse -f swegemma-0.2.11-py3-none-any.whl
adkvenv/Scripts/pip install --no-deps *.whl
adkvenv/Scripts/python tools/verify_bundle_official.py final_submission/bundle
```

## Lessons

1. **Measure the noise before the idea.** Identical files moved by about 1.5 to 2 tasks per run. Choose finals by the
   mean over several runs and by risk, never by the luckiest single score.
2. **The harness matters more than the model.** Models far stronger than Gemma gained only 4 to 5 of 124 tasks in this
   harness. Budgets, tool-call parsing and the 12-hour cap decided more than prompt wording.
3. **Read the scorer's source.** Snapshot semantics of `submit_patch`, output cut at 5,000 characters, `{braces}` read as
   template variables, context compaction at 14,336 tokens: none of it was in the rules, all of it shaped the prompt.
4. **Keep it to one plain agent.** Every measured pipeline, reviewer agent and skill bundle in the competition did worse
   than a single agent, and several scored 0.00 without an error.
5. **Make the build fail loudly.** Validators that reject broken bundles, asserted exact replacements and deterministic
   zips meant no daily slot was lost to a packaging error.

## Credits

- Final notebook: flexonafft, *Gemma 4 | Budget-Aware Coding Agent v2*, adapted from matterhorn3838,
  [*Gemma 4 SuperAgent*](https://www.kaggle.com/code/matterhorn3838/gemma-4-superagent), which builds on the official
  sample submission.
- Gate agent base: prvsiyan's V7 bundle (*Gemma and the Unclosed Quotation*, *Gemma and the Dress Rehearsal*,
  Apache-2.0), derived from agent v24 by Muhammed Idris bin Yacoob (`muhammedidris28/gemma4-agent-runs`, Apache-2.0).
  Each bundle's `NOTICE.txt` lists the changes.
- The many competitors who published measurements in the Kaggle discussion forum.

## License

Apache-2.0, see [LICENSE](LICENSE). Bundles derived from Apache-2.0 work keep their own `LICENSE.txt` and `NOTICE.txt`.
