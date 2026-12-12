(function(){
const box=document.querySelector('[data-gkd-release]');
if(!box)return;
const version=box.querySelector('[data-version]'),apk=box.querySelector('[data-apk]'),status=box.querySelector('[data-release-status]');
fetch('https://api.github.com/repos/gkd-kit/gkd/releases/latest',{headers:{Accept:'application/vnd.github+json'}})
.then(r=>{if(!r.ok)throw Error('release api '+r.status);return r.json()})
.then(d=>{
 const assets=(d.assets||[]).filter(a=>/\.apk$/i.test(a.name));
 const preferred=assets.find(a=>/universal|arm64|release/i.test(a.name))||assets[0];
 if(version)version.textContent=(d.tag_name||'最新正式版')+(d.published_at?' · '+new Date(d.published_at).toLocaleDateString('zh-CN'):'');
 if(preferred&&apk){apk.href=preferred.browser_download_url;apk.hidden=false;apk.textContent='下载 APK · '+preferred.name;}
 if(status)status.textContent=assets.length?'已同步 GitHub 最新正式版':'已获取版本信息；APK 资产请在发布页查看';
})
.catch(()=>{if(status)status.textContent='暂时无法读取实时版本；可使用备用官方发布入口。';});
})();