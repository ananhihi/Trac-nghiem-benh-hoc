import difflib, collections
def tok(s): return set(s.split())
def bigr(s):
    w=s.split(); return set(zip(w,w[1:]))
def dedup(qs, qthr=0.85):
    """mark q['dup_of'] = id of the first (earliest set order: per-disease sets first) near-identical question"""
    # canonical order: per-disease sets first (A→D), then group, pair, total
    pri = {'Theo bệnh':0,'Ôn tập nhóm':1,'Cặp bệnh':2,'Tổng ôn 33 bệnh':3}
    order = sorted(qs, key=lambda q:(pri[q['kind']], q['disease_no'], q['level'], q['id']))
    for q in order: q['dup_of']=''; q['_b']=bigr(q['nq']); q['_a']=tok(q['na'])
    kept_by_d = collections.defaultdict(list)
    for q in order:
        best=None
        for k in kept_by_d[q['disease_no']]:
            if q['nq']==k['nq'] and q['na']==k['na']: best=k; break
            b1,b2=q['_b'],k['_b']
            if not b1 or not b2: continue
            j=len(b1&b2)/len(b1|b2)
            if j>=0.6:
                r=difflib.SequenceMatcher(None,q['nq'],k['nq'],autojunk=False).ratio()
                if r>=qthr:
                    a1,a2=q['_a'],k['_a']
                    ja=len(a1&a2)/max(1,len(a1|a2))
                    if ja>=0.6: best=k; break
        if best: q['dup_of']=best['id']
        else: kept_by_d[q['disease_no']].append(q)
    for q in qs: q.pop('_b',None); q.pop('_a',None)
    return qs
