"""Local finite-domain scheduler. No network or training data."""
import re,time,threading
from collections import defaultdict
from itertools import product
from rules import clean,check,conflicts,field,section
gate=threading.BoundedSemaphore(1)
DAYS='Mon Tue Wed Thu Fri Sat'.split()

def slot(s):
    m=re.fullmatch(r'(Mon|Tue|Wed|Thu|Fri|Sat) +P?(10|[1-9])',s.strip(),re.I)
    check(m,'Use a slot like Wed 3')
    return DAYS.index(m[1].title()),int(m[2])

def parts(s):
    return set(s.upper().split('/'))-{'-'}

def periods(r):
    return range(r['start'],r['start']+r['length'])

def links(r):
    return {('room',r['room'])} - {('room','-')} | {('faculty',t) for t in parts(r['teacher'])}

def cohort(r):
    return r['group'].split('-')[0]

def resources(r):
    g=r['group']
    batches=[g+'1',g+'2'] if '@' not in g and section(g)==g else [g]
    return links(r)|{('group',x) for x in batches}

def normalize(kind,value):
    dummy=dict(group='II-A',teacher='X',room='LAB 1',course='x',length=1,start=1,day=0,id=0)
    return clean(dict(dummy,**{kind:value}))[kind]

def policy(text):
    check(isinstance(text,str) and len(text)<=8000,'Rules exceed 8,000 characters')
    locked=set();blocked=set();pools={}
    for n,line in enumerate(text.splitlines(),1):
        if not line.strip() or line.lstrip().startswith('#'):continue
        try:
            key,*args=[v.strip() for v in line.split('|')]
            key=key.lower()
            if key=='closed':
                check(len(args)==2,'Use closed | Sat 6 | 10')
                d,p=slot(args[0]);check(args[1].isdigit() and p<=int(args[1])<=10,'Invalid last period')
                blocked.update((('campus','*'),d,j) for j in range(p,int(args[1])+1))
                continue
            if key=='lock':
                check(len(args)==1 and args[0].isdigit(),'Use lock | session ID')
                locked.add(int(args[0]));continue
            if key in ('rooms','teachers'):
                check(len(args)==3,'Use rooms or teachers | department | subject | choices')
                dept,course,choices=args
                check(dept and course,'Provide a department and subject')
                kind=key[:-1]
                vals=list(dict.fromkeys(normalize(kind,v) for v in choices.split(',')))
                check(1<=len(vals)<=10 and all('-' not in v.split('/') for v in vals),'Use 1–10 assigned alternatives')
                k=(kind,dept.upper(),course.casefold())
                check(k not in pools,'Duplicate eligibility rule')
                pools[k]=vals;continue
            check(key in ('room','faculty','group') and len(args)==3,'Use room, faculty or group | code | Mon 1 | last period')
            code,start,end=args;d,p=slot(start)
            check(end.isdigit() and p<=int(end)<=10,'Invalid last period')
            code=normalize({'faculty':'teacher'}.get(key,key),code).upper()
            check(key!='faculty' or '/' not in code,'Block one faculty member at a time')
            keys=resources(dict(group=code,room='-',teacher='-')) if key=='group' else {(key,code)}
            blocked.update((k,d,j) for k in keys for j in range(p,int(end)+1))
        except ValueError as e:raise ValueError(f'Rule {n}: {e}') from e
    return locked,blocked,pools

def dept(r):
    return r['group'].split(':')[0] if ':' in r['group'] else 'CSE'

def allowed(r,kind,pools):
    return pools.get((kind,dept(r),r['course'].casefold()),[r[kind]])

def unavailable(r,blocked):
    return any((k,r['day'],p) in blocked for k in resources(r)|{('campus','*')} for p in periods(r))

def validate(rows,policy_data):
    _,blocked,pools=policy_data
    bytime=defaultdict(list);loads=defaultdict(int)
    check(len(set(x['id'] for x in rows))==len(rows),'Duplicate session IDs')
    for x in rows:
        check(clean(x)==x,'Invalid session')
        check(not unavailable(x,blocked),f"Unavailable resource in session {x['id']}")
        for k in ('teacher','room'):
            check(x[k] in allowed(x,k,pools),f"Ineligible {k} in session {x['id']}")
        if counted(x) and x['day']<5:
            for key in resources(x):
                loads[key,x['day']]+=x['length']
                check(loads[key,x['day']]<=8,'Daily limit exceeded')
        for p in periods(x):
            bucket=bytime[x['day'],p]
            check(not conflicts(x,bucket),f"Clash in session {x['id']}")
            bucket.append(x)

def portable(domains,series,deadline):
    """Iterative bounded backtracking. Never return partial assignments."""
    occupied=set()
    loads=defaultdict(int)
    streams=defaultdict(int)
    days_used=defaultdict(int)
    def info(r):
        d=r['day']
        keys=resources(r)
        busy=[(k,d,j) for k in keys for j in periods(r)]
        daily=[(k,d) for k in keys] if d<5 and counted(r) else []
        shared=[(cohort(r),d,j,'@' in r['group']) for j in periods(r)]
        repeat=(series[r['id']],d) if r['id'] in series else None
        return busy,daily,shared,repeat
    def fits(r):
        busy,daily,shared,_=info(r)
        return (occupied.isdisjoint(busy) and all(loads[k]+r['length']<=8 for k in daily)
                and all(not streams[g,d,p,not opt] for g,d,p,opt in shared))
    def place(r,sign):
        busy,daily,shared,repeat=info(r)
        if sign==1:occupied.update(busy)
        else:occupied.difference_update(busy)
        for k in daily:loads[k]+=sign*r['length']
        for k in shared:streams[k]+=sign
        if repeat:days_used[repeat]+=sign
    groups=sorted(domains,key=lambda opts:len(opts))
    result={}
    todo=[]
    for opts in groups:
        if len(opts)==1:
            r=opts[0][1]
            if not fits(r):return None
            place(r,1);result[r['id']]=r
        else:todo.append(opts)
    # Filter against immutable assignments before exploring movable meetings.
    todo=[[(p,r) for p,r in opts if fits(r)] for opts in todo]
    if any(not opts for opts in todo):return None
    todo.sort(key=lambda opts:(opts[0][1]['id'] in series,len(opts)))
    def choices(opts):
        def score(pair):
            p,r=pair
            return p+100*days_used.get((series.get(r['id']),r['day']),0)
        for _,r in sorted(opts,key=score):
            if fits(r):yield r
    stack=[];i=0
    while i<len(todo):
        if time.monotonic()>=deadline:return None
        if i==len(stack):stack.append(choices(todo[i]))
        r=next(stack[i],None)
        if r is not None:
            place(r,1);result[r['id']]=r;i+=1
        else:
            stack.pop()
            if i==0:return None
            i-=1
            place(result.pop(todo[i][0][1]['id']),-1)
    return [result[opts[0][1]['id']] for opts in domains]

def solve(original,nxt,text,adds):
    try:
        from ortools.sat.python import cp_model
    except (ImportError,OSError,RuntimeError,ValueError,AttributeError):
        cp_model=None
    rules=policy(text)
    locks,blocked,pools=rules
    check(isinstance(adds,list) and len(adds)<=60,'Add up to 60 requests at once')
    rows=original.copy();new=set();fixed=set();series={}
    check(locks.issubset({r['id'] for r in original}),'A locked session is missing. Review the lock IDs.')
    for request_index,a in enumerate(adds):
        check(isinstance(a,dict),'Invalid request')
        count=a['count'];check(type(count)==int and 1<=count<=6,'Use 1–6 meetings')
        when=a.get('when','');check(isinstance(when,str),'Invalid slot');when=when.strip()
        check(not when or count==1,'Use one meeting per fixed request')
        d,p=slot(when) if when else (0,1)
        for _ in range(count):
            r=clean(dict(a,day=d,start=p,id=nxt))
            check(r['room']!='-' and parts(r['teacher']),'New teaching sessions need a room and faculty')
            if when:
                lunch=6 if (d==0 and cohort(r) in ('II','IV')) or (d==3 and section(r['group'])=='II-B') else 5
                check(lunch not in periods(r),'Fixed request overlaps the lunch period')
                fixed.add(nxt)
            if count>1:series[nxt]=request_index
            new.add(nxt);rows.append(r);nxt+=1
    check(len(rows)<=2000,'Planner limit is 2,000 sessions')
    # A conflict or availability change first frees only the affected meetings.
    touched=set(new)
    buckets=defaultdict(list)
    for r in original:
        if unavailable(r,blocked) or any(r[k] not in allowed(r,k,pools) for k in ('teacher','room')):touched.add(r['id'])
        for p in periods(r):
            b=buckets[r['day'],p]
            for x in b:
                if conflicts(r,[x]):touched.update((r['id'],x['id']))
            b.append(r)
    deadline=time.monotonic()+25
    for entire in (False,True):
        model=cp_model.CpModel() if cp_model else None;occupied=defaultdict(list);streams=defaultdict(lambda:[[],[]])
        spread=defaultdict(list);choice=[];cost=[];size=0;loads=defaultdict(list)
        for r in rows:
            ident=r['id'];fresh=ident in new
            protected=ident in locks or (not fresh and (r['room']=='-' or 'test' in r['course'].casefold()))
            freeze=protected or (not entire and ident not in touched)
            times=[] if fresh and ident not in fixed else [(r['day'],r['start'])]
            if not freeze and ident not in fixed:
                for d in ([5] if not fresh and r['day']==5 else range(5)):
                    lunch=6 if (d==0 and cohort(r) in ('II','IV')) or (d==3 and section(r['group'])=='II-B') else 5
                    for p in range(1,12-r['length']):
                        if p<=lunch<p+r['length']:continue
                        if (d,p) not in times:times.append((d,p))
            options=[]
            teachers=allowed(r,'teacher',pools);rooms=allowed(r,'room',pools)
            if freeze:
                teachers=[r['teacher']] if r['teacher'] in teachers else []
                rooms=[r['room']] if r['room'] in rooms else []
            for (d,p),t,room in product(times,teachers,rooms):
                candidate=dict(r,day=d,start=p,teacher=t,room=room)
                if unavailable(candidate,blocked):continue
                size+=1
                check(size<=65000 and time.monotonic()<deadline,'Planning budget reached. Narrow the room or faculty choices.')
                penalty=(0 if fresh or candidate==r else 1000)+int(d!=r['day'] and not fresh)*40+int(t!=r['teacher'])*30+int(room!=r['room'])*10+(p if fresh else abs(p-r['start']))
                if cp_model is None:
                    options.append((penalty,candidate))
                    continue
                v=model.new_bool_var('')
                options.append((v,candidate))
                if ident in series:spread[series[ident],d].append(v)
                if d<5 and counted(candidate):
                    for key in resources(candidate):loads[key,d].append(r['length']*v)
                for j in periods(candidate):
                    for key in resources(candidate):occupied[key,d,j].append(v)
                    streams[cohort(candidate),d,j][int('@' in r['group'])].append(v)
                if penalty:cost.append(penalty*v)
            check(options,f"No permitted placement for #{ident} {r['course']} {r['group']}. Check locks, blocks and eligible resources.")
            if cp_model:model.add_exactly_one(v for v,_ in options)
            choice.append(options)
        if cp_model is None:
            result=portable(choice,series,deadline if entire else min(deadline,time.monotonic()+3))
            if result is not None:
                validate(result,rules)
                return result,nxt,'Whole timetable' if entire else 'Targeted repair'
            if entire:raise ValueError('Built-in planner found no verified plan within the search budget. Review availability and locks or narrow the choices.')
            continue
        for vs in spread.values():
            extra=model.new_int_var(0,5,'')
            model.add(sum(vs)<=1+extra)
            cost.append(100*extra)
        for vs in loads.values():model.add(sum(vs)<=8)
        for vs in occupied.values():
            if len(vs)>1:model.add_at_most_one(vs)
        for normal,elective in streams.values():
            if normal and elective:
                switch=model.new_bool_var('')
                model.add(sum(normal)==0).only_enforce_if(switch)
                model.add(sum(elective)==0).only_enforce_if(switch.Not())
        model.minimize(sum(cost))
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=2
        solver.parameters.max_time_in_seconds=max(.1,min(15 if entire else 4,deadline-time.monotonic()))
        status=solver.solve(model)
        if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            result=[next(c for v,c in opts if solver.value(v)) for opts in choice]
            validate(result,rules)
            return result,nxt,'Whole timetable' if entire else 'Targeted repair'
        if entire:
            raise ValueError('No feasible arrangement under these rules. Review locks, availability and eligible assignments.' if status==cp_model.INFEASIBLE else 'Time limit reached without a verified plan. Try fewer alternatives.')

def counted(r):
    return re.sub(r'\s+','',r['course'].casefold()) not in ('activities','sports/src/edc/innovation/library','servicelearning','service-learning')

def manual_issues(x,rows,rules):
    locked,blocked,pools=rules
    result=[]
    if x['id'] in locked:result.append('Unlock this meeting in Planner first')
    if unavailable(x,blocked):result.append('Blocked time')
    for k in ['room','teacher']:
        if x[k] not in allowed(x,k,pools):result.append(f'Ineligible {k}')
    if counted(x) and x['day']<5:
        keys=resources(x)
        loads=defaultdict(int)
        for r in rows:
            if r['id']!=x['id'] and r['day']==x['day'] and counted(r):
                for key in keys & resources(r):loads[key]+=r['length']
        for key in sorted(keys):
            total=loads[key]+x['length']
            if total>8:
                kind,code=key
                result.append(f"{kind.title()} {code} would have {total} scheduled periods. Daily limit is 8.")
    return result
