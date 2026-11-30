# Eval fixtures

Frozen eval inputs. Real pipeline runs delete inbox captures and edit the vault, so the
evals never read either. Do not update these to match the live vault; add or change a
fixture only together with the case that needs it.

| Folder | Contents | Restored from |
|---|---|---|
| `triage/` | the 35 raw captures, before the first real Triage run | `825febb^` |
| `enrich/` | Triage output, content notes, pending facts, rejected links, before the first Enrich apply | `39b15d4^` |

Prompts, agent instructions, schema, taxonomy, and templates stay live: they are what the
evals test. `tools/tests/test_eval_fixtures.py` checks the fixtures offline.
