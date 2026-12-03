import os, calendar, json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import pandas as pd
import streamlit as st
from storage import Store, TARGETS, now, uid
from rating import stats, rank, RANKS, ICONS, BOUNDS, MESSAGES, longest, current
from training import new_draft, record as record_throw, undo as undo_throw
from voice import context as voice_context, apply_voice
from voice_component import component as voice_component
st.set_page_config(page_title='Ho sa ho va 20',page_icon='🎯',layout='centered')
st.title('🎯 Ho sa ho va 20')
st.caption('Seriøs statistikk. Useriøse folk.  ·  Fra Munkholm til Heimert.')
TZ=ZoneInfo('Europe/Oslo')
def day(at):return datetime.fromisoformat(at).astimezone(TZ).date()
def fmt(n):return '–' if n is None else f'{n:.1f}'.rstrip('0').rstrip('.').replace('.',',')
def metric(name,value):st.metric(name,value)
def safe(fn,*args):
    try:return fn(*args)
    except ValueError as e:st.warning(str(e)); return None
    except Exception:st.error('Kunne ikke nå eller skrive til databasen. Prøv igjen. Ingen data skal regnes som lagret før bekreftelse.');return None
try:
    local=os.getenv('HO20_LOCAL_DB')
    db=Store(local=local) if local else Store(url=st.secrets['DATABASE_URL'])
    players=db.players(); allrows=db.sessions()
except Exception:
    st.error('Databasen er ikke tilgjengelig. Administrator: sjekk Secrets, databaseoppsett eller om Supabase-prosjektet er satt på pause.');st.stop()
if local:st.warning('Lokal testmodus – ikke felles skylagring.')
if 'draft' not in st.session_state:st.session_state.draft=None
if 'notice' in st.session_state:st.success(st.session_state.pop('notice'))
with st.expander('➕ Ny spiller',expanded=not players):
    with st.form('new_player',clear_on_submit=True):
        name=st.text_input('Spillernavn / kallenavn',max_chars=32)
        submitted=st.form_submit_button('Legg til / velg spiller')
    if submitted:
        p=safe(db.add_player,name)
        if p:
            st.session_state['pending_player']=p['id'];st.rerun()
if not players:st.info('Legg til første spiller for å komme i gang.');st.stop()
names={p['id']:p['name'] for p in players}; ids=list(names)
if 'pending_player' in st.session_state:st.session_state['profile']=st.session_state.pop('pending_player')
player=st.selectbox('Hvem er du?',ids,format_func=names.get,key='profile')
nav=st.radio('Meny',['Trening','Progresjon','Klubben','Kalender','Mål'],horizontal=True,label_visibility='collapsed')
target=st.selectbox('Målfelt',TARGETS,key='target',help='S, D og T teller likt. For Bull teller både 25 og 50.')
def rows_for(p,t=target):return [r for r in allrows if r['player_id']==p and r['target']==t]
my=rows_for(player); summary=stats(my)
def profile(s):
    if s['rating'] is None:st.info('Ingen rating ennå. Start en valgfri 100-kasttest.');return
    r=s['rating']; i=rank(r)
    if s['base'] is None:st.info(f'Foreløpig rating: {fmt(r)} SR · Kalibrering {s["tests"]}/3. Ingen tidsfrist.')
    else:
        st.subheader(f'{ICONS[i]} {RANKS[i]} · {fmt(r)} SR')
        st.caption(MESSAGES[i]);lo=BOUNDS[i];hi=BOUNDS[i+1] if i<7 else 1000
        st.progress(max(0.,min(1.,(r-lo)/(hi-lo))),text=f'{fmt(hi-r)} SR til {RANKS[i+1]}' if i<7 else 'Øverste nivå')
        st.caption(f'Høyeste oppnådde nivå: {RANKS[rank(s["high"])]} · {fmt(s["high"])} SR')
    ci=s['points'][-1]['ci'];st.caption(f'Estimert treffprosent {fmt(r/10)} % · Wilson 95 %: {fmt(ci[0])}–{fmt(ci[1])} SR (veiledende).')
if nav=='Trening':
    d=st.session_state.draft
    if d is None:
        profile(summary)
        st.subheader('Start treningsøkt')
        mode=st.radio('Type',['Fri trening','100-kasttest'],horizontal=True)
        group=st.multiselect('Hvem skal kaste?',ids,default=[player],format_func=names.get,key='group_'+player)
        auto=st.checkbox('Bytt automatisk spiller etter 3 piler',value=len(group)>1,disabled=len(group)<2)
        if st.button('Start',type='primary',use_container_width=True,disabled=not group):
            st.session_state.draft=new_draft(group,target,'test' if mode=='100-kasttest' else 'free',auto);st.rerun()
    else:
        st.caption('Ulagrede kast ligger i denne nettleserøkten. Ikke lukk eller last siden på nytt før du har lagret.')
        st.subheader(f'{"100-kasttest" if d["mode"]=="test" else "Fri trening"} · {d["target"]}')
        cap=100 if d['mode']=='test' else 2000
        active=d['active']; logs=d['logs']; roster=d['players']; locked=d['at'] is not None
        if 'voice_feedback' in st.session_state:
            ok,msg=st.session_state.pop('voice_feedback'); (st.success if ok else st.warning)(msg)
        def record(p,val,expected):record_throw(d,p,val,expected)
        for p in roster:
            s=logs[p];label=('🎯 KASTER NÅ · ' if p==active else '')+names.get(p,'Spiller')
            with st.container(border=True):
                st.subheader(label)
                a,b,c=st.columns(3);a.metric('Treff',f'{s.count("1")}/{len(s)}');b.metric('På rad',current(s));c.metric('Beste',longest(s))
                if d['mode']=='test':st.progress(len(s)/100)
                st.write(' '.join('🟢' if x=='1' else '🔴' for x in s[-12:]) or 'Ingen kast ennå')
                if p!=active and st.button('Bytt til '+names[p],key='switch'+p,disabled=locked or len(s)>=cap):d['active']=p;d['turn_count']=0;d['revision']+=1;st.rerun()
        st.info('Registrerer for: '+names[active])
        a,b=st.columns(2)
        a.button('✅ TREFF',type='primary',use_container_width=True,key=f'hit_{active}_{len(logs[active])}',on_click=record,args=(active,'1',len(logs[active])),disabled=locked or len(logs[active])>=cap)
        b.button('❌ BOM',use_container_width=True,key=f'miss_{active}_{len(logs[active])}',on_click=record,args=(active,'0',len(logs[active])),disabled=locked or len(logs[active])>=cap)
        def undo():undo_throw(d)
        st.button('↩ Angre siste kast ('+(names[d['events'][-1][0]] if d['events'] else '–')+')',on_click=undo,disabled=locked or not d['events'])
        if not locked and st.checkbox('🎙️ Stemmestyring (beta)', key='voice_enabled'):
            st.caption('Trykk på mikrofonen én gang per kommando. Tale kan behandles av nettleserens taleleverandør. Appen lagrer ikke lyd. Angre med stemmen gjelder kun aktiv spiller.')
            result=voice_component(data={**voice_context(d),'name':names[active],'disabled':len(logs[active])>=cap},key='voice_'+d['group']+'_'+str(d['revision']),on_command_change=lambda:None)
            if result.command is not None:
                ok,msg=apply_voice(d,result.command)
                if ok:
                    st.session_state.voice_feedback=(ok,msg);st.rerun()
                else:st.warning(msg)
        ready=all(len(logs[p])==100 for p in roster) if d['mode']=='test' else any(logs.values())
        if d['mode']=='test' and not ready:st.caption('Alle valgte spillere må fullføre 100 kast for å lagre en felles ratingtest.')
        if d['mode']=='free' and any(not logs[p] for p in roster):st.caption('Spillere uten kast får ingen økt registrert.')
        if locked:st.warning('Lagring er påbegynt. Prøv samme lagring igjen – resultatene er låst for å unngå duplikater.')
        if st.button('Lagre hele økten',type='primary',use_container_width=True,disabled=not ready):
            if not d['at']:d['at']=now()
            batch=[dict(id=d['ids'][p],player_id=p,target=d['target'],mode=d['mode'],throws=logs[p],at=d['at'],group_id=d['group']) for p in roster if logs[p]]
            try:db.save(batch)
            except Exception:st.error('Kunne ikke bekrefte lagring. Prøv igjen; samme økt-ID hindrer dobbeltregistrering.')
            else:
                st.session_state.draft=None;st.session_state.notice=f'Økten er lagret for {len(batch)} spiller(e). Godt kastet!';st.rerun()
        if not locked:
            with st.expander('Avslutt uten lagring'):
                confirm=st.checkbox('Jeg vil forkaste alle ulagrede kast',key='discard')
                if st.button('Forkast økt',disabled=not confirm):st.session_state.draft=None;st.rerun()
else:
    if st.session_state.draft:st.warning('Du har en ulagret treningsøkt. Gå tilbake til Trening for å fortsette eller lagre.')
    if nav=='Progresjon':
        profile(summary)
        a,b,c=st.columns(3);a.metric('Beste rekke',summary['best']);b.metric('Treffprosent',fmt(summary['p'])+' %' if summary['p'] is not None else '–');c.metric('Piler',summary['n'])
        a,b,c=st.columns(3);a.metric('Kalibrering',f'{min(summary["tests"],3)}/3');b.metric('Startnivå',fmt(summary['base']));c.metric('Fremgang',fmt(summary['delta'])+' SR' if summary['delta'] is not None else '–')
        if summary['points']:
            axis=st.radio('Vis progresjon etter',['Testkast','Tester','Dato'],horizontal=True)
            chart=pd.DataFrame(summary['points']);chart['Dato']=pd.to_datetime(chart['at'],utc=True).dt.tz_convert(TZ);chart['Startnivå']=summary['base'];chart['Skill Rating']=chart['rating']
            x={'Testkast':'piler','Tester':'test','Dato':'Dato'}[axis]; cols=['Skill Rating']+(['Startnivå'] if summary['base'] is not None else [])
            st.line_chart(chart.set_index(x)[cols],y_label='SR')
        if my:
            st.subheader('Treningsutvikling'); data=[];total=0
            for i,r in enumerate(my):
                s=r['throws'];total+=len(s);data.append({'Piler':total,'Treffprosent':100*s.count('1')/len(s),'Beste rekke':longest(s)})
            df=pd.DataFrame(data).set_index('Piler');df['Snitt siste 5 økter']=df['Treffprosent'].rolling(5,min_periods=1).mean();st.line_chart(df[['Treffprosent','Snitt siste 5 økter']]);st.line_chart(df[['Beste rekke']]);st.caption('Snittet er et uvektet gjennomsnitt av øktene.')
            st.subheader('Beat Yourself');st.write(f'Beste 100-kasttest: {fmt(summary["best100"])} · Siste handicap: {fmt(summary["latest_z"])} Z')
            st.subheader('Prestasjoner');st.write('  ·  '.join(('🏆 ' if summary['best']>=n else '🔒 ')+str(n) for n in [5,10,15,20,25,50]));st.caption('Treff på rad – opptjente prestasjoner beholdes.')
    elif nav=='Klubben':
        st.subheader('🏆 Resultatlister')
        cats={'Best Player':'rating','Longest Streak':'best','Most Improved':'delta','100 Dart Challenge':'best100','Handicap Challenge':'z'}
        cat=st.selectbox('Konkurranse',list(cats)); k=cats[cat];board=[]
        for p in ids:
            s=stats(rows_for(p));v=s[k]
            if (k=='rating' and s['base'] is None) or (k=='best' and not s['n']) or v is None:continue
            board.append({'Spiller':names[p],'Nivå':RANKS[rank(s['rating'])] if s['base'] is not None else 'Ikke kalibrert','Resultat':v})
        board.sort(key=lambda x:-x['Resultat']);prev=None;pos=0
        for i,r in enumerate(board):
            if r['Resultat']!=prev:pos=i+1
            prev=r['Resultat'];r['Plass']=pos
        if board:st.dataframe(pd.DataFrame(board)[['Plass','Spiller','Nivå','Resultat']],hide_index=True,use_container_width=True)
        else:st.info('Ingen kvalifiserte resultater ennå.')
        st.caption('Rating og fremgang krever 3 fullførte tester. Handicap: beste Z etter kalibrering, mot opptil 500 tidligere testkast. Rekorder er all-time; ingen dagsstreaks.')
        st.subheader('Alle spillere')
        for p in ids:
            s=stats(rows_for(p));st.write(f'{names[p]} · {s["n"]} piler · {min(s["tests"],3)}/3 kalibrering')
    elif nav=='Kalender':
        st.subheader('Treningskalender'); today=datetime.now(TZ).date(); own=[r for r in allrows if r['player_id']==player];dates={}
        for r in own:dates.setdefault(day(r['at']),[]).append(r)
        year=st.number_input('År',min_value=2000,max_value=2100,value=today.year);month=st.selectbox('Måned',range(1,13),index=today.month-1,format_func=lambda x:['Jan','Feb','Mar','Apr','Mai','Jun','Jul','Aug','Sep','Okt','Nov','Des'][x-1]);monthdays={d:r for d,r in dates.items() if d.year==year and d.month==month}
        from datetime import date
        for col,label in zip(st.columns(7),['Ma','Ti','On','To','Fr','Lø','Sø']):col.caption(label)
        for week in calendar.Calendar().monthdayscalendar(year,month):
            cols=st.columns(7)
            for col,n in zip(cols,week):
                if not n:col.write(' ');continue
                dt=date(year,month,n);count=sum(len(r['throws']) for r in monthdays.get(dt,[]));symbol='🟩' if count>=100 else '🟢' if count else '·';col.markdown(f'{n} {symbol}')
        st.caption('Mandag → søndag · 🟢 1–99 piler · 🟩 100+ piler. Tomme dager er helt greit.')
        a,b=st.columns(2);a.metric('Treningsdager',len(monthdays));b.metric('Piler',sum(len(r['throws']) for rs in monthdays.values() for r in rs))
        if monthdays:
            dt=st.selectbox('Se en treningsdag',sorted(monthdays,reverse=True));st.dataframe(pd.DataFrame([{'Mål':r['target'],'Tid':datetime.fromisoformat(r['at']).astimezone(TZ).strftime('%H:%M'),'Piler':len(r['throws']),'Treff':r['throws'].count('1'),'Beste rekke':longest(r['throws'])} for r in monthdays[dt]]),hide_index=True)
    elif nav=='Mål':
        st.subheader('Dine mål'); labels={'streak':'Treff på rad','percent':'Treffprosent','darts':'Antall piler','tests':'100-kasttester','rating':'Skill Rating'}; periods={'all':'Uten tidsfrist','week':'Denne uken','month':'Denne måneden'}
        with st.expander('Nytt mål'):
            k=st.selectbox('Måltype',list(labels),format_func=labels.get);period=st.selectbox('Periode',['all'] if k=='rating' else list(periods),format_func=periods.get);lim={'streak':2000,'percent':100,'darts':1000000,'tests':10000,'rating':1000}[k];amount=st.number_input('Målverdi',min_value=1,max_value=lim,value=min(lim,20),key='goal_amount_'+k)
            if st.button('Opprett mål'):
                try:db.add_goal(player,target,k,int(amount),period)
                except Exception:st.error('Kunne ikke opprette mål.')
                else:st.rerun()
        goals=safe(db.goals,player) or [];today=datetime.now(TZ).date()
        for g in goals:
            rs=rows_for(player,g['target']);period=g['period'];k=g['kind'];s=stats(rs)
            if period!='all':
                start=today-timedelta(days=today.weekday()) if period=='week' else today.replace(day=1);s=stats([r for r in rs if start<=day(r['at'])<=today])
            v={'streak':s['best'],'percent':s['p'] or 0,'darts':s['n'],'tests':s['tests'],'rating':s['rating'] or 0}[k];eligible=(k!='percent' or s['n']>=100) and (k!='rating' or s['base'] is not None);done=v>=g['amount'] and eligible
            with st.container(border=True):
                st.write(f'{"🏆 " if done else ""}{labels[k]} · {g["target"]} · {periods[period]}');st.progress(min(1.,v/g['amount']),text=f'{fmt(v)} / {g["amount"]}'+(' · Oppnådd!' if done else ''))
                if not eligible:st.caption('Krever minst 100 kast for prosentmål eller fullført kalibrering for ratingmål.')
                with st.expander('Arkiver mål'):
                    if st.button('Bekreft arkivering',key=g['id']):
                        try:db.archive(player,g['id'])
                        except Exception:st.error('Kunne ikke arkivere.')
                        else:st.rerun()
with st.expander('Data og personvern'):
    st.caption('Tillitsbasert klubb: alle som åpner nettsiden kan se spillernavn og historikk og registrere resultater for andre. Bruk kallenavn. Ingen sletting av økter i appen.')
    own=[r for r in allrows if r['player_id']==player]
    st.download_button('Eksporter spillerhistorikk (JSON)',json.dumps({'player':names[player],'sessions':own},ensure_ascii=False,indent=2),file_name='ho20-historikk.json',mime='application/json')
    if own:
        export=pd.DataFrame([{'Dato':r['at'],'Mål':r['target'],'Modus':r['mode'],'Kast':len(r['throws']),'Treff':r['throws'].count('1'),'Beste rekke':longest(r['throws']),'Kastlogg':r['throws']} for r in own]);st.download_button('Eksporter CSV',export.to_csv(index=False,sep=';').encode('utf-8-sig'),file_name='ho20-historikk.csv',mime='text/csv')
st.caption('Ingen treningspress. Ingen ratingtap ved pause. Bare dart.')
