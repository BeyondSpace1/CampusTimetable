import json, os, sqlite3, secrets, hashlib, time, threading, sys, getpass, re
from pathlib import Path
from urllib.parse import urlsplit
from flask import Flask, request, g, jsonify, make_response
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
import pyotp
from waitress import serve
import planner, chat, downloads
from rules import clean, conflicts, check, field, records

os.chdir(Path(__file__).resolve().parent)
os.umask(0o077)
app=Flask(__name__, static_folder=None)
app.config['MAX_CONTENT_LENGTH']=3*1024*1024
filegate=threading.BoundedSemaphore(2)
origin=os.getenv('SIT_ORIGIN','http://127.0.0.1:8765')
lan=origin!='http://127.0.0.1:8765'
if lan and not re.fullmatch(r'https://[a-z0-9.-]+(:[0-9]+)?',origin):
    sys.exit('SIT_ORIGIN must be a lowercase HTTPS origin without a trailing slash')
cookie='__Host-sit' if lan else 'sitlocal'
hashpw=PasswordHasher(memory_cost=65536,parallelism=1,time_cost=3)
slots=threading.BoundedSemaphore(2)
dummy=hashpw.hash(secrets.token_hex())
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def now():return int(time.time())
def db():
    c=sqlite3.connect('campus.db',timeout=6)
    c.row_factory=sqlite3.Row
    return c
def init():
    c=db()
    c.executescript('''
    pragma journal_mode=WAL;
    create table if not exists plan_rules(id integer primary key,body text);
    insert or ignore into plan_rules values(1,'');
    create table if not exists previews(token text primary key,owner text,expires integer,version integer,body text);
    create table if not exists last_plan(id integer primary key,version integer,oldrows text,oldrules text,actor text);
    create table if not exists users(name text primary key,pw text,secret text,last integer default 0,active integer default 1);
    create table if not exists sessions(token text primary key,name text,issued integer,seen integer);
    create table if not exists invites(token text primary key,expires integer);
    create table if not exists events(at integer,actor text,action text,detail text);
    create table if not exists attempts(at integer,ip text,name text);
    create table if not exists tickets(code text primary key,text text,closed integer);
    create table if not exists schedule(id integer primary key,version integer,rows text,next integer);
    ''')
    if not c.execute('select 1 from schedule').fetchone():
        old=Path('schedule.json')
        s=json.loads(old.read_text()) if old.exists() else dict(version=1,rows=records,next=len(records)+1,tickets=[])
        rows=[clean(x) for x in s['rows']]
        with c:
            c.execute('insert into schedule values(1,?,?,?)',(s['version'],json.dumps(rows),s['next']))
            for t in s['tickets']:
                check(re.fullmatch('[a-f0-9]{10}',t['code']))
                c.execute('insert into tickets values(?,?,?)',(t['code'],t['text'],t['closed']))
    c.close()
def valid(name,pw):
    check(re.fullmatch('[a-z0-9_.-]{3,48}',name) and 15<=len(pw)<=128,'Use a 3–48 character username and a 15–128 character password.')
def event(c,user,op,detail=''):
    c.execute('insert into events values(?,?,?,?)',(now(),user,op,str(detail)))
def fail(message,status=400):return jsonify(error=message),status
@app.before_request
def guard():
    if request.path not in ('/chat','/download'):request.max_content_length=65536
    if request.host!=urlsplit(origin).netloc:return fail('Invalid host',403)
    if request.method=='POST' and (request.headers.get('Origin')!=origin or request.mimetype!='application/json' or request.headers.get('X-SIT')!='1'):
        return fail('Invalid origin or request',403)
    g.c=db()
    g.token=digest(request.cookies.get(cookie,''))
@app.teardown_request
def close(_):
    if 'c' in g:g.c.close()
@app.after_request
def headers(r):
    r.headers.update({'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY','Content-Security-Policy':"default-src 'none'; script-src 'nonce-"+g.get('nonce','none')+"'; script-src-attr 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"})
    return r
def current():
    return g.c.execute('select u.*,s.seen from sessions s join users u on u.name=s.name where token=? and u.active and s.issued>? and s.seen>?',(g.token,now()-28800,now()-1800)).fetchone()
@app.get('/')
def home():
    g.nonce=secrets.token_urlsafe()
    return Path('index.html' if current() else 'welcome.html').read_text(encoding='utf8').replace('<script>','<script nonce="'+g.nonce+'">')
def auth(c,q,op):
    name=q['name'].lower().strip()
    pw=q['password']
    check(isinstance(pw,str) and len(pw)<=128 and len(name)<=48)
    ip=request.headers.get('X-SIT-IP','local') if lan else 'local'
    with c:
        c.execute('delete from attempts where at<?',(now()-300,))
        n=c.execute('select count(*) from attempts where name=? or ip=?',(name,ip)).fetchone()[0]
        if n>=40 or c.execute('select count(*) from attempts where name=?',(name,)).fetchone()[0]>=8:
            return fail('Too many attempts. Wait five minutes.',429)
        c.execute('insert into attempts values(?,?,?)',(now(),ip,name))
    if not slots.acquire(timeout=2):return fail('Login busy. Retry shortly.',503)
    try:
        if op=='signup':
            valid(name,pw)
            invite=digest(q['invite'].strip())
            if not c.execute('select 1 from invites where token=? and expires>?',(invite,now())).fetchone():
                return fail('Invalid or expired invitation',403)
            h=hashpw.hash(pw)
            with c:
                check(c.execute('delete from invites where token=? and expires>?',(invite,now())).rowcount,'Invite already used')
                c.execute('insert into users(name,pw) values(?,?)',(name,h))
                event(c,name,'signup')
            return jsonify(ok=True)
        u=c.execute('select * from users where name=? and active',(name,)).fetchone()
        try:hashpw.verify(u['pw'] if u else dummy,pw)
        except VerifyMismatchError:return fail('Check your credentials and authenticator code.',401)
        if not u:return fail('Invalid credentials',401)
        step=now()//30
        if u['secret'] and not pyotp.TOTP(u['secret']).verify(q.get('otp',''),for_time=step*30):
            return fail('Check your credentials and authenticator code.',401)
        token=secrets.token_urlsafe(32)
        with c:
            c.execute('delete from sessions where issued<? or seen<? or token=?',(now()-28800,now()-1800,g.token))
            if u['secret'] and not c.execute('update users set last=? where name=? and last<?',(step,name,step)).rowcount:
                return fail('Wait for the next authenticator code.',401)
            c.execute('insert into sessions values(?,?,?,?)',(digest(token),name,now(),now()))
            c.execute('delete from attempts where name=? and ip=?',(name,ip))
            event(c,name,'login')
        r=make_response(jsonify(ok=True))
        r.set_cookie(cookie,token,httponly=True,secure=lan,samesite='Strict',path='/')
        return r
    finally:slots.release()
@app.post('/download')
def export_file():
    from flask import Response
    if not current():return fail('Sign in again',401)
    if not filegate.acquire(False):return fail('Downloads busy. Retry shortly.',503)
    try:
        q=request.get_json()
        typ=q['format']
        check(typ in ('pdf','docx'))
        buf=(downloads.pdf if typ=='pdf' else downloads.word)(q)
        mime='application/pdf' if typ=='pdf' else 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        return Response(buf,mimetype=mime,headers={'Content-Disposition':'attachment; filename="Timetable.'+typ+'"'})
    except ImportError:return fail('Document components unavailable. See CHAT.md.',503)
    except ValueError as e:return fail(str(e))
    except Exception:return fail('Could not export this view. Try Print / PDF.')
    finally:filegate.release()

@app.post('/chat')
def talk():
    u=current()
    if not u or not u['secret']:return fail('Admin access required',403)
    if not planner.gate.acquire(False):return fail('Planner busy. Try again shortly.',503)
    try:
        c=g.c;q=request.get_json()
        s=c.execute('select * from schedule').fetchone()
        if s['version']!=q['version']:return fail('Schedule changed. Refresh before continuing.',409)
        rules=c.execute('select body from plan_rules where id=1').fetchone()[0]
        answer=chat.request(q,json.loads(s['rows']),s['next'],rules)
        if isinstance(answer,dict):return jsonify(answer)
        result,nxt,newrules,reply=answer
        if not reply['changes'] and newrules==rules:return jsonify(answer='No changes needed.',ids=[])
        token=secrets.token_hex(24)
        with c:
            c.execute('delete from previews where owner=? or expires<?',(g.token,now()))
            c.execute('insert into previews values(?,?,?,?,?)',(digest(token),g.token,now()+900,s['version'],json.dumps([result,nxt,newrules])))
        return jsonify(**reply,token=token)
    except ValueError as e:return fail(str(e)[:1500])
    except (TypeError,IndexError,KeyError,AttributeError,OverflowError):return fail('Check the identifiers, days and numeric fields.')
    finally:planner.gate.release()

@app.post('/api')
def api():
    c=g.c
    try:
        q=request.get_json()
        op=q['op']
        if op in ('signup','login'):return auth(c,q,op)
        if op=='logout':
            with c:c.execute('delete from sessions where token=?',(g.token,))
            r=make_response(jsonify(ok=True))
            r.delete_cookie(cookie,secure=lan,httponly=True,samesite='Strict')
            return r
        if op=='preview':
            u=current()
            if not u or not u['secret']:return fail('Admin access required',403)
            s=c.execute('select * from schedule').fetchone()
            if s['version']!=q['version']:return fail('Schedule changed. Refresh first.',409)
            check(planner.gate.acquire(False),'Planner busy. Try again shortly.')
            try:
                old=json.loads(s['rows'])
                result,nxt,method=planner.solve(old,s['next'],q['rules'],q['adds'])
            finally:planner.gate.release()
            saved_rules=q['rules']
            offset=s['next']
            for request_row in q['adds']:
                if request_row.get('when','').strip():saved_rules+='\nlock | '+str(offset)
                offset+=request_row['count']
            planner.policy(saved_rules)
            token=secrets.token_hex(24)
            with c:
                c.execute('delete from previews where owner=? or expires<?',(g.token,now()))
                c.execute('insert into previews values(?,?,?,?,?)',(digest(token),g.token,now()+900,s['version'],json.dumps([result,nxt,saved_rules])))
            previous={x['id']:x for x in old}
            return jsonify(token=token,method=method,changes=[dict(before=previous.get(x['id']),after=x) for x in result if x!=previous.get(x['id'])])
        with c:
            if op not in ('read','check'):c.execute('begin immediate')
            u=current()
            if not u:return fail('Sign in again',401)
            name=u['name']
            admin=bool(u['secret'])
            if u['seen']<now()-60:c.execute('update sessions set seen=? where token=?',(now(),g.token))
            if op=='ticket':
                code=secrets.token_hex(5)
                if c.execute("select count(*) from events where actor=? and action='ticket' and at>?",(name,now()-600)).fetchone()[0]>=10:return fail('Ticket limit reached',429)
                c.execute('insert into tickets values(?,?,0)',(code,name+' · '+field(q['text'],700)))
                event(c,name,op,code)
                return jsonify(code=code)
            if op!='read' and not admin:return fail('Admin access required',403)
            if op=='invite':
                token=secrets.token_urlsafe(24)
                c.execute('delete from invites where expires<?',(now(),))
                c.execute('insert into invites values(?,?)',(digest(token),now()+86400))
                event(c,name,op)
                return jsonify(invite=token)
            if op=='close':
                c.execute('update tickets set closed=1 where code=?',(q['code'],))
                event(c,name,op,q['code'])
                return jsonify(ok=True)
            s=c.execute('select * from schedule').fetchone()
            rows=json.loads(s['rows'])
            rules=c.execute('select body from plan_rules where id=1').fetchone()[0]
            if op in ('apply','undo'):
                if s['version']!=q['version']:return fail('Schedule changed. Refresh and preview again.',409)
                if op=='apply':
                    plan=c.execute('select body from previews where token=? and owner=? and expires>? and version=?',(digest(q['token']),g.token,now(),s['version'])).fetchone()
                    check(plan,'Expired or stale preview. Generate another.')
                    result,nxt,newrules=json.loads(plan[0])
                    planner.validate(result,planner.policy(newrules))
                    c.execute('insert or replace into last_plan values(1,?,?,?,?)',(s['version']+1,s['rows'],rules,name))
                else:
                    prev=c.execute('select * from last_plan where version=?',(s['version'],)).fetchone()
                    check(prev,'No plan to undo at this revision')
                    result,nxt,newrules=json.loads(prev['oldrows']),s['next'],prev['oldrules']
                    c.execute('delete from last_plan')
                c.execute('update plan_rules set body=?',(newrules,))
                c.execute('update schedule set rows=?,next=?,version=version+1 where id=1',(json.dumps(result),nxt))
                c.execute('delete from previews')
                event(c,name,op,s['version']+1)
                return jsonify(ok=True)
            if op=='read':
                tickets=[dict(t) for t in c.execute('select * from tickets order by closed,rowid desc limit 500')] if admin else []
                return jsonify(rules=rules if admin else '',undo=bool(admin and c.execute('select 1 from last_plan where version=?',(s['version'],)).fetchone()),version=s['version'],rows=rows,tickets=tickets[::-1],admin=admin,name=name)
            check(op in ('check','save','delete'))
            constraints=planner.policy(rules)
            if op=='delete':check(q['id'] not in constraints[0],'Unlock this meeting first')
            if op!='delete':
                r=clean(q['row'])
                policy_hits=planner.manual_issues(r,rows,constraints)
                if op=='check':
                    if q['version']!=s['version']:return fail('Timetable changed. Refresh and try again.',409)
                    bookings=[y for y in rows if conflicts(r,[y])]
                    return jsonify(issues=conflicts(r,bookings)+policy_hits,bookings=bookings,policy=policy_hits,row=r)
                hits=conflicts(r,rows)+policy_hits
                check(not hits,'Conflict with '+' / '.join(hits))
            if q['version']!=s['version']:return fail('Another admin saved changes. Refresh and review.',409)
            ident=q['id'] if op=='delete' else r['id']
            nxt=s['next']
            if ident:rows.pop(next(i for i,x in enumerate(rows) if x['id']==ident))
            if op=='save':
                if not ident:r['id']=nxt;nxt+=1
                rows.append(r)
            c.execute('update schedule set version=version+1,rows=?,next=?',(json.dumps(rows),nxt))
            event(c,name,op,ident or nxt-1)
            return jsonify(ok=True)
    except sqlite3.IntegrityError:return fail('Username already taken',409)
    except ValueError as e:return fail(str(e))
    except (TypeError,AttributeError,KeyError,StopIteration,IndexError,RecursionError):return fail('Invalid input')
    except sqlite3.OperationalError:return fail('Database unavailable. Retry shortly.',503)
def qr_matrix(name,secret):
    import qrcode
    uri=pyotp.TOTP(secret).provisioning_uri(name=name,issuer_name='CampusTimetable')
    qr=qrcode.QRCode(border=4)
    qr.add_data(uri)
    qr.make(fit=True)
    return qr.get_matrix()

def enroll(name,secret):
    def verify(code):
        code=code.strip().replace(' ','')
        return bool(re.fullmatch('[0-9]{6}',code) and pyotp.TOTP(secret).verify(code))
    def manual():
        print('Add this private key manually in your authenticator. Do not share it.')
        print('CampusTimetable -',name,'(time-based, 30 seconds, 6 digits)')
        print(secret)
        while True:
            code=input('6-digit app code (Q to cancel): ')
            if code.strip().lower()=='q':sys.exit('Cancelled. No account created.')
            if verify(code):return
            print('Check automatic time and try the next six digits from the same entry.')
    if os.getenv('SIT_MANUAL_TOTP')=='1':return manual()
    try:
        import tkinter as tk
        from tkinter import ttk
        matrix=qr_matrix(name,secret)
    except ImportError:
        print('QR display unavailable. Using manual setup.')
        return manual()
    try:root=tk.Tk()
    except tk.TclError:return manual()
    root.title('CampusTimetable | Administrator setup')
    root.resizable(False,False)
    root.configure(bg='white')
    result=[]
    def label(text,**kw):
        w=tk.Label(root,text=text,bg='white',fg='#153350',**kw)
        w.pack(padx=14,pady=3)
        return w
    label('Link your authenticator',font=('Segoe UI',15,'bold'))
    label('CampusTimetable  /  '+name+'\nIn your app, choose Add account and scan this QR code.')
    n=len(matrix)
    scale=max(2,min(8,(root.winfo_screenheight()-360)//n,(root.winfo_screenwidth()-80)//n))
    side=n*scale
    canvas=tk.Canvas(root,width=side,height=side,bg='white',highlightthickness=0)
    canvas.pack()
    for y,row in enumerate(matrix):
        for x,black in enumerate(row):
            if black:canvas.create_rectangle(x*scale,y*scale,(x+1)*scale,(y+1)*scale,fill='black',outline='')
    key=label('Keep this QR code private. Do not take a screenshot.')
    def toggle():
        visible=button.cget('text')=='Show manual key'
        key.configure(text=secret if visible else 'Keep this QR code private. Do not take a screenshot.')
        button.configure(text='Hide manual key' if visible else 'Show manual key')
    button=ttk.Button(root,text='Show manual key',command=toggle)
    button.pack()
    label('Enter the six digits from your authenticator')
    entry=ttk.Entry(root,width=12,justify='center',font=('Consolas',15))
    entry.pack()
    status=label(' ')
    def submit(event=None):
        if verify(entry.get()):
            result.append(True)
            root.destroy()
        else:
            status.configure(text='Check the time and try the next six-digit code.',fg='#a32138')
            entry.delete(0,'end')
            entry.focus_set()
    ttk.Button(root,text='Verify and create account',command=submit).pack(pady=8)
    root.bind('<Return>',submit)
    root.bind('<Escape>',lambda e:root.destroy())
    entry.focus_set()
    root.mainloop()
    if not result:sys.exit('Cancelled. No account created. Remove the unused authenticator entry.')

if __name__=='__main__':
    init()
    if len(sys.argv)>1:
        cmd=sys.argv[1]
        name=sys.argv[2].strip().lower() if len(sys.argv)>2 else ''
        try:
            with db() as c:
                if cmd=='admin':
                    while True:
                        if not name:
                            name=input('Choose admin username [coordinator]: ').strip().lower() or 'coordinator'
                        if not re.fullmatch('[a-z0-9_.-]{3,48}',name):
                            print('Use 3-48 letters, digits, dots, underscores or hyphens.')
                        elif c.execute('select 1 from users where name=?',(name,)).fetchone():
                            print('Username already exists. Use Start.cmd to sign in or choose a different name.')
                        else:break
                        if len(sys.argv)>2:sys.exit('No account created.')
                        name=''
                    print('Creating administrator',name)
                    while True:
                        pw=getpass.getpass('New password (15-128 characters): ')
                        if not 15<=len(pw)<=128:
                            print('Password must contain 15-128 characters.')
                        elif pw!=getpass.getpass('Repeat password: '):
                            print('Passwords differ. Please retry.')
                        else:break
                    secret=pyotp.random_base32()
                    print('Scan the QR code and enter your six-digit code in the setup window.')
                    enroll(name,secret)
                    c.execute('insert into users(name,pw,secret,last) values(?,?,?,?)',(name,hashpw.hash(pw),secret,now()//30))
                elif cmd=='disable' and name:
                    if not c.execute('update users set active=0 where name=?',(name,)).rowcount:sys.exit('Unknown account')
                    c.execute('delete from sessions where name=?',(name,))
                else:sys.exit('Use admin [NAME] or disable NAME')
                event(c,'console',cmd,name)
        except (KeyboardInterrupt,EOFError):sys.exit('Setup cancelled.')
        except sqlite3.IntegrityError:sys.exit('Username already exists. No changes saved.')
        except sqlite3.OperationalError:sys.exit('Unable to save. Check database permissions and retry.')
        print('Administrator '+name+' created. Run the launcher and use the NEXT app code to sign in.' if cmd=='admin' else 'Account disabled.')
    else:
        print(origin,flush=True)
        serve(app,host='127.0.0.1',port=8765,threads=8,connection_limit=160,channel_timeout=30,max_request_body_size=3*1024*1024,max_request_header_size=65536)
