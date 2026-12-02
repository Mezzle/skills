# Anthropic Cyber Verification Program

The Cyber Verification Program (CVP) is Anthropic's access programme for
verified security work. Like Blue, it is access, not a model identity or a
guarantee of better findings. Unlike Daybreak, it is account-level: there is no
per-request selector, and no documented response field shows it.

## Tiers and models

- **Defense Access:** "security operations, incident response, malware
  analysis, detection engineering, and vulnerability triage and validation".
  The only tier open to individuals (Pro, Max, Ultra). Internal use only by
  default; external use needs separate approval.
- **Red Team Access** (exploit development, penetration testing, offensive
  tooling) and **Specialized Access** are organisation-only.
- CVP applies per model: the models that support relaxed cyber safeguards.
  The docs name Mythos 5.2, Mythos 5.1, Opus 5.5 and Sonnet 5.5 "and future
  models". The claude.ai picker on an enrolled account (observed 2 December
  2026) also badges Opus 5, Opus 4.8, Opus 4.7 and Sonnet 5 "CVP: Defense
  Access", and leaves Fable, Haiku 5.5, Opus 4.6, Sonnet 4.6 and Opus 3 on
  standard safeguards. On an enrolled account a covered model always runs under
  CVP; there is no standard treatment to select.
- Fable 5.2 is the same underlying model as Mythos 5.2 without CVP. For
  security review on an enrolled account, configure Mythos, not Fable.

Under Defense Access, keep validation to regression checks and safe local
fixtures. Exploit development and penetration testing are Red Team work.

## Route

Access follows the model: on an enrolled account, every covered model runs
under CVP, with nothing to select per request. (Daybreak instead selects per
request; see [Daybreak access](daybreak.md).) Enrolment belongs to the
Anthropic account a route signs in with. Repository
configuration (`access_program: cvp_defense`) expresses intent that the
configured Claude route runs on an enrolled account; it cannot enrol one.
A route on another account, or a Claude model served through another provider,
gets no CVP treatment from this account.

- **Claude Code:** no flag or setting selects CVP; the model choice is the
  only route setting. Claude Code's model docs do not list Mythos; check it is
  offered before configuring it.
- **T3 delegates:** Claude catalogue models (for example `claude-mythos-5-2`)
  expose only `effort`; set the model, not a programme. The child gets CVP only
  if its Claude provider signs in with the enrolled account.
- **API keys:** from 15 December 2026, Defense Access disallows static or
  long-lived credentials, including API keys. Claude Code, Console and
  claude.ai use OAuth.

## Evidence

No response field shows CVP, so the evidence is the model that actually ran.
Mythos "is available to vetted cyberdefenders and life scientists through our
trusted access programs", so a review Mythos completed proves the account's
access.

- `verified CVP`: the model that ran the review, read from the session's model
  ID or transcript, is Mythos, with no fallback to another model, on the route
  `cvp_defense` names as the enrolled account. Record the model ID. Mythos
  alone does not distinguish CVP from the life-sciences programme; the
  account's configuration does.
- `unverified`: another covered model ran it (Opus or Sonnet, which enrolled
  and unenrolled accounts both reach), the model that ran is unknown, or the
  route's account is not the configured one. Record "CVP Defense configured"
  and the model.
- Not evidence: a Mythos entry in a model catalogue, or the configured model
  name when the model that ran is unknown.

The claude.ai model picker badges covered models "CVP" and the Verification
Portal (portal.anthropic.com, Programs) shows application status; the user
checks these, not the reviewer.

`require_blue` cannot be met by CVP. Use `require_blue: false` with
`cvp_defense`.

## Refusals and model fallback

Classifier blocks still happen for allowed security work. On cyber-flagged
requests from Fable, Opus 5.5 or Sonnet 5.5, Claude Code re-runs the request on
an older model (Opus 4.8 or Sonnet 5) and stays there until `/model` changes
it; a transcript notice records the switch. With the ask-first setting,
non-interactive and SDK runs end the turn with a refusal, and a subagent fails
with `Agent terminated early due to an API error`.

Undocumented: how Mythos behaves when blocked, and whether enrolment changes
the fallback. On Mythos, a missing fallback notice does not show the request
went unblocked; check the model that actually ran.

- Treat a fallback as a refusal of the selected model. Opus 4.8 and Sonnet 5
  are still CVP-covered, but they are not the selected model. Record the
  model that actually ran; its findings are not a pass on the selected route.
- Then follow the standard-route retry in [SKILL.md](../SKILL.md), on the
  model selected for the initial review (after any explicit user override).
  Claude Code stays on the fallback model, so switch back with `/model` or
  start a fresh session on that model, and check the model that ran the retry.
- Report a remaining block as `incomplete` with the model, the notice or error,
  and the user's fix: the false-positive form at
  claude.com/form/cyber-block-false-positive-report-cvp-rejection-appeal.

## Conditions

- Data retention is mandatory for enrolled accounts; zero data retention is not
  available to individuals. All traffic under the grant is retained and
  monitored. Check that the code under review may be sent on those terms.
- Individual access is personal: no shared sign-ins or sessions.
- From 15 December 2026: phishing-resistant MFA (security key, passkey or
  smartcard).

Sources (checked 2 December 2026):

- [Cyber Verification Program](https://support.claude.com/en/articles/14604842-cyber-verification-program)
- [CVP security requirements](https://support.claude.com/en/articles/17202708)
- [Data retention for covered models](https://support.claude.com/en/articles/15425996)
- [Expanding the Cyber Verification Program](https://www.anthropic.com/news/cyber-verification-program)
- [Claude Mythos](https://www.anthropic.com/claude/mythos)
- [Claude Code model configuration: automatic fallback](https://code.claude.com/docs/en/model-config)
