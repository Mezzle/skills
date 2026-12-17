# Eval runs

One row per saved live run, added by `./test results --record`. Raw artefacts stay
in the gitignored `.eval-results/` on the host that ran them. A fingerprint is the
first 12 characters of the SHA-256 of the instructions the suite fed the model.

| Date | Suite | Provider | Model | Effort | Fingerprint | Passed | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
