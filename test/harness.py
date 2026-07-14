"""harness.py -- V1/V2/V4: gated pass/fail, non-gated skip, unreachable fail-open, minimal payload."""
import json, os, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from src.plugin import evaluate, should_gate
from test.mock_server import make_server, _H

fails = 0
def check(n, c):
    global fails
    print(('PASS ' if c else 'FAIL ') + n)
    if not c: fails += 1

def main():
    srv = make_server(); port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    time.sleep(0.2)
    base = 'http://127.0.0.1:%d/' % port

    # non-gated task -> skipped
    r = evaluate({'title': 'refactor utils', 'type': 'chore', 'tags': ['cleanup']}, base)
    check('V2 non-gated task skipped', r['gated'] is False)

    # gated (by tag) pass
    r = evaluate({'title': 'ship v2 to prod', 'type': 'task', 'tags': ['deploy']}, base + '?mode=pass')
    check('V1 gated pass -> ok message', r['gated'] and r['level'] == 'ok' and 'PASS' in r['message'])

    # gated (by type) fail -> warning (not block)
    r = evaluate({'title': 'publish release', 'type': 'publish', 'tags': []}, base + '?mode=fail')
    check('V2 gated fail -> warning (not blocked)', r['level'] == 'warning' and 'FAIL' in r['message'])

    # V4: payload sent is short + generic (no full content/secrets)
    sent = r['payload_sent']
    check('V4 payload minimal (<=120 chars, only summary+type)',
          set(sent.keys()) == {'task_summary', 'task_type'} and len(sent['task_summary']) <= 120)
    print('     payload_sent:', json.dumps(sent))

    # unreachable endpoint -> fail-open warning, no crash
    r = evaluate({'title': 'deploy thing', 'type': 'deploy', 'tags': []}, 'http://127.0.0.1:1/')
    check('V2 unreachable -> fail-open warning', r['level'] == 'warning' and 'unreachable' in r['message'])

    # V3: malformed response (endpoint returns JSON but no boolean 'pass' field) -> fail-open warning
    r = evaluate({'title': 'deploy other thing', 'type': 'deploy', 'tags': []}, base + '?mode=malformed')
    check('V3 malformed response -> fail-open warning', r['level'] == 'warning' and 'malformed' in r['message'])

    srv.shutdown()
    print('PLUGIN TEST:', 'ALL PASS' if fails == 0 else ('%d FAIL' % fails))
    sys.exit(0 if fails == 0 else 1)

if __name__ == '__main__':
    main()
