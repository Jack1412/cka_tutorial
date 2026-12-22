// 每一项按天和栏目分开保存，隐私模式下仍允许阅读。
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
const id=document.body.dataset.day, prefix="cka42/";
function read(key){try{return localStorage.getItem(prefix+key)||""}catch{return ""}}
function write(key,v){try{localStorage.setItem(prefix+key,v)}catch{$("#notice").textContent="浏览器禁止本地存储，请复制笔记留存。"}}
if(location.protocol==="file:") $("#notice").textContent="直接打开可阅读。跨页进度请用首页说明中的本地服务器，笔记只保存在当前浏览器和地址。";
all("[data-save]").forEach(el=>{
 const key=id+"/"+el.dataset.save;
 if(el.type==="checkbox") el.checked=read(key)==="1";else el.value=read(key);
 el.oninput=()=>{write(key,el.type==="checkbox"?Number(el.checked):el.value);score()};
});
function score(){
 if(!$("#total"))return;
 let sum=0;
 all("input[type=number]").forEach(el=>{sum+=Math.max(0,Math.min(+el.max,+el.value||0))});
 $("#total").textContent=sum+" / 100";
}
score();
all(".copy").forEach(b=>b.onclick=async()=>{
 const p=b.closest(".terminal").querySelector("pre");
 try{await navigator.clipboard.writeText(p.textContent);b.textContent="已复制"}catch{const r=document.createRange();r.selectNodeContents(p);getSelection().removeAllRanges();getSelection().addRange(r);b.textContent="已选中，请手动复制"}
});
if($("#search")){
 const cards=all(".card");let n=0;
 cards.forEach(c=>{if(read(c.dataset.n+"/done")==="1"){c.classList.add("done");c.querySelector("span").textContent="✓ 已完成 · 复习";n++}});
 $("#progress").value=n;$("#num").textContent=n+" / 42";
 $("#resume").href=(cards.find(c=>!c.classList.contains("done"))||cards[0]).href;
 $("#search").oninput=e=>{const q=e.target.value.trim().toLowerCase();cards.forEach(c=>c.hidden=!c.textContent.toLowerCase().includes(q));all(".week").forEach(w=>w.hidden=!w.querySelector(".card:not([hidden])"));$("#empty").hidden=cards.some(c=>!c.hidden)};
}
if($("#clock")){
 // 保存截止时间，页面刷新不能延长考试。
 const key=id+"/end";
 function tick(){
 const end=+read(key),t=end?Math.max(0,Math.ceil((end-Date.now())/1000)):7200;
 $("#clock").textContent=[Math.floor(t/60),t%60].map(n=>String(n).padStart(2,"0")).join(":");
 $("#start").disabled=!!end;$("#start").textContent=end?(t?"计时中":"时间到"):"开始计时";
 }
 $("#start").onclick=()=>{write(key,Date.now()+7200000);tick()};
 $("#stop").onclick=()=>{if(confirm("重置本次计时？评分和笔记会保留。")){write(key,"");tick()}};
 tick();setInterval(tick,1000);
}
if($("#export"))$("#export").onclick=()=>{
 const text=all("textarea").map(t=>"## "+t.getAttribute("aria-label")+"\n"+t.value).join("\n\n");
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([text],{type:"text/plain"}));a.download="day"+id+"-"+document.body.dataset.part+".md";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
};
// 首页锚点应直接打开准备指南。
function openGuide(){if(location.hash==="#setup" && $("#setup"))$("#setup").open=true}
openGuide();window.addEventListener("hashchange",openGuide);
