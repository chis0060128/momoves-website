import json, sys
for f in sys.argv[1:]:
    lr = json.load(open(f)); lr = lr.get('lighthouseResult', lr); c = lr['categories']; a = lr['audits']
    print(f.split('/')[-1], {k: round((v['score'] or 0) * 100) for k, v in c.items()}, {k: a[k].get('displayValue') for k in ['largest-contentful-paint', 'cumulative-layout-shift', 'total-blocking-time', 'first-contentful-paint', 'speed-index', 'total-byte-weight']})
    for cat in c.values():
        for r in cat['auditRefs']:
            au = a[r['id']]
            if au.get('score') is not None and au['score'] < 0.9 and r.get('weight', 0) > 0: print('   fail', cat['id'], r['id'], au.get('score'), au.get('displayValue', ''))
