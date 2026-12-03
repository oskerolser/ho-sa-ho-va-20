"""Strict, single-turn speech commands. No audio or credentials on server."""
import re
from training import capacity, record, undo

def context(d):
    return {'group':d['group'], 'player':d['active'], 'revision':d['revision']}

def apply_voice(d, event):
    if not isinstance(event,dict) or d['at'] or any(event.get(k)!=v for k,v in context(d).items()):
        return False,'Kommandoen er utløpt. Ingen kast registrert.'
    text=event.get('text')
    if not isinstance(text,str) or len(text)>100:
        return False,'Ugyldig kommando.'
    words=re.sub(r'[,.;!?]+',' ',text.casefold()).split()
    if words==['angre']:
        # Undo only the currently selected player's own most recent event.
        if not d['events'] or d['events'][-1][0]!=d['active']:
            return False,'Siste kast tilhører en annen spiller eller finnes ikke. Bruk Angre-knappen.'
        return undo(d),'Siste kast angret.'
    if not 1<=len(words)<=3 or any(w not in ('treff','bom') for w in words):
        return False,'Ikke gjenkjent. Si treff, bom eller angre. Ingen kast registrert.'
    p=d['active']; n=len(d['logs'][p]); remaining=capacity(d)-n
    if d['auto'] and len(d['players'])>1:remaining=min(remaining,3-d['turn_count'])
    if len(words)>remaining:
        return False,'For mange kast for denne turen. Ingen kast registrert.'
    for i,w in enumerate(words):
        assert record(d,p,'1' if w=='treff' else '0',n+i)
    return True,'Registrert: '+', '.join(words)+'.'
