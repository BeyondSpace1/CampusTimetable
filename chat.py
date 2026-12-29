"""Timetable-only command interpreter. Proposals never write to SQLite here."""
import csv,re,os,json,io,base64,zipfile,http.client
from rules import check,clean,conflicts
import planner
DAYS='Monday Tuesday Wednesday Thursday Friday Saturday'.split()
DAY='('+ '|'.join(x[:3]+'(?:'+x[3:]+')?' for x in DAYS)+')'
PER=r'(?:p(?:eriod)?\s*)?(10|[1-9])'
SLOT=DAY+r'\s+(?:at\s+)?'+PER+r'\b'
def day(s):
    return planner.DAYS.index(s[:3].title())
def tidy(x):
    return ' '.join(str(x if x is not None else '').split())
def show(r):
    return f"#{r['id']}  {r['course']} · {r['group']} · {DAYS[r['day']]} P{r['start']}"+(f"–P{r['start']+r['length']-1}" if r['length']>1 else '')+f" · {r['room']} · {r['teacher']}"
def upload(a):
    name=a['name'].lower()
    raw=base64.b64decode(a['data'],validate=True)
    check(0<len(raw)<=2*1024**2,'Use a file of 2 MB or less.')
    rows=[];text=''
    if name.endswith(('.docx','.xlsx')):
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            check(len(z.infolist())<=500 and sum(i.file_size for i in z.infolist())<=12*1024**2,'Office file expands beyond the limit.')
            check(not any('vbaproject' in n.lower() for n in z.namelist()),'Macros are unsupported.')
        if name.endswith('.xlsx'):
            import openpyxl
            book=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True,keep_links=False)
            try:
                sh=book.worksheets[0]
                check((sh.max_column or 0)<=32 and (sh.max_row or 0)<=1001,'Use up to 1,000 rows and 32 columns.')
                rows=list(sh.iter_rows(max_col=32,max_row=1001,values_only=True))
            finally:book.close()
        else:
            from docx import Document
            doc=Document(io.BytesIO(raw))
            text='\n'.join(p.text for p in doc.paragraphs)
            for table in doc.tables:
                grid=[[c.text for c in r.cells] for r in table.rows]
                if not rows and grid and any(tidy(v).lower() in ('course','subject','action') for v in grid[0]):rows=grid
                else:text+='\n'+'\n'.join(' | '.join(r) for r in grid)
    elif name.endswith('.pdf'):
        import pypdf
        doc=pypdf.PdfReader(io.BytesIO(raw))
        check(not doc.is_encrypted and len(doc.pages)<=25,'Use an unencrypted PDF up to 25 pages.')
        text='\n'.join(p.extract_text() or '' for p in doc.pages)
    elif name.endswith(('.csv','.txt')):
        text=raw.decode('utf-8-sig')
        if name.endswith('.csv'):rows=list(csv.reader(io.StringIO(text)));text=''
    else:raise ValueError('Choose CSV, XLSX, DOCX, PDF or TXT.')
    rows=[[tidy(c) for c in r] for r in rows if any(tidy(c) for c in r)]
    check(len(rows)<=1001 and all(len(r)<=32 for r in rows),'File has too many rows or columns.')
    lines=text.splitlines()+[' | '.join(r).strip(' |') for r in rows]
    text='\n'.join(tidy(x) for x in lines if tidy(x))
    check(text,'No readable text. For scans, export the table to CSV or Excel first.')
    check(len(text)<=150000,'Extracted text is too long.')
    return rows,text
def table_changes(rows):
    check(1<len(rows)<=61,'Use a table with headers and up to 60 changes.')
    alias={'subject':'course','section':'group','faculty':'teacher','period':'start','periods':'length','duration':'length','lab':'room','session id':'id'}
    header=[alias.get(c.lower(),c.lower()) for c in rows[0]]
    keys=[x for x in header if x]
    check(len(set(keys))==len(keys) and set(keys)<=set('action id course group teacher room day start length count'.split()),'Use the supplied CSV headers. Duplicate or unrecognised columns found.')
    result=[]
    for n,rr in enumerate(rows[1:],2):
        check(all(i<len(header) and header[i] for i,x in enumerate(rr) if x),f'Row {n} has data without a header.')
        x={k:v for k,v in zip(header,rr) if v}
        op=x.pop('action','add').lower()
        check(op in ('add','update','delete'),f'Row {n} needs add, update or delete.')
        ident=int(x.pop('id','0').strip('#'))
        check((op=='add' and ident==0) or (op!='add' and ident>0),f'Check the ID in row {n}.')
        if 'day' in x:
            check(re.fullmatch(DAY,x['day'],re.I),f'Invalid day in row {n}.')
            x['day']=day(x['day'])
        for k in ('start','length','count'):
            if k in x:x[k]=int(x[k].upper().removeprefix('P'))
        result.append((op,ident,x))
    return result

import difflib
from collections import Counter
from math import log,sqrt
from functools import lru_cache

def norm(text):
    text=text.casefold().strip()
    numbers='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen'.split()
    text=re.sub(r'\b(lab|laboratory) +('+'|'.join(numbers)+r')\b',lambda m:'lab '+str(numbers.index(m[2])),text)
    text=re.sub(r'\b(?:computer\s+)?lab(?:oratory)?[\s.#-]*(?:no\.?\s*)?0*(\d+)\b',r'lab \1',text)
    text=re.sub(r'\b(?:cl|classroom)[\s.#-]*0*(\d+)\b',r'cl-\1',text)
    return re.sub(r'\bp(?:eriod)?\s*0*(10|[1-9])\b',r'p\1',text)

def grams(s):
    t=' '+s+' '
    return Counter(t[i:i+n] for n in (2,3) for i in range(len(t)-n+1))

@lru_cache(maxsize=2)
def fit(names):
    # Fit character n-gram TF-IDF on current schedule vocabulary only.
    corpus=[grams(n) for n in names]
    freq=Counter(g for doc in corpus for g in doc)
    weights={g:1+log((1+len(names))/(1+v)) for g,v in freq.items()}
    def vector(doc):
        v={g:t*weights.get(g,1) for g,t in doc.items()}
        scale=sqrt(sum(x*x for x in v.values())) or 1
        return {k:x/scale for k,x in v.items()}
    return vector,[(name,vector(doc)) for name,doc in zip(names,corpus)]

def suggest(rows,key):
    if len(key)<3 or len(key)>80 or '#' in key:return []
    names={norm(v):v for r in rows for v in (r['room'],r['course'],r['group'],*r['teacher'].split('/')) if v!='-'}
    vector,docs=fit(tuple(sorted(names)))
    q=vector(grams(key))
    ranked=sorted(((sum(q.get(k,0)*v for k,v in d.items()),n) for n,d in docs),reverse=True)
    return [names[n] for score,n in ranked[:3] if score>.29]

def lookup(msg,rows,q):
    s=norm(msg)
    if not s:return None
    first,_,tail=s.partition(' ')
    verbs='show list display fetch find search get view pull give tell count'.split()
    if first in verbs or (len(first)>=3 and tail and difflib.get_close_matches(first,verbs,1,.74)):
        s=tail
    elif re.match(r'^(?:what|when|where|which|who|how|is|are|and|only|on|for|schedule|timetable|utili[sz]ation|hours|free)\b',s):pass
    elif not (re.match(r'^(?:lab \d+|cl-\d+|#\d+|'+DAY.lower()+r')\b',s) or any(s==norm(r[k]) for r in rows for k in ('course','teacher','room','group'))):return None
    if re.search(r'\b(delete|remove|move|change|swap|update|cancel|add|edit|reschedule|create)\b',s):return None
    s=re.sub(r'\b(?:what|when|which|where|who|teaches|teach|how|many|much|is|are|does|do|and|only|about|for|in|on|at|by|with|the|me|please|of|all|my|this|its|it|there|have|has|room|faculty|teacher|scheduled|booked|classes|sessions|schedule|timetable|periods|hours|weekly|week|utili[sz]ation|usage|occupied|busy|available|free|slots|look|up)\b',' ',s)
    s=tidy(s.replace(',',' '))
    room_match=re.search(r'\b(?:lab \d+|cl-\d+)\b',s)
    room=room_match[0].upper() if room_match else ''
    if room_match:s=tidy(s[:room_match.start()]+' '+s[room_match.end():])
    dayset={day(x.group()) for x in re.finditer(r'\b'+DAY+r'\b',s,re.I)}
    s=tidy(re.sub(r'\b'+DAY+r'\b',' ',s,flags=re.I))
    period=re.search(r'\bp(10|[1-9])\b',s)
    if period:s=tidy(s.replace(period[0],' '))
    p=int(period[1]) if period else None
    free=bool(re.search(r'\b(free|available)\b',msg,re.I))
    if not room and not s and (dayset or p or free or re.search(r'\b(its|it|utili[sz]ation|hours)\b',msg,re.I)):
        prev=q.get('room')
        if isinstance(prev,str) and any(r['room']==prev for r in rows):room=prev
    if free and (not room or s):return dict(answer='Specify one room, for example “When is Lab 06 free on Friday?”',ids=[])
    if room and not any(r['room']==room for r in rows):
        return dict(answer=room+' has no recorded bookings. Check the room number.',ids=[])
    if not room and not s and not dayset and not p and not re.search(r'\b(all|sessions|classes)\b',msg,re.I):return None
    base=[r for r in rows if not room or r['room']==room]
    items=find(base,s) if s else base
    days=sorted(dayset) or list(range(6))
    items=sorted((r for r in items if r['day'] in days and (not p or p in planner.periods(r))),key=lambda r:(r['day'],r['start'],r['id']))
    if not items and (s or not room):
        hints=suggest(rows,s)
        return dict(answer='No matching sessions.'+(' Did you mean '+' or '.join(hints)+'?' if hints else ' Try a room, teacher code or subject.'),ids=[])
    if not room or s:
        return answer(items,f"{len(items)} sessions · {sum(r['length'] for r in items)} scheduled periods")
    shared=[r for r in rows if r['room']=='-' and ':' not in r['group'] and r['course']!='Library'] if re.fullmatch(r'LAB (?:[1-9]|1[0-4])|PHY|NANO',room) else []
    total=direct=0
    grid=[]
    for d in days:
        occupied=set();booked=set();cells=[];runs=[]
        for i in ([p] if p else range(1,11)):
            here=[r for r in items if r['day']==d and i in planner.periods(r)]
            extra=[r for r in shared if r['day']==d and i in planner.periods(r)]
            if any(map(planner.counted,here)):booked.add(i)
            if any(map(planner.counted,here+extra)):occupied.add(i)
            labels=[f"#{r['id']} {r['course']} · {r['group']} · {r['teacher']}" for r in here]
            labels+=list(dict.fromkeys(('Shared · ' if planner.counted(r) else 'Excluded · ')+{'Mentoring':'Mentor–Mentee','Activities':'Sports / SRC / EDC / Innovation / Library'}.get(r['course'],r['course']) for r in extra))
            lunch=i==(6 if d==0 and room=='LAB 7' else 5)
            if free:
                if not (here or extra or lunch):cells.append('P'+str(i))
            elif labels:
                if runs and runs[-1][1]==i-1 and runs[-1][2]==labels:runs[-1][1]=i
                else:runs.append([i,i,labels])
        for start,end,labels in runs:
            cells.append('P'+str(start)+('–P'+str(end) if end>start else '')+'  '+' / '.join(labels))
        if d<5:
            total+=min(8,len(occupied));direct+=min(8,len(booked))
        grid.append([DAYS[d],('Excluded' if d==5 else str(min(8,len(occupied)))+' h'),cells])
    title=f"{room} · {len(items)} direct sessions · {sum(r['length'] for r in items)} booked periods"
    if p:title=room+' · P'+str(p)+' · '+str(len(items))+' matching direct sessions'
    if free:title=room+' · Empty periods excluding lunch and shared activities. Check faculty and section before scheduling.'
    elif not dayset and not p:title+=f"\nMon–Fri utilisation · {total}/60 h ({total/60:.1%})\n{direct} direct + {total-direct} additional shared periods"
    else:title+='\nUtilised hours in selection · '+str(total)
    return dict(answer=title,grid=grid,room=room,ids=[] if free else [r['id'] for r in items[:40]])

def find(rows,s):
    s=s.strip().casefold()
    if re.fullmatch(r'#?\d+',s):return [r for r in rows if r['id']==int(s.strip('#'))]
    exact=[r for r in rows if s in (r['course'].casefold(),r['group'].casefold(),r['room'].casefold(),r['teacher'].casefold())]
    if exact:return exact
    s=re.sub(r'\b(period)\s*(\d+)',r'p\2',s)
    words=[w for w in s.split() if w not in 'from for on at in the by with my me all sessions classes schedule timetable of'.split()]
    def matches(r):
        bag=' '.join([show(r).lower(),DAYS[r['day']][:3].lower(),*(f'p{i}' for i in planner.periods(r))])
        return all(re.search(r'(?<!\w)'+re.escape(w)+r'(?!\w)',bag) for w in words)
    return [r for r in rows if matches(r)]
def answer(items,title):
    return dict(answer=title+'\n'+'\n'.join(show(x) for x in items[:40])+('\nNarrow the search for more.' if len(items)>40 else ''),ids=[r['id'] for r in items[:40]])
def translate(text):
    model=os.getenv('SIT_CHAT_MODEL','')
    check(model,'Try a suggested example or use a session ID. For flexible phrasing configure a local model as described in CHAT.md.')
    prompt="""Rewrite one user request as one supported English command. Keep the user's identifiers, fields and meaning exactly. Never invent IDs or data. If uncertain return HELP. No comments. Formats:
show QUERY
add COURSE for GROUP with TEACHER in ROOM on Monday P2 for 2 periods
move #ID to Tuesday P3
change room of #ID to LAB 6
change teacher of #ID to JK
change subject of #ID to COURSE
delete #ID
swap #ID and #ID
repair clashes"""
    conn=http.client.HTTPConnection('127.0.0.1',11434,timeout=20)
    try:
        conn.request('POST','/api/generate',json.dumps(dict(model=model,prompt=text,system=prompt,stream=False,options=dict(temperature=0,num_predict=100))),{'Content-Type':'application/json'})
        res=conn.getresponse();check(res.status==200,'Local model unavailable. Check SIT_CHAT_MODEL or use a built-in example.')
        return tidy(json.loads(res.read(16000))['response'])
    except (OSError,http.client.HTTPException,KeyError,json.JSONDecodeError):raise ValueError('Local model unavailable. Try a built-in example.')
    finally:conn.close()
def request(q,rows,nxt,rules):
    raw=q['message'];check(isinstance(raw,str) and 0<len(raw)<=1200,'Enter up to 1,200 characters.')
    msg=tidy(raw).rstrip('?.!');msg=re.sub(r'^(?:(?:can|could|would) you |please )+','',msg,flags=re.I)
    msg=re.sub(r'[, ]+please$','',msg,flags=re.I)
    msg=re.sub(r"^what['’]s ","what is ",msg,flags=re.I)
    actions=[];note=''
    if q.get('file'):
        try:grid,text=extract(q['file'])
        except ImportError:raise ValueError('Install the document add-ons. See CHAT.md.')
        except ValueError:raise
        except Exception:raise ValueError('File could not be read. Try an unencrypted UTF-8 CSV.')
        if re.fullmatch(r'(?:preview |apply )?import(?: (?:this |the )?(?:file|table|changes|schedule))?',msg,re.I):
            actions=table_changes(grid);note=f'File import · {len(actions)} requests'
        elif re.search(r'\b(file|attachment|document|spreadsheet|pdf)\b',msg,re.I):
            query=re.sub(r'\b(what|is|are|about|show|find|search|read|list|this|the|from|in|my|file|attachment|document|spreadsheet|pdf|me|does|say|contain|for|summarize)\b',' ',msg,flags=re.I)
            words=query.casefold().split()
            lines=[l for l in text.splitlines() if all(w in l.casefold() for w in words)]
            return dict(answer=f'{len(lines)} matching lines in the attachment.\n'+'\n'.join(lines[:40])[:4500],ids=[])
    if not actions and not q.get('file') and not re.search(r'\b(clashes|conflicts)\b',msg,re.I):
        import sys,timetable_nlp
        inferred=timetable_nlp.route(msg,rows,q,sys.modules[__name__])
        if inferred is not None:
            return inferred
        reply=lookup(msg,rows,q)
        if reply is not None:return reply
    def one(key):
        if key.casefold() in ('it','that','this','that session','this session'):
            ids=q.get('ids',[]);check(len(ids)==1,'Select one session using its #ID first.');key='#'+str(ids[0])
        found=find(rows,key)
        if len(found)!=1:raise ValueError('Use one #ID. '+str(len(found))+' matches.\n'+'\n'.join(map(show,found[:15])))
        return found[0]['id']
    if not actions:
        if msg.lower().startswith('ai:'):
            orig=msg[3:];msg=translate(orig)
            check(all(i in re.findall(r'\b\d+\b',orig) for i in re.findall(r'#(\d+)',msg)),'Model supplied an unknown ID.')
            note='Interpreted as '+msg
        def match(regex):return re.fullmatch(regex,msg,re.I)
        if match(r'(?:show |list |find )?(?:clashes|conflicts)'):
            hits=[(r,x) for j,r in enumerate(rows) for x in rows[:j] if conflicts(r,[x])]
            return dict(answer=f'{len(hits)} clash pairs\n'+'\n\n'.join(show(a)+'\n'+show(b) for a,b in hits[:20]),ids=[])
        if match(r'(repair|resolve|fix|reschedule)( all)? (clashes|conflicts|timetable|everything)'):note='Repair existing conflicts'
        elif m:=match(r'(?:swap|exchange) (.+?) (?:and|with) (.+)'):
            a,b=one(m[1]),one(m[2]);idx={r['id']:r for r in rows}
            actions=[('update',u,dict(day=idx[v]['day'],start=idx[v]['start'])) for u,v in [(a,b),(b,a)]]
        elif m:=match(r'(?:delete|remove|cancel) (?:session )?(.+)'):actions=[('delete',one(m[1]),{})]
        elif m:=match(r'(?:change|set|update) (?:the )?(room|faculty|teacher|group|section|subject|course|duration|length) (?:of|for|on) (.+?) to (.+)'):
            k=m[1].lower();k=dict(faculty='teacher',section='group',subject='course',duration='length').get(k,k)
            actions=[('update',one(m[2]),{k:int(m[3].split()[0]) if k=='length' else m[3]})]
        elif m:=match(r'(?:move|shift|reschedule) (?:session )?(.+?) to '+SLOT+r'(?: (?:in|at) (.+))?'):
            x=dict(day=day(m[2]),start=int(m[3]))
            if m[4]:x['room']=m[4]
            actions=[('update',one(m[1]),x)]
        elif m:=match(r'(?:move|shift) (.+?) to ((?:lab |cl-).+)'):actions=[('update',one(m[1]),dict(room=m[2]))]
        elif m:=match(r'(?:add|schedule|create) (.+?) for (\S+) (?:with|by) (\S+) in (.+?)(?: on '+SLOT+r')?(?: for (\d+) periods?)?'):
            x=dict(course=m[1],group=m[2],teacher=m[3],room=m[4],length=int(m[7] or 1))
            check(not re.search(r'\b(on|for|at|then|and)\b',m[4],re.I),'Check the room and time. Use “in LAB 6 on Monday P2 for 2 periods”.')
            if m[5]:x.update(day=day(m[5]),start=int(m[6]))
            actions=[('add',0,x)]
        elif m:=match(r'(?:block|make unavailable) (faculty|room|group) (.+?) on '+SLOT+r'(?:\s*(?:-|to|through)\s*'+PER+r')?'):
            check('|' not in m[2],'Invalid code')
            line=f'{m[1].lower()} | {m[2]} | {m[3][:3].title()} {m[4]} | {m[5] or m[4]}'
            rules+='\n'+line;note='New availability rule · '+line
        elif m:=match(r'(?:what is|what are|when is|where is|who teaches|which classes|show|list|find|search|count|how many|what|tell me)(?: (.*))?'):
            items=find(rows,m[1] or '')
            return answer(items,f"{len(items)} sessions · {sum(r['length'] for r in items)} scheduled periods")
        else:raise ValueError('Try “show SEC Tech”, “move #1 to Monday P9” or “change teacher of #1 to JK”. See CHAT.md for more.')
    previous={r['id']:r for r in rows};current=previous.copy()
    locks=planner.policy(rules)[0];pin=set();seen=set();adds=[]
    for op,i,x in actions:
        if op=='add':
            check(all(x.get(k) for k in ('course','group','room','teacher')),'An addition needs subject, group, room and faculty.')
            check(('day' in x)==('start' in x),'Supply both day and period, or neither.')
            when=f"{planner.DAYS[x['day']]} {x['start']}" if 'day' in x else ''
            adds.append(dict({'length':1,'count':1},**x,when=when))
        else:
            check(i in previous and i not in seen and i not in locks,f'Unknown, repeated or locked session #{i}.')
            seen.add(i)
            if op=='delete':del current[i]
            else:
                check(x and 'count' not in x,'Provide a field to update.')
                current[i]=clean({**previous[i],**x});pin.add(i)
    check(current or adds,'Cannot delete the entire timetable through chat.')
    pinned=rules+''.join('\nlock | '+str(i) for i in sorted(pin))
    result,nextid,method=planner.solve(list(current.values()),nxt,pinned,adds)
    for a in adds:
        if a['when']:rules+='\nlock | '+str(nxt)
        nxt+=a['count']
    planner.validate(result,planner.policy(rules))
    after={r['id']:r for r in result}
    changes=[dict(before=previous.get(i),after=after.get(i),direct=i in seen or i not in previous) for i in sorted(set(previous)|set(after)) if previous.get(i)!=after.get(i)]
    return result,nextid,rules,dict(answer=(note+' · ' if note else '')+method+' · check every change below.',changes=changes,ids=sorted(pin))


def extract(attachment):
    import subprocess,sys
    try:
        proc=subprocess.run([sys.executable,__file__],input=json.dumps(attachment).encode(),capture_output=True,timeout=12)
    except subprocess.TimeoutExpired:
        raise ValueError('File took too long to process. Use a smaller file.')
    check(proc.returncode==0,'Could not extract this file. Try a smaller CSV.')
    result=json.loads(proc.stdout)
    if 'error' in result:raise ValueError(result['error'])
    return result['data']

if __name__=='__main__':
    import sys
    if sys.platform.startswith('linux'):
        import resource
        resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
    try:
        data=upload(json.load(sys.stdin.buffer))
        print(json.dumps(dict(data=data)))
    except ImportError:print(json.dumps(dict(error='Install the document add-ons. See CHAT.md.')))
    except ValueError as e:print(json.dumps(dict(error=str(e)[:240])))
    except Exception:print(json.dumps(dict(error='Unable to read this file. Try an unencrypted UTF-8 CSV.')))
