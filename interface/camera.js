export default function({parentElement: root, data, setTriggerValue}) {
  const el=root.querySelector("section"), video=el.querySelector("video");
  const [image,depth]=el.querySelectorAll("img");
  const start=el.querySelector("#start"), stop=el.querySelector("#stop");
  const status=el.querySelector("span"), guide=el.querySelector("p");
  el.dir=data.dir;
  start.textContent=data.start;
  stop.textContent=data.stop;
  const end=(notify=true)=>{
    clearTimeout(el.timer);
    clearInterval(el.watch);
    if(video.srcObject) video.srcObject.getTracks().forEach(track=>track.stop());
    video.srcObject=null;
    el.stream=null;
    image.hidden=depth.hidden=true;
    image.removeAttribute("src");
    depth.removeAttribute("src");
    guide.textContent="";
    start.disabled=false;
    stop.disabled=true;
    status.textContent=data.waiting;
    if(el.spoke) window.speechSynthesis?.cancel();
    if(notify) setTriggerValue("frame",{stop:true});
  };
  const send=()=>{
    if(!el.stream || !video.videoWidth) return;
    const canvas=document.createElement("canvas");
    const scale=Math.min(1,640/Math.max(video.videoWidth,video.videoHeight));
    canvas.width=Math.round(video.videoWidth*scale);
    canvas.height=Math.round(video.videoHeight*scale);
    canvas.getContext("2d").drawImage(video,0,0,canvas.width,canvas.height);
    const jpeg=canvas.toDataURL("image/jpeg",.82).split(",")[1];
    setTriggerValue("frame",{stream:el.stream,id:++el.frameNumber,jpeg});
  };
  if(!el.stream) status.textContent=data.waiting;
  stop.onclick=()=>end();
  start.onclick=async()=>{
    start.disabled=true;
    stop.disabled=false;
    status.textContent=data.loading;
    const token=el.stream=crypto.randomUUID();
    el.frameNumber=0;
    el.watch=setInterval(()=>{ if(!el.isConnected) end(false); },250);
    try {
      const stream=await navigator.mediaDevices.getUserMedia({video:{width:{ideal:640}},audio:false});
      if(el.stream!==token || !el.isConnected){stream.getTracks().forEach(t=>t.stop());return}
      video.srcObject=stream;
      stream.getVideoTracks()[0].onended=()=>end();
      await video.play();
      send();
    }catch(e){end(false);status.textContent=data.error}
  };
  const r=data.reply;
  if(!el.stream || r.stream!==el.stream) return;
  if(r.error){end(false);status.textContent=data.failed;return}
  if(r.id!==el.frameNumber || el.last===r.stream+r.id) return;
  el.last=r.stream+r.id;
  image.src="data:image/jpeg;base64,"+r.image;
  image.hidden=false;
  depth.hidden=!r.depth;
  if(r.depth) depth.src="data:image/jpeg;base64,"+r.depth;
  status.textContent=r.status;
  guide.textContent=r.text;
  if (data.voice && Date.now()-(el.spoke||0)>5000 && el.said!==r.text) {
    const synth = window.speechSynthesis;
    const voice = synth?.getVoices().find(v => v.localService &&
      v.lang.toLowerCase().split(/[-_]/)[0] === data.lang.slice(0,2));
    if (voice && window.SpeechSynthesisUtterance) {
      const msg = new SpeechSynthesisUtterance(guide.textContent);
      msg.lang = data.lang;
      msg.voice = voice;
      msg.onerror = () => { if(el.stream) status.textContent = data.missing; };
      synth.cancel();
      synth.speak(msg);
      el.said=r.text;
      el.spoke=Date.now();
    } else {
      status.textContent += " · "+data.missing;
    }
  }
  el.timer=setTimeout(send,45);
}
