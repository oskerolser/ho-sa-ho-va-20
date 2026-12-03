from math import sqrt
RANKS = ['Munkholm','ICE','Dahls','Crémant','Akevitt','Islay','Absint','Heimert']
ICONS = ['🍺','🧊','🍺','🥂','🥃','🔥','🧚','☢️']
BOUNDS = [0,300,400,500,600,700,800,900]
MESSAGES = ['Alle må begynne et sted.','Nå er du ikke alkoholfri lenger.','Trønderstempelet er godkjent.','Sprett korken!','Norsk presisjon med karakter.','Det lukter torv og talent.','Den grønne feen er imponert.','Ulovlig god.']
def rank(r):
    return max(i for i,b in enumerate(BOUNDS) if r>=b)
def longest(seq):
    best=run=0
    for x in seq:
        run=run+1 if x=='1' else 0; best=max(best,run)
    return best
def current(seq): return len(seq)-len(seq.rstrip('1'))
def wilson(h,n):
    if not n:return None
    p=h/n; z=1.95996398454; d=1+z*z/n
    c=(p+z*z/(2*n))/d; w=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return 1000*max(0,c-w),1000*min(1,c+w)
def handicap(h,n,y):
    a=h+.5; b=n-h+.5; s=a+b
    mu=100*a/s; var=100*a*b*(s+100)/(s*s*(s+1))
    return (y-mu)/sqrt(var)
def stats(rows):
    rows=sorted(rows,key=lambda r:(r['at'],r['id']))
    tests=[r for r in rows if r['mode']=='test' and len(r['throws'])==100]
    points=[]; zscores=[]
    for i,t in enumerate(tests):
        if i>=3:
            old=tests[max(0,i-5):i]; zscores.append((handicap(sum(x['throws'].count('1') for x in old),100*len(old),t['throws'].count('1')),t['at']))
        w=tests[max(0,i-4):i+1]; h=sum(x['throws'].count('1') for x in w); n=100*len(w)
        points.append({'at':t['at'],'test':i+1,'piler':100*(i+1),'rating':1000*h/n,'ci':wilson(h,n),'result':t['throws'].count('1')})
    n=sum(len(x['throws']) for x in rows); h=sum(x['throws'].count('1') for x in rows)
    base=points[2]['rating'] if len(points)>=3 else None
    r=points[-1]['rating'] if points else None
    return dict(n=n,h=h,p=100*h/n if n else None,best=max((longest(x['throws']) for x in rows),default=0),tests=len(tests),points=points,base=base,rating=r,high=max((x['rating'] for x in points[2:]),default=None),delta=r-base if base is not None else None, best100=max((x['throws'].count('1') for x in tests),default=None),z=max((x[0] for x in zscores),default=None),latest_z=zscores[-1][0] if zscores else None)
