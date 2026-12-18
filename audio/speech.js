export default function({parentElement:root, data, setTriggerValue}){
  const box=root.querySelector("div"), [read,stop,replay]=box.querySelectorAll("button");
  const note=box.querySelector("span"), synth=data.mp3 ? null : window.speechSynthesis;
  box.dir=data.lang==="ar-EG"?"rtl":"ltr";
  read.textContent=data.read;
  stop.textContent=data.stop;
  replay.textContent=data.replay;
  const scene=data.lang+"|"+data.text;
  if(box.scene!==scene){
    box.scene=scene;
    box.pending=null;
    box.played=false;
    note.textContent="";
  }
  let voices=[], current=null, timer, loadingTimer, audio=null;
  function refresh(){
    const available=synth?.getVoices() || [];
    if(available.length){clearTimeout(loadingTimer);read.disabled=false;}
    voices=available.filter(v=>v.localService &&
      v.lang.toLowerCase().split(/[-_]/)[0]===data.lang.slice(0,2));
    voices.sort((a,b)=>Number(b.lang===data.lang)-Number(a.lang===data.lang));
  }
  function ready(){
    clearTimeout(timer);
    current=null;
    stop.disabled=true;
    note.textContent="";
  }
  function stopPlayback(){
    const speaking=current!==null;
    ready();
    if(audio){audio.pause();audio=null;}
    if(speaking)synth.cancel();
  }
  function cancel(){
    box.pending=null;
    stopPlayback();
  }
  function failed(message){
    ready();
    note.textContent=message;
  }
  function playFile(received=false){
    if(!data.audio && !received){
      box.pending=String(performance.now());
      note.textContent=data.loading;
      setTriggerValue("render",box.pending);
      return;
    }
    if(!data.audio){failed(voices.length?data.error:data.missing);return;}
    const mime=data.mp3?"audio/mpeg":"audio/wav";
    const player=audio=new Audio("data:"+mime+";base64,"+data.audio);
    stop.disabled=false;
    player.onended=()=>{if(audio===player)ready();};
    player.play().catch(()=>{if(audio===player)failed(data.error);});
  }
  function say(options){
    if(!options.length){playFile();return;}
    const msg=current=new SpeechSynthesisUtterance(data.text);
    msg.lang=data.lang;
    msg.voice=options.shift();
    const retry=()=>{
      if(current!==msg)return;
      current=null;
      clearTimeout(timer);
      synth.cancel();
      say(options);
    };
    msg.onstart=()=>{if(current===msg)clearTimeout(timer);};
    msg.onend=()=>{if(current===msg)ready();};
    msg.onerror=retry;
    timer=setTimeout(retry,4000);
    try{synth.speak(msg);}catch{retry();}
  }
  function play(){
    cancel();
    box.played=true;
    replay.disabled=stop.disabled=false;
    refresh();
    if(data.audio || !synth || !window.SpeechSynthesisUtterance){playFile();return;}
    if(synth.pending || synth.speaking)synth.cancel();
    if(synth.paused)synth.resume();
    say([...voices]);
  }
  read.onclick=replay.onclick=play;
  read.disabled=false;
  stop.onclick=cancel;
  replay.disabled=!box.played;
  stop.disabled=!box.pending;
  // Ask for voices on mount, so speak() still runs in the click handler.
  if(synth && !box.played){
    read.disabled=true;
    loadingTimer=setTimeout(()=>{read.disabled=false;},1200);
  }
  synth?.addEventListener("voiceschanged",refresh);
  refresh();
  if(box.pending && box.pending===data.request){
    box.pending=null;
    note.textContent="";
    playFile(true);
  }
  return ()=>{
    clearTimeout(loadingTimer);
    synth?.removeEventListener("voiceschanged",refresh);
    stopPlayback();
  };
}
