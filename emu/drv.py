import subprocess,sys,time,re,os,xml.etree.ElementTree as ET
ADB='adb'
os.makedirs('/tmp/shots',exist_ok=True)
def sh(*a,t=60):
    return subprocess.run([ADB]+list(a),capture_output=True,text=True,timeout=t).stdout
def dump():
    sh('shell','uiautomator','dump','/sdcard/u.xml')
    x=sh('exec-out','cat','/sdcard/u.xml')
    try: root=ET.fromstring(x)
    except Exception: return []
    out=[]
    for n in root.iter('node'):
        t=(n.get('text') or '').strip() or (n.get('content-desc') or '').strip()
        hint=n.get('hint') or ''
        m=re.match(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]',n.get('bounds') or '')
        if not m: continue
        x1,y1,x2,y2=map(int,m.groups())
        if t or n.get('class','').endswith('EditText') or n.get('clickable')=='true':
            out.append(dict(t=t,hint=hint,cls=n.get('class','').split('.')[-1],c=((x1+x2)//2,(y1+y2)//2),clk=n.get('clickable')=='true',b=(x1,y1,x2,y2)))
    return out
def show(nodes):
    return ' | '.join(f"{n['t'][:40] or ('<'+n['cls']+'>')}@{n['c'][0]},{n['c'][1]}" for n in nodes)
def find(nodes,txt,idx=0):
    ms=[n for n in nodes if txt in n['t']]
    return ms[idx] if len(ms)>idx else None
def tap(txt,idx=0,retries=4):
    for _ in range(retries):
        n=find(dump(),txt,idx)
        if n: sh('shell','input','tap',str(n['c'][0]),str(n['c'][1])); return True
        time.sleep(2)
    return False
def field(i,val):
    nodes=[n for n in dump() if n['cls']=='EditText']
    if len(nodes)<=i: return False
    n=nodes[i]; sh('shell','input','tap',str(n['c'][0]),str(n['c'][1])); time.sleep(.5)
    sh('shell','input','keycombination','113','29'); sh('shell','input','keyevent','67')
    sh('shell','input','text',val.replace(' ','%s')); return True
def shot(name): 
    subprocess.run(f"{ADB} exec-out screencap -p > /tmp/shots/{name}.png",shell=True)
log=open('/tmp/shots/log.txt','a')
def L(s): print(s); log.write(s+'\n'); log.flush()
if __name__=='__main__':
    for line in open(sys.argv[1],encoding='utf-8'):
        line=line.rstrip('\n')
        if not line or line.startswith('#'): continue
        cmd,_,arg=line.partition(' ')
        if cmd=='tap': L(f'TAP {arg}: '+str(tap(arg)))
        elif cmd=='tapn':
            a,i=arg.rsplit('|',1); L(f'TAP {a}[{i}]: '+str(tap(a,int(i))))
        elif cmd=='field':
            i,_,v=arg.partition(' '); L(f'FIELD {i}: '+str(field(int(i),v)))
        elif cmd=='key': sh('shell','input','keyevent',arg)
        elif cmd=='back': sh('shell','input','keyevent','4')
        elif cmd=='hidekb': sh('shell','input','keyevent','111'); sh('shell','input','keyevent','4') if False else None
        elif cmd=='wait': time.sleep(float(arg))
        elif cmd=='shot': shot(arg); L('SHOT '+arg)
        elif cmd=='dump': L('SCREEN['+arg+']: '+show(dump()))
        elif cmd=='expect':
            ok=any(arg in n['t'] for n in dump()); L(('PASS ' if ok else 'FAIL ')+'expect '+arg)
        elif cmd=='sh': L('SH '+sh('shell',*arg.split(' ')).strip()[:300])
        elif cmd=='start': sh('shell','monkey','-p','eg.basma.basma','-c','android.intent.category.LAUNCHER','1'); L('START')
        elif cmd=='clear': sh('shell','pm','clear','eg.basma.basma'); L('CLEARED')
