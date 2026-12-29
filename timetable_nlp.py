"""Read-only timetable query routing. No network, SQL, shell or generated code."""
import json,re,math,functools
from pathlib import Path

@functools.lru_cache(maxsize=1)
def model():
    return json.loads(Path(__file__).with_name('timetable_lm.json').read_text())

def affine(w,b,x):
    return [bias+sum(map(float.__mul__,row,x)) for row,bias in zip(w,b)]

def sigmoid(x):
    return 1/(1+math.exp(-x))

def predict(sentence):
    a=model()
    v,w=a['v'],a['weights']
    tokens=sentence.split()
    if len(tokens)>36:return 'other',0
    h=[0.]*64
    for t in [2]+[v.get(word,1) for word in tokens]+[3]:
        u=affine(w['1.weight_ih_l0'],w['1.bias_ih_l0'],w['0.weight'][t])
        z=affine(w['1.weight_hh_l0'],w['1.bias_hh_l0'],h)
        def step(i):
            r=sigmoid(u[i]+z[i])
            g=sigmoid(u[i+64]+z[i+64])
            return g*h[i]+(1-g)*math.tanh(u[i+128]+r*z[i+128])
        h=[step(i) for i in range(64)]
    logits=affine(w['2.weight'],w['2.bias'],h)
    i=max(range(len(logits)),key=logits.__getitem__)
    score=1/sum(math.exp(x-logits[i]) for x in logits)
    return next((k[1:] for k in a['labels'] if v[k]==i),'other'),score

def route(text,rows,q,chat):
    s=chat.norm(text)
    if len(s)>225 or re.search(r'#|:|\b(add|edit|create|remove|delete|move|cancel|swap|exchange|block|shift|repair|change|set|schedule .+ for .+ with|update|import|repair|reschedule|replace|book .+ for|except|not|without|tomorrow|yesterday|next|today)\b',s):return
    rooms=re.findall(r'\b(?:lab \d+|cl-\d+)\b',s)
    days=[m[0] for m in re.finditer(r'\b'+chat.DAY+r'\b',s,re.I)]
    periods=re.findall(r'\bp(?:10|[1-9])\b',s)
    if max(len(rooms),len(days),len(periods))>1:return
    room=rooms[0].upper() if rooms else ''
    t=s.replace(rooms[0],'roomslot') if rooms else s
    if not room and re.search(r'\b(it|there|that lab)\b',s) and q.get('room') in {r['room'] for r in rows}:
        room=q['room'];t=re.sub(r'\b(it|there|that lab)\b','roomslot',s)
    t=re.sub(r'\b'+chat.DAY+r'\b','dayslot',t,flags=re.I)
    t=re.sub(r'\bp(?:10|[1-9])\b','periodslot',t)
    subject=''
    for name in sorted({r['course'] for r in rows},key=lambda n:(-len(n),n)):
        if re.search(r'(?<!\w)'+re.escape(name.casefold())+r'(?!\w)',t):
            subject=name;t=t.replace(name.casefold(),'subjectslot');break
    if not (room or subject or re.search(r'\blab(?:s|oratory|oratories)?\b',t)):return
    tokens=re.findall('[a-z0-9]+',t)
    try:
        if any(x not in model()['v'] for x in tokens if any(i.isdigit() for i in x)):return
        unknown=[x for x in tokens if x not in model()['v']]
        if len(unknown)>2 or any(x in {r['teacher'].casefold() for r in rows} for x in unknown):return
        intent,score=predict(' '.join(tokens))
    except (ValueError,KeyError,OSError,TypeError,IndexError):return
    if re.search(r'\b(rename|destroy|erase|modify|insert|transfer|clear|built|owner|capacity|location|yesterday|tomorrow|apart|excluding)\b',s):return
    if score<.72 or intent=='other':return
    if intent in ('low','high'):
        low=bool(re.search(r'\b(least|quietest|minimum|lowest|lightest|underused|underutilised)\b',s))
        high=bool(re.search(r'\b(most|busiest|maximum|highest|heaviest)\b',s))
        if low==high or ('free' in tokens) or ('vacant' in tokens) or (low!=(intent=='low')):
            return dict(answer='Please clarify the ranking. Try “Which lab is the busiest?” or “Which lab has the lowest utilisation?”',ids=[])
    if intent in ('low','high') and not (days or room or subject or periods):
        if not re.search(r'\b(labs?|laborator(?:y|ies))\b',s):return
        labs=sorted({r['room'] for r in rows if re.fullmatch(r'LAB \d+|NANO|PHY',r['room'])})
        if not labs:return
        values=[]
        for lab in labs:
            if lab in ('NANO','PHY'):
                report=chat.lookup('show hours',rows,{'room':lab})
            else:report=chat.lookup('show '+lab,rows,{})
            if not report or 'grid' not in report:continue
            hours=sum(int(x[1].split()[0]) for x in report['grid'] if x[1]!='Excluded')
            values.append((hours,lab))
        if not values:return
        values.sort(key=lambda z:z[0],reverse=intent=='high')
        return dict(answer=('Lowest' if intent=='low' else 'Highest')+' weekly lab utilisation first · Mon–Fri · recorded labs only\n'+'\n'.join(f'{lab} · {n}/60 h · {n/60:.1%}' for n,lab in values),ids=[])
    if intent=='person' and subject and not room:
        hits=[r for r in rows if r['course']==subject and (not days or r['day']==chat.day(days[0])) and (not periods or int(periods[0][1:]) in chat.planner.periods(r))]
        codes=sorted({c for r in hits for c in r['teacher'].split('/') if c!='-'})
        return chat.answer(sorted(hits,key=lambda r:(r['day'],r['start'])),subject+' · '+(', '.join(codes) or 'No assigned faculty for this selection'))
    if room and not subject and intent in ('grid','load','gaps'):
        if intent=='gaps' and not re.search(r'\b(free|vacant|open|empty|gaps|use|book|vacancies|unused|availability|available|unoccupied|openings)\b',s):return
        if any(w in s.split() for w in ('free','available','vacant','empty')) and intent!='gaps':return
        if any(x in unknown for x in ('capacity','computers','equipment','seats','location','projectors')):return
        return chat.lookup(' '.join(['show',room,*days,*periods]+(['free'] if intent=='gaps' else [])),rows,{})
