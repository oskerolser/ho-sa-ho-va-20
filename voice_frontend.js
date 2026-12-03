export default function({parentElement,data,setTriggerValue}) {
  const button=parentElement.querySelector('.mic');
  const cancel=parentElement.querySelector('.cancel');
  const status=parentElement.querySelector('.status');
  const Speech=window.SpeechRecognition || window.webkitSpeechRecognition;
  let rec=null, disposed=false, sent=false;
  function stop() { if(rec) { const r=rec;rec=null;try{r.abort()}catch{} } }
  function idle(msg) { button.disabled=!Speech||data.disabled;cancel.hidden=true;status.textContent=msg; }
  idle(!Speech?'Denne nettleseren støtter ikke talegjenkjenning. Bruk knappene.':data.disabled?'Ingen flere kast på denne turen.':'Si f.eks. «treff, bom, treff».');
  cancel.onclick=()=>{stop();idle('Avbrutt. Ingen kast registrert.');};
  button.onclick=()=>{
    if(!Speech||rec||disposed||data.disabled)return;
    sent=false;
    const r=new Speech();rec=r;r.lang='nb-NO';r.continuous=false;r.interimResults=false;r.maxAlternatives=1;
    button.disabled=true;cancel.hidden=false;status.textContent='Lytter for '+data.name+' …';
    r.onresult=e=>{
      if(disposed||rec!==r||sent)return;
      const parts=[];
      for(let i=e.resultIndex;i<e.results.length;i++)if(e.results[i].isFinal)parts.push(e.results[i][0].transcript);
      if(!parts.length)return;
      sent=true;const text=parts.join(' ').trim();
      status.textContent='Hørte: '+text;cancel.hidden=true;
      // One event with snapshot; Python validates the exact phrase and revision.
      setTriggerValue('command',{group:data.group,player:data.player,revision:data.revision,text});
      stop();
    };
    r.onerror=e=>{if(disposed||rec!==r)return;rec=null;idle('Mikrofon/tale: '+e.error+'. Prøv igjen eller bruk knappene.');};
    r.onend=()=>{if(disposed||rec!==r)return;rec=null;if(!sent)idle('Ingen kommando registrert. Prøv igjen.');};
    try{r.start()}catch{stop();idle('Kunne ikke starte mikrofonen.');}
  };
  return ()=>{disposed=true;stop();button.onclick=null;cancel.onclick=null;};
}
