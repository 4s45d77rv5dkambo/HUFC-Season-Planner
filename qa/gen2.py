import json, random, copy, string
random.seed(4)
d=json.load(open('template.json'))
rid=lambda: ''.join(random.choice(string.ascii_lowercase+string.digits) for _ in range(11))
sk=[k for k in d if k.startswith('hufc-session-plan:')][0]; S=json.loads(d[sk])
lk=[k for k in d if k.startswith('hufc-lineup:')][0]; LU=json.loads(d[lk])
qk=[k for k in d if k.startswith('hufc-squad:')][0]; SQ=json.loads(d[qk])
lib=json.loads(d['hufc-practice-library']); li=list(lib['items'].values())[0]
first=['Luca','Nick','Sam','Ari','Jordan','Theo','Alex','Chris','George','Peter','Dan','Mat','Jack','Leo','Max','Ryan','Tom','Ben','Zac','Kosta','Steve','Harry','Will','Josh']
last=['Rossi','Papas','Lee','Kos','Nguyen','Smith','Brown','Wilson','Taylor','Martin','White','Clark','Hall','Young','King','Wright','Scott','Green','Baker','Adams','Hill','Ward','Ross','Bell']
players=[{'name':f'{first[i]} {last[i]}','num':str(i+1),'pos':random.choice(['GK','CB','FB','CM','W','ST'])} for i in range(24)]
SQ['players']=players
out={'hufc-settings':d['hufc-settings'], qk:json.dumps(SQ), 'hufc-tgroups:club-local':d['hufc-tgroups:club-local']}
item=json.loads(d['hufc-practice-library'])['items'][li['libId']]['practice']['items'][0]
names=['Rondo','Build out','Pressing','Finishing','Transition','SSG','Crossing','Possession','1v1','Counter press','Overload','Switch play']
def items(n):
    L=[]
    for i in range(n):
        it=copy.deepcopy(item); it['uid']=rid(); it['x']=random.randint(10,290); it['y']=random.randint(10,450)
        it['type']=random.choice(['player-a','player-b','cone','ball']); it['shape']='circle' if it['type'] in ('cone','ball') else 'cap'; it['label']=str(i%11+1); L.append(it)
    return L
libitems={}
txt='Players work in a 30x20 area, two touch max, defenders win it and counter to mini goals. Coach focus on scanning and body shape. '
for s in range(int(__import__("sys").argv[1])):
    P=copy.deepcopy(S); pid=rid(); P['planId']=pid; P['savedAt']=1790000000000+s*3600000
    day=1+s%28; mon=1+(s//28)%12; yr=25+(s//(28*12))
    P['meta'].update({'title':f'U18 {random.choice(["Tuesday","Thursday"])} - {random.choice(names)} {s}','date':f'{day:02d}/{mon:02d}/{yr}','time':'6:30pm','venue':'Olympic Village'})
    base=P['drills'][1]
    P['drills']=[]
    for j in range(4):
        dr=copy.deepcopy(base); dr['id']=rid(); dr['name']=f'{random.choice(names)} {s}-{j}'; dr['duration']=random.choice([15,20,25,30]); dr['focus']='Focus '+random.choice(names)
        dr['items']=items(18); dr['showDiagram']=True
        for nf in dr['notes']: nf['value']=txt
        lid=rid(); dr['libId']=lid
        P['drills'].append(dr)
        libitems[lid]={'libId':lid,'practice':copy.deepcopy(dr),'updatedAt':P['savedAt'],'source':{'theme':P['meta']['title'],'date':P['meta']['date']},'group':'U18','plan':pid}
    out['hufc-session-plan:'+pid]=json.dumps(P)
lib['items']=libitems; out['hufc-practice-library']=json.dumps(lib)
for s in range(int(__import__("sys").argv[2])):
    L=copy.deepcopy(LU); L['id']=rid(); L['savedAt']=1790000000000+s*7200000
    L['meta']['opponent']=random.choice(['Avondale FC','Bentleigh Greens','Hume City','Oakleigh Cannons','Green Gully','Port Melbourne'])
    L['meta']['date']=f'{1+s%28:02d}/{1+(s//28)%12:02d}/26'
    L['squad']=[{'id':rid(),'num':p['num'],'name':p['name'],'pos':p['pos'],'ev':{}} for p in players[:18]]
    for per in L['periods']:
        for k,sl in enumerate(per['slots']): sl['pid']=L['squad'][k]['id']
    out['hufc-lineup:'+L['id']]=json.dumps(L)
json.dump(out,open(__import__('sys').argv[3],'w'))
print(len(out), sum(len(v) for v in out.values())/1e6,'MB')
