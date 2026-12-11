# 02: Config lab, five agents behind one switch (not submitted)

Built on 12 Nov 2026.

**The problem it attacks.** With one submission a day and a noisy board, rewriting the notebook for every idea was
slow and error-prone. I wanted every idea built, validated and compiled the same way, so the only thing that changes
is the agent.

**Approach.** One variable selects among five complete agents. Set `VARIANT` and run all cells; every variant is
validated on every run. `EXPORT_ALL_VARIANTS = True` also writes `variants/<name>.zip` as input for the
[GPU lab's](../05-gpu-lab/) `eval` stage.

| `VARIANT` | Idea | Why |
|---|---|---|
| `v2_test_first` (default) | Rank files by identifier hits in one grep, read the module's existing tests, write and run a `/tmp` repro, first edit by call 8, up to three edit-and-run rounds, then a diff-against-contract review | Most misses were "right file, wrong fix"; existing tests show how hidden tests will call the code |
| `v3_graph_skill` | `v2` plus a `repo-graph` skill: a standard-library AST code graph that ranks files and definitions, their callers and the tests that reference them | Runs in the sandbox via `run_skill_script`, outside the 28-call budget |
| `v4_harness_graph` | `v2` plus the host tools `get_code_neighbors` and `search_similar_code` | Same goal with no custom code; `get_code_subgraph` left out because its list argument can hang the scoring server |
| `v1_contract_anytime` | [Experiment 01](../01-contract-anytime/) | Control |
| `v24_reference` | The best-evidenced public prompt (0.24) | Control |

**The skill trick.** `run_skill_script` takes array arguments, which is what can freeze vLLM's Gemma tool parser. So
the agent writes its query to `/tmp/q` and calls the script with no arguments. The notebook self-tests the script on a
throwaway repository.

## Result and what it taught me

**Not submitted, on purpose.** Two pieces of evidence came in while it was being built:

- A failure analysis showed the right file is open by call 2 to 3 in 84% of runs. Better localization, the thing a
  code graph offers, was not where tasks were lost.
- Skill bundles kept scoring a silent 0.00 on the forum.

So the lever had to be the fix itself, not finding the file. That led to [the gate agent](../03-gate-agent/), which
judges every fix with a shell command.
