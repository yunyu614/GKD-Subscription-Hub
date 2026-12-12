(function(){
 const boxes=document.querySelectorAll('[data-gkd-release]');
 if(!boxes.length)return;
 fetch('./data/gkd-releases.json').then(r=>{if(!r.ok)throw Error('本站版本索引暂不可用');return r.json()}).then(d=>{
  const latest=(d.releases||[]).find(x=>!x.prerelease&&!x.draft);
  boxes.forEach(box=>{
   const version=box.querySelector('[data-version]'),first=box.querySelector('[data-apk]'),status=box.querySelector('[data-release-status]');
   const asset=latest?.assets?.[0];
   if(version)version.textContent=(latest?.tag||d.latest_stable_tag||'GKD Android')+' · 正式版';
   if(first&&asset){first.href=asset.download_url;first.hidden=false;first.textContent='直接下载 APK · '+asset.name;first.removeAttribute('target');first.rel='noopener'}
   if(status)status.textContent=asset?'已同步 '+(d.releases||[]).length+' 个官方版本 · 最近同步 '+new Date(d.synced_at).toLocaleDateString('zh-CN'):'最新正式版暂未提供 APK 资产';
   box.querySelectorAll('a').forEach(a=>{if(a.href.includes('github.com/gkd-kit/gkd/releases/latest')||a.href.endsWith('github.com/gkd-kit/gkd/releases')){a.href='./download.html';a.removeAttribute('target');a.textContent='全部版本与下载';}});
  });
 }).catch(()=>{boxes.forEach(box=>{const status=box.querySelector('[data-release-status]');if(status)status.textContent='本站版本索引暂时不可用；请稍后重试。';});});
})();