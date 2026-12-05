"""Dựng ngân hàng câu hỏi hợp nhất + app index.html.

Nguồn:
  - data/legacy-questions.json : 337 câu ngân hàng cũ (soạn tay theo đề cương) -> nhãn E
  - nguon/notebooklm/*.csv      : 119 bộ xuất từ NotebookLM -> nhãn A/B/C/D, ôn nhóm, cặp bệnh, tổng ôn
Chạy:  python3 src/build.py      (từ thư mục gốc repo)
Kết quả: data/questions.json, index.html, clinical_pathology_quiz.html
"""
import json, os, re, sys, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src', 'notebooklm'))
import load, dedup  # noqa: E402

GROUPS = load.GROUP_ORDER
DIS = [{'n': d[0], 'name': d[1], 'g': GROUPS.index(d[2])} for d in load.DISEASES]
LEVELS = [
    {'k': 'A', 'name': 'A · Dễ'}, {'k': 'B', 'name': 'B · Trung bình'}, {'k': 'C', 'name': 'C · Khó'},
    {'k': 'D', 'name': 'D · Ôn thêm'}, {'k': 'E', 'name': 'E · Ngân hàng cũ'},
    {'k': 'N', 'name': 'Ôn tập nhóm'}, {'k': 'P', 'name': 'Cặp bệnh'}, {'k': 'T', 'name': 'Tổng ôn 33 bệnh'},
]
LV_FROM = {'A – Dễ': 'A', 'B – Trung bình': 'B', 'C – Khó': 'C', 'D – Ôn thêm': 'D',
           'Tổng hợp – ôn nhóm': 'N', 'Tổng hợp – cặp bệnh': 'P', 'Vận dụng – Vận dụng cao': 'T'}
TOPICS = [t for t, _ in load.TOPICS] + ['Khác']
TYPES = {'single': 'Một đáp án', 'multi': 'Nhiều đáp án', 'tf': 'Đúng / Sai', 'combo': 'Tổ hợp I–IV', 'short': 'Tự luận ngắn'}
P = load.pretty


def norm(s):
    return re.sub(r'\W+', '', s.lower())


out = []
# ---------- NotebookLM ----------
sets, qs = load.load(os.path.join(ROOT, 'nguon', 'notebooklm'))
dedup.dedup(qs)
TMAP = {'Một đáp án đúng': 'single', 'Nhiều đáp án đúng': 'multi', 'Đúng/Sai': 'tf', 'Tự luận ngắn': 'short'}
for q in qs:
    opts = [P(o) for o in q['options']]
    ans_lines = [P(a).strip() for a in q['answer'].split('\n') if a.strip()]
    idx = []
    for a in ans_lines:
        for i, o in enumerate(opts):
            if norm(o) == norm(a) and i not in idx:
                idx.append(i); break
    t = TMAP[q['qtype']]
    if t != 'short' and len(idx) != len(ans_lines):
        raise SystemExit(f'Không khớp đáp án {q["id"]}')
    item = dict(id=q['id'], g=GROUPS.index(q['group']), d=q['disease_no'], lv=LV_FROM[q['level']], t=t,
                q=P(q['question']), o=opts, a=sorted(idx), ex=P(q['rationale']), h=P(q['hint']),
                tp=TOPICS.index(q['topic']), cs=1 if q['case'] == 'Ca lâm sàng' else 0,
                src=f"{q['set_no']:03d} · {q['set_title']}")
    if t == 'short': item['ans'] = P(q['answer'])
    if t == 'multi':
        # giải thích NotebookLM cho câu nhiều đáp án: mỗi dòng ứng với một đáp án đúng
        pass
    if q['dup_of']: item['dup'] = q['dup_of']
    if q['disease_conf'] == 'Tự động (độ tin cậy thấp)': item['lowconf'] = 1
    out.append(item)

# ---------- Ngân hàng cũ (E) ----------
legacy = json.load(open(os.path.join(ROOT, 'data', 'legacy-questions.json'), encoding='utf-8'))
old_keys = ['sle', 'lao', 'vgvr', 'hiv', 'thk', 'lx', 'gout', 'tm', 'bcc', 'xh', 'vp', 'nthht', 'hen', 'copd', 'dtd', 'addison',
            'cushing', 'basedow', 'vctc', 'hcth', 'stc', 'nktn', 'btm', 'dq', 'park', 'dk', 'ldd', 'xg', 'ta', 'tb', 'st', 'tha', 'nmct']
for x in legacy:
    dn = old_keys.index(x['disease_key']) + 1
    keys = [o['key'] for o in x['options']]
    item = dict(id='E-' + x['id'], g=DIS[dn - 1]['g'], d=dn, lv='E', sub=x['difficulty'],
                t={'mcq': 'single', 'tf': 'tf', 'combo': 'combo'}[x['type']],
                q=x['question'], o=[o['text'] for o in x['options']], a=[keys.index(x['correct_answer'])],
                ex=x['explanation'], h='', tp=TOPICS.index(load.topic(x['question'])),
                cs=1 if load.is_case(x['question']) else 0, src='Ngân hàng cũ · ' + x['source'],
                kt=x.get('key_takeaway', ''), lo=x.get('learning_objective', ''))
    oe = x.get('option_explanations')
    if oe: item['oe'] = [oe.get(k, '') for k in keys]
    if x.get('statements'):
        item['st'] = [s['key'] + '. ' + s['text'] for s in x['statements']]
        se = x.get('statement_explanations', {})
        item['ste'] = [se.get(s['key'], '') for s in x['statements']]
    if x.get('corrected_statement'): item['fix'] = x['corrected_statement']
    out.append(item)

order = {k['k']: i for i, k in enumerate(LEVELS)}
out.sort(key=lambda q: (q['d'], order[q['lv']], q['id']))
assert len({q['id'] for q in out}) == len(out)
meta = dict(groups=GROUPS, diseases=DIS, levels=LEVELS, topics=TOPICS, types=TYPES, built=len(out))
json.dump(dict(meta=meta, questions=out), open(os.path.join(ROOT, 'data', 'questions.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=0)

tpl = open(os.path.join(ROOT, 'src', 'app.html'), encoding='utf-8').read()
data_js = 'window.QB=' + json.dumps(dict(meta=meta, questions=out), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';'
legacy_tpl = open(os.path.join(ROOT, 'src', 'legacy', 'template.html'), encoding='utf-8').read()
icons = '\n'.join(re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', legacy_tpl))
html = tpl.replace('<!--__ICONS__-->', icons).replace('/*__DATA__*/', data_js)
for name in ('index.html', 'clinical_pathology_quiz.html'):
    open(os.path.join(ROOT, name), 'w', encoding='utf-8').write(html)
c = collections.Counter(q['lv'] for q in out)
print(len(out), dict(c), collections.Counter(q['t'] for q in out), f'{len(html)/1e6:.2f} MB')
