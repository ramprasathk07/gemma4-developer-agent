# 03: Gate agent, reproduce, edit, check (`gate_fast` public 0.18)

My best public score. Built on 13–14 Nov 2026.

**The problem it attacks.** Two failure modes dominated the traces:

- **Wrong fix in the right file.** The model talks itself into its first fix and submits it.
- **Broken tool calls.** Gemma often closes a tool-call string with a backtick or quote, the parser drops `old_string`,
  and the model repeats the broken call. In one public bundle 62 of 110 `edit_file` calls arrived broken.

**Approach: let the shell, not the model, judge the fix.** The agent writes a repro script in `/tmp` that fails for
the reason the issue gives. Right after its edit it always runs one command that executes the script and, if it
fails, saves the patch, **reverts the repository** and prints `REJECTED`. The model then has to write a *different*
second fix (another branch, the caller instead of the callee, or where the value is first produced) instead of
defending the first. After a second rejection it re-applies the closest patch and submits, so a run never ends empty.
The prompt also spells out the tool-call delimiters and bans backticks, which cut broken edits from 62 of 110 to 1
of 61.

**How the notebook builds variants.** I started from the strongest measured base for this protocol and changed it only
through `swap()`, an exact replacement that asserts the old text occurs exactly once. If the base ever changes, the
build fails instead of silently producing a different prompt. The last cell prints every variant's prompt diff
against the base. Set `VARIANT` and run all cells; `EXPORT_ALL_VARIANTS = True` writes every zip.

## Bundles

Unpacked in `bundles/`, each with `LICENSE.txt` and a `NOTICE.txt` listing its changes. All pass the organizers'
validator and compiler (`../../tools/verify_bundle_official.py`).

| Bundle | Idea | Model | Calls / min / cmd timeout | Temp |
|---|---|---|---|---|
| `gate_fast` | Locate in two calls (one multi-pattern `git grep`, one `sed` of the function plus its test), edit by call 12, fix twins and siblings together, short thoughts, 5 tools, 60 s timeout so a hung command costs one minute. **Scored 0.18**; byte-identical to the scored zip. | 31B | 28 / 8 / 60 s | 0.2 |
| `gate_fast_t10` | Same, with Gemma's default sampling, to test whether more variety helps | 31B | 28 / 8 / 60 s | 1.0 |
| `gate_graph` | Same, plus the two safe graph tools. Measured effect on solved tasks was nil (34 vs 32 of 68), so kept as a side arm | 31B | 28 / 8 / 60 s | 0.2 |
| `gate_g3` | Same, plus six lines for Google-style repos, inferred from the scorer's source (`g3doc`/`google3` pruned, `*_test.py` files, `fake_gfile`): test file next to the source, copy the test's import line, keep 2-space indentation, use the issue's exact new names | 31B | 28 / 8 / 60 s | 0.2 |
| `lean_g3` | The other end of the design space: same conventions in 2,600 characters instead of 9,300, one check, no revert | 31B | 28 / 8 / 60 s | 1.0 |
| `small_e4b` | `gate_g3` on the small model for the small-model prize. E4B used only ~72 s of 8 minutes and failed by submitting early, which is what check-and-revert counters | E4B | 40 / 5 / 60 s | 0.2 |
| `public_v7` | The base, kept as a control | 31B | 34 / 8 / 60 s | 0.2 |

## Result and what it taught me

**`gate_fast` scored 0.18**, my best public score, but only one task above the baselines: inside run-to-run noise.
The revert step is also a new way to fail. On unfamiliar private repos a repro can fail for the wrong reason (odd
imports, stub modules) and undo a correct fix. That trade-off is why the [final submission](../../final_submission/)
is the conservative budget-aware agent that never reverts.

The Google-style rules in `gate_g3` and `lean_g3` are an inference from code, never measured on hidden tasks.

*Builds on:* prvsiyan's V7 bundle and measurements (*Gemma and the Unclosed Quotation*, *Gemma and the Dress
Rehearsal*, Apache-2.0), derived from agent v24 by Muhammed Idris bin Yacoob.
