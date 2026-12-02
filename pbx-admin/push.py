#!/usr/bin/env python3
import json, sys, time
from pywebpush import webpush, WebPushException

PUB = open('/opt/push/vapid_pub.txt').read().strip()
from cryptography.hazmat.primitives.serialization import load_pem_private_key
import base64 as _b64
_k = load_pem_private_key(open('/opt/push/vapid_private.pem','rb').read(), password=None)
from cryptography.hazmat.primitives.serialization import Encoding as _Enc
from cryptography.hazmat.primitives.serialization import PrivateFormat as _PF
_NE = __import__('cryptography.hazmat.primitives.serialization', fromlist=['NoEncryption']).NoEncryption()
PRIV = _b64.urlsafe_b64encode(_k.private_bytes(_Enc.DER, _PF.PKCS8, _NE)).rstrip(b'=').decode()
CLAIMS = {'sub': 'mailto:admin@appvk.ru'}

REPEATS = 6
INTERVAL = 10
import subprocess as _sp

def call_done():
    try:
        out = _sp.run(['asterisk','-rx','core show channels'], capture_output=True, text=True, timeout=5).stdout
    except Exception:
        return False
    lines = out.splitlines()
    for l in lines:
        if ('PJSIP/web100-' in l or 'PJSIP/phone100-' in l or 'PJSIP/100-' in l) and ' Up ' in l:
            return True
    if not any('Dial(' in l for l in lines):
        return True
    return False


def send_once(caller, subs):
    payload = json.dumps({
        'title': 'Входящий звонок',
        'body': 'Звонят: ' + caller if caller else 'Входящий звонок',
        'caller': caller,
        'ts': int(time.time())
    })
    dead = []
    for s in subs:
        try:
            webpush(
                subscription_info=s,
                data=payload,
                vapid_private_key=PRIV,
                vapid_claims=CLAIMS,
                ttl=30,
            )
            print('pushed to', s.get('endpoint', '?')[:60], flush=True)
        except WebPushException as e:
            code = e.response.status_code if e.response is not None else 0
            print('push failed', code, flush=True)
            if code in (404, 410):
                dead.append(s)
    return dead

def main():
    caller = sys.argv[1] if len(sys.argv) > 1 else ''
    try:
        subs = json.load(open('/opt/push/subscriptions.json'))
    except Exception:
        subs = []
    if not subs:
        print('no subscriptions')
        return
    for i in range(REPEATS):
        if i > 0 and call_done():
            print('call answered or gone, stop pushes', flush=True)
            break
        dead = send_once(caller, subs)
        if dead:
            subs = [s for s in subs if s not in dead]
            json.dump(subs, open('/opt/push/subscriptions.json', 'w'))
        if not subs:
            break
        if i < REPEATS - 1:
            time.sleep(INTERVAL)

if __name__ == '__main__':
    main()
