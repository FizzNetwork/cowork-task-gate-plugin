"""
gate_client.py -- thin network client. NO scoring/gating logic. Only calls the endpoint and
reads {pass, score, message}. Fail-open: on unreachable/malformed/timeout it returns a warning
verdict (never raises, never silently blocks).
"""
from __future__ import annotations
import json
import urllib.request
import urllib.error


def gate(endpoint_url: str, task_summary: str, task_type: str, timeout: float = 3.0) -> dict:
    """POST {task_summary, task_type} -> normalise to {pass, score, message, ok}.
    ok=False marks a fail-open result (endpoint problem) so the caller can warn."""
    payload = json.dumps({'task_summary': task_summary, 'task_type': task_type}).encode()
    req = urllib.request.Request(endpoint_url, data=payload,
                                 headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = json.loads(r.read() or b'{}')
    except Exception:
        return {'pass': True, 'score': None, 'message': 'gate endpoint unreachable -- warning only', 'ok': False}
    if not isinstance(body, dict) or not isinstance(body.get('pass'), bool):
        return {'pass': True, 'score': None, 'message': 'gate endpoint returned malformed response -- warning only', 'ok': False}
    return {'pass': body['pass'],
            'score': body.get('score'),
            'message': body.get('message', ''),
            'ok': True}
