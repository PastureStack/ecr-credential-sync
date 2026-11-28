"""Reject conflicting assets and identify only missing verified local assets."""
import json,re,sys

def verify(data):
    expected=data['expected'];assets=data['assets'];seen=set()
    if not expected or 'SHA256SUMS' not in expected:raise ValueError('Missing release manifest')
    for name,entry in expected.items():
        if not re.fullmatch(r'[A-Za-z0-9_.-]+',name) or not re.fullmatch(r'sha256:[0-9a-f]{64}',entry['digest']) or entry['size']<=0:
            raise ValueError('Invalid expected asset')
    for asset in assets:
        name=asset['name']
        if name in seen or name not in expected:raise ValueError('Unexpected or duplicate release asset')
        seen.add(name)
        if any(asset.get(k)!=expected[name][k] for k in ('digest','size')):raise ValueError('Conflicting release asset: '+name)
    return sorted(set(expected)-seen)

if __name__=='__main__':
    if len(sys.argv)!=1:raise SystemExit('Use JSON through stdin')
    for name in verify(json.load(sys.stdin)):print(name)
