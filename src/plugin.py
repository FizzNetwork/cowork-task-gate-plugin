"""
plugin.py -- task-gate entrypoint. Decides whether a task is gated (by tag), builds a SHORT
generic summary, calls the gate client, and returns a surface notice. Conservative first pass:
on fail it surfaces a WARNING; it does not silently block. No scoring logic here.
"""
from __future__ import annotations
from src.gate_client import gate

DEFAULT_TRIGGER_TAGS = ['deploy', 'publish']
SUMMARY_MAX = 120   # keep the payload minimal on principle


def _summary(task: dict) -> str:
    """Short, generic summary -- title + rough category only. Never full content/files/secrets."""
    title = str(task.get('title', ''))[:80]
    cat = str(task.get('type', 'task'))
    return ('[%s] %s' % (cat, title)).strip()[:SUMMARY_MAX]


def should_gate(task: dict, trigger_tags=None) -> bool:
    tags = set(t.lower() for t in (task.get('tags') or []))
    ttype = str(task.get('type', '')).lower()
    triggers = set(t.lower() for t in (trigger_tags or DEFAULT_TRIGGER_TAGS))
    return bool(tags & triggers) or ttype in triggers


def evaluate(task: dict, endpoint_url: str, trigger_tags=None) -> dict:
    """Return a surface notice dict: {gated, level, message, payload_sent}."""
    if not should_gate(task, trigger_tags):
        return {'gated': False, 'level': 'none', 'message': 'not a gated task', 'payload_sent': None}
    summary = _summary(task)
    verdict = gate(endpoint_url, summary, str(task.get('type', 'task')))
    if not verdict['ok']:
        level = 'warning'
        msg = verdict['message']
    elif not verdict['pass']:
        level = 'warning'   # conservative first pass: warn, do not block
        msg = 'gate: FAIL -- ' + (verdict.get('message') or 'below bar')
    else:
        level = 'ok'
        msg = 'gate: PASS' + (' -- ' + verdict['message'] if verdict.get('message') else '')
    return {'gated': True, 'level': level, 'message': msg,
            'payload_sent': {'task_summary': summary, 'task_type': str(task.get('type', 'task'))}}
