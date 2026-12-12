(function(){
 const boxes=document.querySelectorAll('[data-gkd-release]');
 if(!boxes.length)return;
 fetch('./data/gkd-releases.json').then(r=>{if(!r.ok)throw Error('本站版本索引暂不可用');return r.json()}).then(d=>{
  const latest=(d.releases||[]).find(x=>!x.prerelease&&!x.draft);
  boxes.forEach(box=>{
   const version=box.querySelector('[data-version]'),status=box.querySelector('[data-release-status]');
   if(version)version.textContent=(latest?.tag||d.latest_stable_tag||'GKD Android')+' 正式版';
   if(status)status.textContent='已收录 '+(d.releases||[]).length+' 个官方版本 · 最近同步 '+new Date(d.synced_at).toLocaleDateString('zh-CN');
  });
 }).catch(()=>{
  boxes.forEach(box=>{
   const version=box.querySelector('[data-version]'),status=box.querySelector('[data-release-status]');
   if(version)version.textContent='版本索引暂不可用';
   if(status)status.textContent='点击进入下载中心查看同步状态';
  });
 });
})();