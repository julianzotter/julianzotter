import sys, collections, hashlib, json
from openpyxl import load_workbook
p = sys.argv[1]
wf = load_workbook(p, data_only=False, read_only=True)
wv = load_workbook(p, data_only=True, read_only=True)
res = {}
tot = collections.Counter()
for ws in wv.worksheets:
    wsf = wf[ws.title]
    c = collections.Counter(); ex = collections.defaultdict(list)
    for rv, rf in zip(ws.iter_rows(), wsf.iter_rows()):
        for cv, cf in zip(rv, rf):
            f = cf.value
            v = cv.value
            if isinstance(f, str) and f.startswith('='):
                if v is None: k='formel_ohne_wert'
                elif isinstance(v,str) and v.startswith('#'): k='fehler_'+v
                elif isinstance(v,str) and v.strip()=='?': k='fragezeichen_formel'
                else: continue
            elif isinstance(v,str) and v.strip()=='?': k='fragezeichen'
            else: continue
            c[k]+=1
            if len(ex[k])<5: ex[k].append(cv.coordinate)
    if c:
        res[ws.title]={'n':dict(c),'ex':dict(ex)}
        tot.update(c)
print(json.dumps({'total':dict(tot),'sheets_betroffen':len(res)},ensure_ascii=False))
json.dump(res, open('/tmp/claude-0/s2a/gaps.json','w'), ensure_ascii=False, indent=1)
for t,d in sorted(res.items(), key=lambda x:-sum(x[1]['n'].values()))[:15]:
    print(t, d['n'], d['ex'])
