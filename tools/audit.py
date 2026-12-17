import os, re, json, sys, html
from collections import Counter
D = sys.argv[1]
files = [f for f in os.listdir(D) if f.endswith('.html')]
titles, descs, issues = Counter(), Counter(), []
links_bad = Counter()
for f in files:
    s = open(os.path.join(D, f)).read()
    t = re.search(r'<title>(.*?)</title>', s).group(1); titles[t] += 1
    d = re.search(r'<meta name="description" content="(.*?)">', s).group(1); descs[d] += 1
    tl, dl = len(html.unescape(t)), len(html.unescape(d))
    if f != '404.html':
        if tl > 62: issues.append(f'{f}: title {tl} chars')
        if dl > 160 or dl < 110: issues.append(f'{f}: desc {dl} chars')
    h1 = len(re.findall(r'<h1[ >]', s))
    if h1 != 1: issues.append(f'{f}: {h1} h1')
    for m in re.finditer(r'<img [^>]*>', s):
        if 'alt="' not in m.group(0) or 'alt=""' in m.group(0): issues.append(f'{f}: img no alt')
        if 'width=' not in m.group(0): issues.append(f'{f}: img no width')
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(m.group(1))
        except Exception as e: issues.append(f'{f}: bad json-ld {e}')
    if 'rel="canonical"' not in s: issues.append(f'{f}: no canonical')
    for h in re.findall(r'href="(/[^"#?]*)"', s):
        p = h.strip('/')
        if p and not (os.path.exists(os.path.join(D, p + '.html')) or os.path.exists(os.path.join(D, p))): links_bad[h] += 1
for t, n in titles.items():
    if n > 1: issues.append(f'dup title x{n}: {t}')
for t, n in descs.items():
    if n > 1: issues.append(f'dup desc x{n}: {t[:60]}')
print(len(files), 'pages'); print('\n'.join(issues[:80])); print(len(issues), 'issues'); print('bad links', dict(links_bad))
sz = sorted((os.path.getsize(os.path.join(D, f)), f) for f in files); print('largest', sz[-1], 'smallest', sz[0])
