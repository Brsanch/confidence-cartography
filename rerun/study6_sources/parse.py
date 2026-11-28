import re, json, sys, os
TXT = sys.argv[1]; OUT = sys.argv[2]
TOK = re.compile(r'(<\s*1%|\d+%|∗|−|\*)')
TITLE = re.compile(r'^(\d+[A-Z]*)\.\s+(\S.*)$')
NROW = re.compile(r'^\s*(\(?Unweighted N\)?|Totals(?=\s+\(\d))\s+(.*)$')
res = []
for fn in sorted(os.listdir(TXT)):
    pages = open(os.path.join(TXT, fn), encoding='utf-8').read().split('\f')
    lines = [(pi+1, l.rstrip()) for pi, p in enumerate(pages) for l in p.split('\n')]
    i = 0
    while i < len(lines):
        pg, l = lines[i]
        m = TITLE.match(l)
        if not m:
            i += 1; continue
        qnum, title = m.group(1), m.group(2).strip()
        # question text: lines until header containing Total
        j = i+1; qtext = []
        while j < len(lines) and not re.search(r'\bTotal\b', lines[j][1]):
            s = lines[j][1].strip()
            if s and not re.search(r'Gender|Age \(|Age\s{2,}', s) and not s.startswith('Respondents were asked'):
                qtext.append(s)
            if TITLE.match(lines[j][1]) and j > i+1: break
            j += 1
        if j >= len(lines) or TITLE.match(lines[j][1]) and j > i+1:
            i = j; continue
        hdr = lines[j][1].split()
        if '18-29' not in hdr:
            i = j+1; continue
        cols = []
        k = 0
        while k < len(hdr):
            cols.append(hdr[k]); k += 1
        # header columns tokens like 'Total','Male','Female','18-29',...
        ci = {c: idx for idx, c in enumerate(cols)}
        want = ['Total', '18-29', '30-44', '45-64', '65+']
        assert all(w in ci for w in want), (fn, qnum, cols)
        ncol = len(cols)
        opts = {}; order = []; nN = None; buf = []
        j += 1
        while j < len(lines):
            p2, s = lines[j]
            st = s.strip()
            if NROW.match(s):
                ns = re.findall(r'\(([\d,]+)\)', s)
                assert len(ns) == ncol, (fn, qnum, 'N', len(ns), ncol, s)
                nN = {w: int(ns[ci[w]].replace(',', '')) for w in want}
                break
            if (not st or st.startswith('YouGov') or re.match(r'^(June|August|October|Oct|Aug|Jul|Sept|September)\b', st)
                or 'continued' in st or re.fullmatch(r'\d+', st)
                or re.search(r'\bTotal\b', st) and not st.startswith('Totals')
                or re.search(r'Gender|Age \(', st)):
                if not st and buf and False: pass
                j += 1; continue
            if st.startswith('Totals'):
                j += 1; continue
            mm = TOK.search(s)
            if mm:
                label = (' '.join(buf + [s[:mm.start()].strip()])).strip()
                label = re.sub(r'\s+', ' ', label)
                toks = TOK.findall(s[mm.start():])
                assert len(toks) == ncol, (fn, qnum, label, len(toks), ncol, s)
                toks = [t.replace(' ', '') for t in toks]
                opts[label] = {w: toks[ci[w]] for w in want}
                order.append(label); buf = []
            else:
                if TITLE.match(s): raise Exception((fn, qnum, 'title before N', s))
                buf.append(st)
            j += 1
        assert not buf, (fn, qnum, buf)
        res.append(dict(poll=fn.replace('.txt', '.pdf'), page=pg, question_number=qnum,
                        question_title=title, question_text=' '.join(qtext), options=opts,
                        n_unweighted=nN, n_columns=ncol))
        i = j+1
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(Counter(r['poll'] for r in res))
