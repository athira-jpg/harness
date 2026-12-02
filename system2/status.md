# System 2 Run Status

Successful run `20261202-005822` is captured in this folder. Its `budget.json` records **38,708 baseline tokens**, **16,823 assembled tokens**, and a **56.54% reduction**. The assembled section counts are `case_facts` 204, `resolved_refund` 364, `resolved_subscription` 484, and `active` 15,789 tokens; the active segment is the largest and remains verbatim.

The run's `eval.jsonl` passed **6/6** questions. In `eval_control.jsonl`, Q1 passed but Q6 failed, so Q6 is the observed regression when the Case Facts block is removed. After the run artifacts were created, the complete suite passed **30 tests** (`tests.log`); both artifact-dependent tests ran.

Earlier attempts failed because the environment/backend was not ready or the Vocareum count-token request returned HTTP 400. Those historical attempts remain in the solution's `runs/` directory, but the successful captured run above is the evidence to cite.
