(()=>{
const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
const languages={
 'Português BR':/🇧🇷|\b(pt[ ._-]?br|por[ ._-]?br|brazilian|brasil|portugues brasileiro)\b/,
 'Português':/🇧🇷|🇵🇹|\b(pt(?:[ ._-]?(br|pt))?|por|portugues[e]?|brazilian|brasil)\b/,
 'Inglês':/🇺🇸|🇬🇧|\b(eng|english|ingles)\b/,
 'Espanhol':/🇪🇸|🇲🇽|\b(esp|spa|spanish|espanol|espanhol|latino|castellano)\b/,
 'Francês':/🇫🇷|\b(fra|fre|french|francais)\b/,
 'Italiano':/🇮🇹|\b(ita|italian[o]?)\b/,
 'Alemão':/🇩🇪|\b(ger|deu|german|deutsch)\b/,
 'Russo':/🇷🇺|\b(rus|russian)\b/,
 'Japonês':/🇯🇵|\b(jpn|jap|japanese)\b/,
 'Dublado':/\b(dublado|dub|dubbed)\b/,
 'Dual / Multi':/\b(dual|multi)(?:[ ._-]?audio)?\b/
}
const quality={'4K':/2160p?|4k|\buhd\b/,'1080p':/1080[pi]?|\bfhd\b/,'720p':/720p?/,'480p':/480p?/}
const style=document.createElement('style')
style.textContent='[data-sf-hide]{display:none!important}'
document.head.append(style)
function refresh(){
 const panels=new Map()
 for(const row of document.querySelectorAll('[class*="stream-"]')){
  if(![...row.classList].some(c=>/^stream-[A-Za-z0-9_-]{5}$/.test(c)))continue
  const panel=row.closest('section')?.parentElement||row.closest('[class*="stream-groups-"]')
  if(!panel)continue
  if(!panels.has(panel))panels.set(panel,[])
  panels.get(panel).push(row)
 }
 panels.forEach((rows,panel)=>{
 let bar=panel.querySelector('sf-bar')
 if(!rows.length){bar?.remove();return}
 if(!bar){
 bar=document.createElement('sf-bar')
 const root=bar.attachShadow({mode:'open'})
 root.innerHTML=`<style>:host{display:block!important;position:sticky!important;top:0!important;z-index:5!important;overflow:visible!important;border-radius:0!important}section{display:block;box-sizing:border-box;min-width:0;color:#f6f5ff;font:14px "Segoe UI",sans-serif;background:#1c2539;border-radius:14px;margin:0 3px 8px;padding:11px 10px 9px;color-scheme:dark;overflow:visible;box-shadow:inset 0 0 0 1px #ffffff13}
div{display:flex;gap:8px;margin-top:8px;align-items:center}
input,select,button{appearance:none;box-sizing:border-box;background-color:#2b354e;color:inherit;border:0;border-radius:9px;box-shadow:inset 0 0 0 1px #4f5b76;padding:0 11px;height:36px;min-width:0;font:inherit;outline:none}
input{display:block;width:100%;padding-left:34px;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' fill='none' stroke='%23bec9e1' stroke-width='1.6'%3E%3Ccircle cx='7' cy='7' r='5'/%3E%3Cpath d='M11 11l4 4'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:10px center}
input::placeholder{color:#c5cce0}
select{flex:1;cursor:pointer;padding-right:25px;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8'%3E%3Cpath d='M1 1l5 5 5-5' fill='none' stroke='%23ced6eb' stroke-width='1.6'/%3E%3C/svg%3E") no-repeat right 11px center #2b354e}
button{margin-left:auto;box-shadow:none;color:#d2c3ff;cursor:pointer;height:26px;padding:0 10px;font-weight:600}
button:hover,select:hover{background-color:#374362}
:focus-visible,input:focus{box-shadow:inset 0 0 0 2px #ab97ff}
span{color:#cad1e5;font-size:12px}</style><section><input type=search placeholder="Pesquisar por nome ou arquivo" aria-label="Nome"><div><select aria-label="Qualidade"><option value="">Qualidade</option></select><select aria-label="Áudio" title="Áudio estimado pela descrição da fonte"><option value="">Áudio</option></select></div><div><span></span><button>Limpar</button></div></section>`
 const [q,a]=root.querySelectorAll('select')
 for(const k in quality)q.add(new Option(k,k))
 for(const k of [...Object.keys(languages),'Não informado'])a.add(new Option(k,k))
 root.addEventListener('click',e=>{if(e.target.matches('input,select'))e.target.focus()});root.querySelector('button').onclick=()=>{root.querySelector('input').value=q.value=a.value='';refresh()}
 for(const ev of ['pointerdown','pointerup','mousedown','mouseup','keydown','keyup','click','input','change'])root.addEventListener(ev,e=>{e.stopPropagation();if(ev==='input'||ev==='change')refresh()})
 panel.prepend(bar)
 }
 const root=bar.shadowRoot,[q,a]=root.querySelectorAll('select')
 const terms=norm(root.querySelector('input').value).trim().split(/\s+/)
 let count=0
 for(const row of rows){
 const s=norm([...row.querySelectorAll('[class*="name-"],[class*="description-"],[class*="badges-"]')].map(el=>el.textContent).join(' '+String.fromCharCode(10))+' '+row.textContent+' '+[...row.querySelectorAll('img')].map(i=>i.alt).join(' '))
 const audio=s.replace(/\b(subs?|subtitles?|legendas?|legendado)\b[^\n]*/g,'')
 const ok=terms.every(t=>s.includes(t))&&(!q.value||quality[q.value].test(s))&&(!a.value||(languages[a.value]?.test(audio)??!Object.values(languages).some(r=>r.test(audio))))
 row.toggleAttribute('data-sf-hide',!ok)
 if(ok)count++
 }
 root.querySelector('span').textContent=count+' de '+rows.length+' fontes'
 })
}
let pending=false
new MutationObserver(()=>{if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;refresh()})}}).observe(document.body,{childList:true,subtree:true,characterData:true})
refresh()
})()


