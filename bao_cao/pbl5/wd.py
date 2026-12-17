#!/usr/bin/env python3
"""Điều khiển Firefox ẩn qua WebDriver (geckodriver) để chụp dashboard. Phiên lưu ở ~/ffwd_session.txt.
  wd.py new | nav URL | js 'return 1+1' | shot OUT.png [full] | alert accept|dismiss|text | size W H | quit"""
import json, os, sys, base64, urllib.request, subprocess, time
BASE = 'http://127.0.0.1:4444'; SESS = os.path.expanduser('~/ffwd_session.txt')


def call(method, path, body=None):
    req = urllib.request.Request(BASE + path, data=json.dumps(body if body is not None else {}).encode() if method != 'GET' else None,
                                 method=method, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())['value']
    except urllib.error.HTTPError as e:
        return {'error': json.loads(e.read())['value']}


def sid(): return open(SESS).read().strip()


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'new':
        try: urllib.request.urlopen(BASE + '/status', timeout=2)
        except Exception:
            subprocess.Popen(['geckodriver', '--port', '4444'], stdout=open(os.path.expanduser('~/geckodriver.log'), 'w'), stderr=subprocess.STDOUT, start_new_session=True)
            time.sleep(2)
        prof = os.path.expanduser('~/ffwd_profile'); os.makedirs(prof, exist_ok=True)
        v = call('POST', '/session', {'capabilities': {'alwaysMatch': {'browserName': 'firefox', 'moz:firefoxOptions': {'args': ['-headless', '-profile', prof]}}}})
        if 'error' in v: print(v); sys.exit(1)
        open(SESS, 'w').write(v['sessionId']); print('session', v['sessionId'])
        call('POST', f'/session/{v["sessionId"]}/window/rect', {'width': 1600, 'height': 1000})
    elif c == 'nav': print(call('POST', f'/session/{sid()}/url', {'url': sys.argv[2]}))
    elif c == 'js':
        v = call('POST', f'/session/{sid()}/execute/sync', {'script': sys.argv[2], 'args': []}); print(json.dumps(v, ensure_ascii=False)[:1500])
    elif c == 'shot':
        full = len(sys.argv) > 3 and sys.argv[3] == 'full'
        v = call('GET', f'/session/{sid()}/' + ('moz/screenshot/full' if full else 'screenshot'))
        if isinstance(v, dict): print(v); sys.exit(1)
        open(sys.argv[2], 'wb').write(base64.b64decode(v)); print('ok', sys.argv[2])
    elif c == 'alert':
        a = sys.argv[2]
        print(call('POST', f'/session/{sid()}/alert/' + a) if a != 'text' else call('GET', f'/session/{sid()}/alert/text'))
    elif c == 'size': print(call('POST', f'/session/{sid()}/window/rect', {'width': int(sys.argv[2]), 'height': int(sys.argv[3])}))
    elif c == 'quit':
        print(call('DELETE', f'/session/{sid()}')); subprocess.run(['pkill', '-x', 'geckodriver'])
