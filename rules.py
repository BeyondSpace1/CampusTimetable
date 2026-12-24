import re
from seed import records
def section(g):return g if '@' in g else g.rstrip('12')
def conflicts(x,rows):
    result=[]
    for y in rows:
        if x['id']==y['id'] or x['day']!=y['day'] or max(x['start'],y['start'])>=min(*[z['start']+z['length'] for z in (x,y)]):continue
        why=[]
        if x['room']!='-' and x['room']==y['room']:why.append('Room')
        if (set(x['teacher'].upper().split('/')) & set(y['teacher'].upper().split('/')))-{'-'}:why.append('Faculty')
        a,b=x['group'],y['group']
        if a==b or section(a)==b or section(b)==a:why.append('Section')
        if why:result.append(', '.join(why)+' · '+y['course']+' / '+b+' / '+y['teacher']+' / '+y['room']+' · P'+str(y['start']))
    return result
def check(ok,msg='Invalid request'):
    if not ok:raise ValueError(msg)
def field(s,n=50):
    check(isinstance(s,str) and 0<len(s.strip())<=n,'Complete all fields')
    return ' '.join(s.split())
def clean(x):
    r={k:field(x[k]) for k in ['group','teacher','room','course']}
    for k in ('day','start','length','id'):
        check(type(x[k])==int)
        r[k]=x[k]
    check(0<=r['day']<6 and 1<=r['start']<=10 and 1<=r['length']<=11-r['start'],'Outside timetable')
    r['room']=re.sub(r'^(?:COMPUTER )?LAB[ -]*0*(\d+)$',r'LAB \1',r['room'].upper())
    r['room']=re.sub(r'^CL[ -]*(\d+)$',r'CL-\1',r['room'])
    r['teacher']='/'.join(field(t) for t in r['teacher'].split('/'))
    r['group']=r['group'].upper()
    check(re.fullmatch(r'(II|IV|VI)-([A-E][12]?|@[A-Z0-9.-]+)',r['group']),'Use II-A, IV-B2 or VI-@GROUP')
    return r
for row in records:row.update(clean(row))
