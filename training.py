from storage import uid

def new_draft(players,target,mode,auto):
    if not players or len(set(players))!=len(players):raise ValueError('Velg unike spillere.')
    return dict(players=list(players),target=target,mode=mode,auto=auto,logs={p:'' for p in players},ids={p:uid() for p in players},group=uid(),active=players[0],events=[],at=None,turn_count=0,revision=0)
def capacity(d):return 100 if d['mode']=='test' else 2000
def advance(d,p):
    roster=d['players']; cap=capacity(d)
    for j in range(1,len(roster)+1):
        q=roster[(roster.index(p)+j)%len(roster)]
        if len(d['logs'][q])<cap:return q
    return p
def record(d,p,val,expected):
    logs=d['logs'];cap=capacity(d)
    if d['at'] or p!=d['active'] or len(logs[p])!=expected or len(logs[p])>=cap or val not in ('0','1'):return False
    d['events'].append((p,d['turn_count']));logs[p]+=val;d['turn_count']+=1;d['revision']+=1
    if len(logs[p])>=cap or (d['auto'] and d['turn_count']>=3):d['active']=advance(d,p);d['turn_count']=0
    return True
def undo(d):
    if d['events'] and not d['at']:
        p,count=d['events'].pop();d['logs'][p]=d['logs'][p][:-1];d['active']=p;d['turn_count']=count;d['revision']+=1
        return True
    return False
