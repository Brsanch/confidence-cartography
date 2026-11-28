import json, random, re, pdfplumber, sys
R=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..')+'/'
d=json.load(open(R+'study6_crosstabs.json'))
random.seed(int(sys.argv[1])); samp=random.sample(range(len(d)), round(0.2*len(d)))
TOK=re.compile(r'(<\s*1%|\d+%|∗|−|\*)')
W=['Total','18-29','30-44','45-64','65+']
bad=0; checked=0
for i in sorted(samp):
    r=d[i]
    with pdfplumber.open(R+'study6_sources/'+r['poll']) as pdf:
        txt='\n'.join((pdf.pages[p].extract_text() or '') for p in range(r['page']-1, min(r['page']+1, len(pdf.pages))))
    lines=txt.split('\n')
    # locate title then header
    ns_=lambda x: re.sub(r'\s+','',x).replace('’',"'")
    t0=next(k for k,l in enumerate(lines) if ns_(l).startswith(r['question_number']+'.') and ns_(r['question_title'])[:25] in ns_(l))
    assert ns_(r['question_text'])[:60] in ns_(' '.join(lines[t0+1:t0+5])), ('qtext', r['question_number'])
    h=next(k for k in range(t0,len(lines)) if '18-29' in lines[k])
    hdr=lines[h].split(); ci={c:n for n,c in enumerate(hdr)}
    rows=[]; buf=[]
    for l in lines[h+1:]:
        if re.search(r'UnweightedN|Unweighted N|^Totals ?\(', l):
            ns=re.findall(r'\(([\d,]+)\)', l); nN={w:int(ns[ci[w]].replace(',','')) for w in W}; break
        m=TOK.search(l)
        if l.startswith('Totals') : continue
        if m and len(TOK.findall(l[m.start():]))==len(hdr):
            toks=[t.replace(' ','') for t in TOK.findall(l[m.start():])]
            rows.append((ns_(' '.join(buf+[l[:m.start()]])), {w:toks[ci[w]] for w in W})); buf=[]
        elif not m and l.strip() and not re.search(r'Gender|Age\(|^Age|YouGov|continued|^\d+$|20\d\d', l):
            buf.append(l.strip())
    got={k:v for k,v in rows}
    errs=[]
    for o,v in r['options'].items():
        checked+=1
        if ns_(o) not in got: errs.append(('missing',o, list(got)))
        elif got[ns_(o)]!=v: errs.append(('mismatch',o,v,got[ns_(o)]))
    if nN!=r['n_unweighted']: errs.append(('N',nN,r['n_unweighted']))
    if len(got)!=len(r['options']): errs.append(('optcount',list(got)))
    bad+=bool(errs)
    print(r['poll'][:14], r['question_number'], 'OK' if not errs else errs)
print('questions', len(samp), 'with errors', bad, 'option rows checked', checked)
