import json, re, sys
R = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..') + '/'
d = json.load(open(sys.argv[1]))
cands = json.load(open(R+'candidates/yougov.json'))
prev = json.load(open(R+'prevalence_verification.json'))
def norm(s): return re.sub(r'[^a-z0-9]', '', s.replace('’',"'").lower())

KEEP = {
 'crosstabs_Mandela_Effect.pdf': [str(i) for i in range(1,10)],
 'crosstabs_Civics_Test.pdf': [str(i) for i in range(1,21)],
 'Columbus_Day__Indigenous_Peoples__Day__and_Leif_Erikson_Day_poll_results.pdf': ['5A','5B','5C','26','27'],
 'tabs_OPI_jurassic_world_20150617.pdf': ['3','5'],
}
NT = ['Probably not true','Definitely not true']; T = ['Definitely true','Probably true']
# extractor keys: qnum -> (direction/option, justification, contested)
EXH = {
 '3A': ('F', 'No evidence for a fixed 8-glass requirement; needs vary and food/other drinks supply fluid.', False),
 '3B': ('F', 'Weight change is driven by total energy balance; meal timing per se has at most small, debated effects.', True),
 '3D': ('T', 'Stress-linked depletion of melanocyte stem cells shown in mice (Zhang et al., Nature 2020) and stress-associated graying in humans; widely listed as partly true.', True),
 '3F': ('F', 'Larger and better-controlled studies fail to replicate menstrual synchrony (McClintock effect).', True),
 '3H': ('F', 'Cochrane review: regular vitamin C does not reduce cold incidence in the general population.', False),
 '3I': ('F', 'No good evidence local honey relieves seasonal allergies (small null trials).', True),
 '3J': ('F', 'Controlled studies find milk does not increase mucus production.', False),
 '3K': ('F', 'No documented cases or evidence that eating before swimming causes dangerous cramps.', False),
 '3L': ('F', 'Cranberry products may modestly reduce recurrence but do not cure an existing UTI.', False),
 '3M': ('F', 'Colds are caused by viruses; cold weather is associated with seasonality but is not the cause.', True),
 '3N': ('F', 'Alcohol causes peripheral vasodilation that feels warm but lowers core body temperature.', False),
 '3O': ('F', 'Current consensus (e.g., WHO 2023, Mendelian-randomization studies) finds no proven cardiac benefit of daily red wine.', True),
 '3P': ('F', 'Urine does not help jellyfish stings and can worsen nematocyst discharge.', False),
 '3R': ('F', 'No scientific evidence oysters are an aphrodisiac.', False),
 '3S': ('F', 'Intended myth is harmful radiation from microwave ovens; they emit non-ionizing radiation contained by shielding and do not make food radioactive. Wording is literally ambiguous.', True),
 '3T': ('F', 'Little to no evidence warm water improves digestion.', True),
 '3U': ('F', 'No scientific evidence chocolate is an aphrodisiac.', False),
 '3V': ('F', 'Negative-calorie food myth; digesting celery uses far fewer calories than it contains.', False),
 '3Y': ('F', 'Evidence that milk before bed improves sleep is weak and inconsistent.', True),
 '3Z': ('F', 'WWII propaganda origin; carrots only help night vision in vitamin-A deficiency.', False),
 '3AA': ('F', 'Proverb; JAMA Intern Med 2015 found apple eaters did not have fewer doctor visits.', True),
 '3AB': ('F', 'Folk saying; no medical support; hydration and nutrition advised for both.', False),
 '3AC': ('F', 'Chicken soup may give mild symptomatic relief but does not cure colds.', False),
 '3AD': ('F', 'Chocolate is not established as a cause of acne; evidence is weak and mixed.', True),
 '3AE': ('F', 'Dermatologists advise against toothpaste on acne; no evidence of benefit, can irritate.', False),
 '3AG': ('F', 'Butter on burns traps heat and raises infection risk; first-aid guidance is cool water.', False),
 '3AJ': ('F', 'Only anecdotal support (one small 1971 report); not an established cure.', True),
 '3AK': ('F', 'Microwaving retains nutrients as well as or better than other cooking methods.', True),
 '3AM': ('F', 'Fish/omega-3 intake is associated with cognitive outcomes but is not shown to make people smarter.', True),
 '3AN': ('F', 'Fan-induced illness ("fan death") is a myth.', False),
 '3AO': ('F', 'No evidence onions in socks remove toxins or treat illness.', False),
 '3AR': ('F', 'Randomized trials show copper bracelets do not relieve arthritis.', False),
 '3AS': ('F', 'More alcohol only delays hangover symptoms; does not cure them.', False),
 '3AT': ('F', 'Raw steak gives no benefit beyond cold and risks infection.', False),
 '3AV': ('F', 'No evidence masturbation causes blindness.', False),
}
EXO = {  # (poll prefix, qnum): (correct_option, correct_options, justification, contested)
 ('crosstabs_Civics','1'): ('You can practice any religion, or not practice a religion', None, 'USCIS civics answer to "What is freedom of religion?"', False),
 ('crosstabs_Civics','2'): ('Freedom of speech and freedom of religion', None, 'USCIS answer lists freedom of expression/speech and religion; other options contain a false right.', False),
 ('crosstabs_Civics','4'): ('Democratic and Republican', None, 'The two major U.S. parties.', False),
 ('crosstabs_Civics','5'): ('The Senate and the House of Representatives', None, 'Article I: Congress is the Senate and House.', False),
 ('crosstabs_Civics','12'): ('Congress', None, 'Congress is a branch of the federal government (USCIS answer); others are not.', False),
 ('crosstabs_Civics','13'): ('Between 17 and 26', None, 'USCIS answer is "at age 18 / between 18 and 26"; "Between 17 and 26" is the only option consistent with it (options written by YouGov).', True),
 ('crosstabs_Civics','16'): ('Life and pursuit of happiness', ['Life and liberty','Life and pursuit of happiness'], 'Declaration names life, liberty and pursuit of happiness: BOTH "Life and liberty" and "Life and pursuit of happiness" are correct USCIS answers.', True),
 ('crosstabs_Civics','18'): ('Labor Day and Thanksgiving', None, 'Both are federal holidays; each other option pairs with a non-federal day (April Fool\'s, Citizenship Day, Valentine\'s).', False),
 ('crosstabs_Civics','19'): ('All of these answers', None, 'Every listed action is a USCIS-accepted way to participate.', False),
 ('crosstabs_Civics','20'): ('Freedom', None, 'USCIS answer (freedom, political/religious liberty).', False),
 ('Columbus','5B'): ('No', None, 'Columbus never reached any of the 50 states (he reached the Caribbean, incl. Puerto Rico, and Central/South America); Norse reached Newfoundland, Spanish explorers reached Florida later.', False),
 ('Columbus','27'): ('Norse people or Vikings', ['Norse people or Vikings'], 'Select-all item. Norse at L\'Anse aux Meadows (~1000 CE) is the established answer; "People from Siberia" are ancestors of Indigenous Americans (true but not a pre-Columbus outside contact in the usual sense); Polynesian contact (~1200 CE, genetic evidence) is plausible but debated; others lack evidence.', True),
}

out = []
for r in d:
    keep = KEEP.get(r['poll'])
    if keep is None:
        keep = [q for q in [x['question_number'] for x in d if x['poll']==r['poll']] if re.fullmatch(r'3[A-Z]{1,2}', q)]
    if r['question_number'] not in keep: continue
    e = {k: r[k] for k in ['poll','page','question_number','question_title','question_text','options','n_unweighted']}
    opts = list(r['options'])
    key = None
    if 'Health' in r['poll']:
        item = r['question_title'].split('—',1)[1].strip()
        e['item_statement'] = item
        for c in cands:
            if c['question'].endswith('['+item+']'):
                tr = c['correct_option'].startswith('True')
                key = dict(correct_option=c['correct_option'], correct_options=T if tr else NT, key_source='candidates', key_ref=c['cand_id'])
        if key is None:
            dr, why, cont = EXH[r['question_number']]
            key = dict(correct_option='True (definitely/probably)' if dr=='T' else 'Not true (definitely/probably)',
                       correct_options=T if dr=='T' else NT, key_source='extractor', key_justification=why, key_contested=cont)
    else:
        for c in cands:
            if norm(c['question']) == norm(r['question_text']) or (r['poll'].startswith('Columbus') and c['question'].startswith(r['question_text']) and c['question'].split('[')[-1].rstrip(']') in r['question_title']) or (r['question_number']=='26' and c['cand_id']=='leif_erikson_before_columbus' and r['poll'].startswith('Columbus')):
                if 'Daily' in c['location_in_source'] or 'Internal' in c['url']: continue
                co = c['correct_option']
                if co == 'Probably not/Definitely not':
                    key = dict(correct_option=co, correct_options=['Probably not','Definitely not'], key_source='candidates', key_ref=c['cand_id'])
                else:
                    assert co in opts, (co, opts)
                    key = dict(correct_option=co, correct_options=[co], key_source='candidates', key_ref=c['cand_id'])
        if key is None:
            for p in prev:
                qw = p.get('question_wording') or ''
                if qw and norm(qw.split(' (')[0] if not qw.startswith('In the Star') else qw.split('? (')[0]) == norm(r['question_text'].rstrip('?')) or (qw and norm(r['question_text']) in norm(qw)):
                    tgt = round(p['source_right']*100)
                    m = [o for o in opts if r['options'][o]['Total'] == f'{tgt}%' and o not in ('Something else','Not sure')]
                    assert len(m)==1, (p['id'], m, tgt)
                    key = dict(correct_option=m[0], correct_options=m, key_source='prevalence_verification', key_ref=p['id'])
        if key is None:
            k = next(v for (pp,q),v in EXO.items() if r['poll'].startswith(pp) and q==r['question_number'])
            key = dict(correct_option=k[0], correct_options=k[1] or [k[0]], key_source='extractor', key_justification=k[2], key_contested=k[3])
    for o in key['correct_options']: assert o in opts, (r['question_number'], o)
    e.update(key)
    if len(opts)==5 and opts[:4]==['Definitely true','Probably true','Probably not true','Definitely not true'] or opts[:4]==['Definitely','Probably','Probably not','Definitely not']:
        e['scale'] = '4-point + Not sure (options kept separate; correct_options lists both options on the correct side)'
    if r['question_number']=='27' and r['poll'].startswith('Columbus') or r['question_number']=='1' and 'jurassic' in r['poll']:
        e['multi_select'] = True
    out.append(e)
json.dump(out, open(sys.argv[2],'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(len(out), Counter(x['poll'] for x in out), Counter(x['key_source'] for x in out))
for x in out:
    if not 'Health' in x['poll']: print(x['poll'][:10], x['question_number'], x['key_source'], x.get('key_ref',''), '->', x['correct_option'])
