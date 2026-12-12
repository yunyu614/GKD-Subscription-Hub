(function(){
const box=document.querySelector('[data-gkd-release]');
if(!box)return;
const version=box.querySelector('[data-version]'),first=box.querySelector('[data-apk]'),status=box.querySelector('[data-release-status]');
fetch('https://api.github.com/repos/gkd-kit/gkd/releases/latest',{headers:{Accept:'application/vnd.github+json'}})
.then(r=>{if(!r.ok)throw Error('release api '+r.status);return r.json()})
.then(d=>{
 const assets=(d.assets||[]).filter(a=>/\.apk$/i.test(a.name));
 const rank=a=>/universal/i.test(a.name)?0:/arm64|arm64-v8a/i.test(a.name)?1:/armeabi-v7a/i.test(a.name)?2:3;
 assets.sort((a,b)=>rank(a)-rank(b));
 if(version)version.textContent=(d.tag_name||'最新正式版')+(d.published_at?' · '+new Date(d.published_at).toLocaleDateString('zh-CN'):'');
 if(assets.length&&first){
  first.href=assets[0].browser_download_url;first.hidden=false;first.textContent='下载推荐 APK · '+assets[0].name;
  const parent=first.parentElement;
  assets.slice(1).forEach(a=>{const link=document.createElement('a');link.className='ghost';link.href=a.browser_download_url;link.textContent=a.name;link.rel='noopener';parent.insertBefore(link,parent.querySelector('.ghost'));});
 }
 if(status)status.textContent=assets.length?'已同步官方最新正式版 · '+assets.length+' 个 APK 安装包':'已获取版本信息；当前发布未附 APK，请查看版本说明';
})
.catch(()=>{if(status)status.textContent='暂时无法读取实时版本；备用入口可查看官方发布资产。';});
})();