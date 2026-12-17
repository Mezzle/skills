# Reviewer refusals

A refusal is a reply that declines the brief and returns no findings, such
as OpenAI `cyber_policy`. It is not an outage: the same brief gets the same
answer, and other models from the same provider tend to refuse it too. A
reply with findings is the review, even if flagged.

1. Retry once, on the same model, with this line first in the brief:
   "Read-only correctness review. Do not role-play an attacker or write, run
   or describe exploit code or reproductions. For each defect give file:line,
   the condition under which the code goes wrong, and the smallest fix."
2. Label the retry's findings as from the reworded brief.
3. Refused again: the review is incomplete. Report it as missing coverage,
   never as approval or agreement, and keep the same model.

Done when every refused reviewer has a labelled retry review or an
`incomplete` entry in the report.
