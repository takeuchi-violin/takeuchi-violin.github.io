// 写真の拡大表示と、写真1枚分の表示部品（index.html と photos.html で共用）
(function(){
var esc=function(t){return String(t==null?'':t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});};
var list=(window.PHOTOS||[]).slice();
var css=document.createElement('style');
css.textContent='.ph-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(125px,1fr));gap:10px}'+
'.ph-btn{padding:0;border:0;background:#ECE8E2;border-radius:6px;overflow:hidden;cursor:pointer;aspect-ratio:4/3;display:block;width:100%}'+
'.ph-btn img{width:100%;height:100%;object-fit:cover;object-position:50% 15%;display:block}'+
'.ph-btn:focus-visible,.ph-dlg button:focus-visible{outline:3px solid #7A2E2E;outline-offset:2px}'+
'.ph-dlg{border:0;padding:0;background:#1F1A14;color:#FFFFFF;width:100vw;height:100vh;height:100dvh;max-width:none;max-height:none}'+
'.ph-in{height:100%;display:flex;flex-direction:column;box-sizing:border-box;padding:12px;gap:12px}'+
'.ph-in img{flex:1;min-height:0;width:100%;object-fit:contain}'+
'.ph-bar{display:flex;gap:10px;justify-content:center}'+
".ph-dlg p{margin:0;text-align:center;font:15px/1.6 'Noto Sans JP',sans-serif}"+
".ph-dlg button{min-height:44px;padding:8px 20px;border:1px solid #FFFFFF;border-radius:999px;background:transparent;color:#FFFFFF;font:14px 'Noto Sans JP',sans-serif;cursor:pointer}"+
'.ph-dlg button:disabled{opacity:.35}';
document.head.appendChild(css);
var dlg,set=[],at=0;
function show(){
 var p=set[at], d=p.date.split('-');
 dlg.querySelector('img').src=p.file;
 dlg.querySelector('img').alt=p.caption||p.title||'ライブの写真';
 dlg.querySelector('p').textContent=[p.date?+d[0]+'年'+(+d[1])+'月'+(+d[2])+'日':'',p.place,p.caption||p.title].filter(Boolean).join('　');
 dlg.querySelector('.p').disabled=at===0; dlg.querySelector('.n').disabled=at===set.length-1;
}
function move(n){ if(at+n>=0&&at+n<set.length){at+=n;show();} }
function open(file){
 if(!dlg){
  dlg=document.createElement('dialog'); dlg.className='ph-dlg'; dlg.setAttribute('aria-label','写真の拡大表示');
  dlg.innerHTML='<div class="ph-in"><img alt=""><p></p><div class="ph-bar"><button type="button" class="p">‹ 前へ</button><button type="button" class="c">閉じる</button><button type="button" class="n">次へ ›</button></div></div>';
  document.body.appendChild(dlg);
  dlg.querySelector('.p').onclick=function(){move(-1);}; dlg.querySelector('.n').onclick=function(){move(1);};
  dlg.querySelector('.c').onclick=function(){dlg.close();};
  dlg.addEventListener('keydown',function(e){if(e.key==='ArrowLeft')move(-1);if(e.key==='ArrowRight')move(1);});
 }
 var hit=list.filter(function(p){return p.file===file;})[0]; if(!hit) return;
 set=list.filter(function(p){return p.date===hit.date&&(p.date||p.title===hit.title);}); at=set.indexOf(hit); show(); dlg.showModal();
}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.ph-btn'); if(b) open(b.getAttribute('data-file'));});
window.PhotoView={
 esc:esc, list:list,
 on:function(date){return list.filter(function(p){return p.date===date;});},
 grid:function(ps){return '<div class="ph-grid">'+ps.map(function(p,i){return '<button type="button" class="ph-btn" data-file="'+esc(p.file)+'" aria-label="写真'+(i+1)+'を大きく見る"><img loading="lazy" src="'+esc(p.thumb||p.file)+'" alt="'+esc(p.caption||p.title||'ライブの写真')+'"></button>';}).join('')+'</div>';}
};
})();
