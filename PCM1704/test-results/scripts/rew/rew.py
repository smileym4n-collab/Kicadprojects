import json, sys, time, urllib.request
B = 'http://localhost:4735/'
def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(B + path, data=data, method=method, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            t = r.read().decode()
    except urllib.error.HTTPError as e:
        t = f'HTTP {e.code}: ' + e.read().decode()
    try: return json.loads(t)
    except Exception: return t
get = lambda p: call('GET', p)
post = lambda p, b: call('POST', p, b)
put = lambda p, b: call('PUT', p, b)

def measure(level_dbfs=None, freq=None, settle=10):
    if level_dbfs is not None: post('generator/level', {'value': level_dbfs, 'unit': 'dBFS'})
    if freq is not None: post('generator/frequency', {'value': freq, 'unit': 'Hz'})
    post('generator/command', {'command': 'Play'})
    post('rta/command', {'command': 'Start'})
    time.sleep(2); post('rta/command', {'command': 'Reset averaging'})
    time.sleep(settle)
    d = get('rta/distortion'); lv = get('rta/levels')
    return d, lv

def stop():
    post('rta/command', {'command': 'Stop'}); post('generator/command', {'command': 'Stop'})
