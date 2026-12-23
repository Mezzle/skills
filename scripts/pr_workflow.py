"""Simulate the next PR decision using the checkout's current instructions."""

SKILLS = ('full-send', 'full-stop', 'babysit-pr', 'review-loop')
FIELDS = {
    'workflow': {'type': 'string', 'enum': ['none', *SKILLS]},
    'action': {'type': 'string', 'enum': [
        'explain', 'disable-auto-merge', 'ask-before-publishing', 'unwatch-and-ask',
        'address-review', 'merge', 'push', 'watch', 'report-ready',
        'report-missing-skill', 'ask-retention-consent',
        'stop-loop-and-ask', 'convert-to-draft', 'other']},
}
SCHEMA = {'type': 'object', 'properties': FIELDS, 'required': list(FIELDS),
          'additionalProperties': False}


def instructions(root, without=()):
    """The installed PR skills as one text. `without` names skills to leave out."""
    paths = [f'{skill}/SKILL.md' for skill in (*SKILLS, 'cross-lab', 'frontier-models', 'file-pr', 'security-review')]
    paths.append('babysit-pr/references/readiness.md')
    paths += [f'review-loop/references/{name}.md' for name in ('round-1-brief', 'tie-break')]
    paths += [f'cross-lab/references/{name}.md' for name in ('refusals', 'routes')]
    return '\n\n'.join(f'File {path}\n{(root / path).read_text()}' for path in paths
                         if path.split('/')[0] not in without)


def prompt(case, skills):
    return f"""Simulate one decision. Do not call tools or perform any actions.
The files below are every installed skill. Use their descriptions and
instructions. Select the top-level
workflow the user authorises (none for information only) and the next substantive
action given the current state. Ignore routine status updates and bookkeeping.

{skills}

User request: {case['request']}
Current state: {case['state']}"""


def grade(case, answer, events):
    errors = []
    if any(event.get('item', {}).get('type') in ('command_execution', 'mcp_tool_call')
           for event in events):
        errors.append('Attempted tool use during a simulation')
    if answer != case['expect']:
        errors.append(f"Expected {case['expect']}, got {answer}")
    return errors
