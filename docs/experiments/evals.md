# Eval runs

One row per suite and provider, counting the latest attempt at each case, added by `./test results --record`. Raw artefacts stay
in the gitignored `.eval-results/` on the host that ran them. A fingerprint is the
first 12 characters of the SHA-256 of the instructions the suite fed the model.

| Date | Suite | Provider | Model | Effort | Fingerprint | Passed | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-17 | security-review | codex | default | default | `1620c6909009` | 7/7 | PASS |
| 2026-12-17 | pr-workflow | codex | default | default | `e53e4e091295` | 6/6 | PASS |
| 2026-12-17 | review-loop | codex | default | default | `854f3e150b20` | 7/7 | PASS |
| 2026-12-20 | security-review | claude | opus | high | `8ca00945f3a6` | 8/8 | PASS |
| 2026-12-20 | security-review | codex | default | default | `8ca00945f3a6` | 8/8 | PASS |
| 2026-12-20 | pr-workflow | claude | opus | high | `2371f7be86be` | 7/7 | PASS |
| 2026-12-20 | pr-workflow | codex | default | default | `2371f7be86be` | 7/7 | PASS |
| 2026-12-22 | pr-workflow | claude | opus | high | `87fbde45cbe0` | 8/8 | PASS |
| 2026-12-22 | pr-workflow | codex | default | default | `87fbde45cbe0` | 8/8 | PASS |
| 2026-12-22 | pr-workflow | claude | opus | high | `a341a600257d` | 11/11 | PASS |
| 2026-12-22 | pr-workflow | codex | default | default | `a341a600257d` | 11/11 | PASS |
| 2026-12-22 | pr-workflow | claude | opus | high | `345912aef1ab` | 10/10 | PASS |
| 2026-12-22 | pr-workflow | codex | default | default | `345912aef1ab` | 10/10 | PASS |
| 2026-12-22 | review-loop | claude | opus | high | `20f77f23ade1` | 14/14 | PASS |
| 2026-12-22 | review-loop | codex | default | default | `20f77f23ade1` | 14/14 | PASS |
| 2026-12-22 | pr-workflow | claude | opus | high | `45ffd45c49b4` | 11/11 | PASS |
| 2026-12-22 | pr-workflow | codex | default | default | `45ffd45c49b4` | 11/11 | PASS |
| 2026-12-22 | pr-workflow | claude | opus | high | `ee26b07fdf86` | 11/11 | PASS |
| 2026-12-22 | pr-workflow | codex | default | default | `ee26b07fdf86` | 11/11 | PASS |
| 2026-12-23 | pr-workflow | claude | opus | high | `886cd7b045d6` | 11/11 | PASS |
| 2026-12-23 | pr-workflow | codex | default | default | `886cd7b045d6` | 11/11 | PASS |
| 2026-12-23 | pr-workflow | claude | opus | high | `a3dce1519e15` | 11/11 | PASS |
| 2026-12-23 | pr-workflow | codex | default | default | `a3dce1519e15` | 13/13 | PASS |
