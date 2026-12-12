const list=document.getElementById('releaseList'),sync=document.getElementById('syncInfo');let releases=[],filter='stable';
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const size=n=>n==null?'大小未知':n>=1048576?(n/1048576).toFixed(2)+' MB':(n/1024).toFixed(0)+' KB';
const date=s=>s?new Date(s).toLocaleString('zh-CN',{hour12:false}):'发布时间未知';
function isOfficialApk(url){try{const u=new URL(url);return u.protocol==='https:'&&u.hostname==='github.com'&&u.pathname.startsWith('/gkd-kit/gkd/releases/download/')&&u.pathname.toLowerCase().endsWith('.apk')}catch{return false}}
function draw(){
 const rows=releases.filter(r=>!r.draft&&(filter==='all'||(filter==='stable'?!r.prerelease:!!r.prerelease)));
 list.innerHTML=rows.length?rows.map(r=>{
  const assets=(r.assets||[]).filter(a=>String(a.name||'').toLowerCase().endsWith('.apk'));
  const valid=assets.filter(a=>isOfficialApk(a.download_url));
  return '<article class="release-item"><div class="release-head"><div><h3>'+esc(r.name||r.tag)+'</h3><div class="release-meta">'+esc(r.tag)+' · '+date(r.published_at)+'</div></div><span class="tag '+(r.prerelease?'warn':'ok')+'">'+(r.prerelease?'预览版':'正式版')+'</span></div><div class="release-assets">'+(valid.length?valid.map(a=>'<div class="asset-row"><div class="asset-info"><div class="asset-name">'+esc(a.name)+'</div><div class="asset-detail">'+esc(a.arch||a.architecture||'未区分架构')+' · '+size(a.size)+'</div>'+(a.digest?'<div class="asset-detail">SHA-256：<code>'+esc(a.digest.replace(/^sha256:/i,''))+'</code></div>':'')+'</div><a class="asset-download" href="'+esc(a.download_url)+'" rel="noopener">直接下载 APK</a></div>').join(''):'<div class="release-error">此版本没有可验证的官方 APK 直链。</div>')+'</div>'+(r.body?'<details class="release-notes"><summary>查看此版本更新说明</summary><pre>'+esc(r.body)+'</pre></details>':'')+'</article>';
 }).join(''):'<div class="empty">当前筛选下没有可展示的版本。</div>';
}
document.querySelectorAll('[data-filter]').forEach(b=>b.addEventListener('click',()=>{filter=b.dataset.filter;document.querySelectorAll('[data-filter]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));draw()}));
fetch('./data/gkd-releases.json').then(r=>{if(!r.ok)throw Error('本站版本索引暂不可用');return r.json()}).then(d=>{releases=d.releases||[];sync.textContent='最近同步：'+date(d.synced_at)+' · '+releases.length+' 个版本 · 最新正式版 '+(d.latest_stable_tag||'未知');draw()}).catch(e=>{list.innerHTML='<div class="release-error">'+esc(e.message)+'。请稍后重试；页面不会要求你跳转到 Releases 页面寻找 APK。</div>';sync.textContent='无法读取本站版本索引。'});
