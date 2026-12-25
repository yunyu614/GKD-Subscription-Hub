const $=id=>document.getElementById(id);
let all=[],states=[],ruleItems=[],rulesOpen=false;
const favs=()=>GKDFavorites.read();
function toggleFav(id){return GKDFavorites.toggle(id).ok}
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const enc=encodeURIComponent;

// Filter vocabulary and view state for the catalog.
const STATUS_FILTERS=[['','全部'],['listed','已收录'],['needs_review','待核验'],['archived','已归档'],['restricted','禁止传播档案']];
const GROUP_ORDER=['综合订阅','个人订阅','专项订阅','补充规则','整合订阅','目录与历史','其他'];
const STATUS_RANK={listed:0,needs_review:1,archived:2,restricted:3,broken:4};
const RULES_PREVIEW=5;
const ui={q:'',state:'',group:'',sort:'default'};

const snapshot=id=>states.find(v=>v.id===id)||{};
// Same publication rule as the detail page: only verified listed entries expose import URLs.
const canCopy=x=>x.status==='listed'&&x.verification_status==='verified'&&(x.subscription_urls||[]).length>0;
function daysSince(iso){if(!iso)return null;const t=Date.parse(iso);return Number.isNaN(t)?null:Math.floor((Date.now()-t)/86400000)}
function rel(days){if(days===null)return '未知';if(days<=0)return '今天';if(days<30)return days+' 天前';if(days<345)return Math.round(days/30)+' 个月前';return (Math.round(days/36.5)/10)+' 年前'}
function routeState(x,url){const c=(snapshot(x.id).checks||[]).find(v=>v.type==='subscription'&&v.url===url)||{};return c.ok===true?'ok':c.ok===false&&c.availability!=='unknown'?'bad':c.ok===false?'unknown':'none'}
function health(x){
  const routes=x.subscription_urls||[];
  if(!routes.length)return {key:'none',text:'无订阅线路',total:0,bad:0};
  const bad=routes.filter(u=>routeState(x,u.url)==='bad').length;
  const unknown=routes.filter(u=>routeState(x,u.url)==='unknown'||routeState(x,u.url)==='none').length;
  if(bad)return {key:'bad',text:bad+' 条线路异常',total:routes.length,bad};
  if(unknown)return {key:'unknown',text:unknown+' 条线路未确认',total:routes.length,bad:0};
  return {key:'ok',text:routes.length+' 条线路正常',total:routes.length,bad:0};
}
function pushNote(x){
  const meta=snapshot(x.id).repo_metadata||{};
  if(meta.archived)return '仓库已归档';
  const days=daysSince(meta.pushed_at);
  if(days===null)return '推送时间未知';
  if(days>=180)return '<span class="stale">超过半年未推送</span>';
  return rel(days)+'推送';
}
function tag(text,tone){return '<span class="tag'+(tone?' '+tone:'')+'">'+esc(text)+'</span>'}
function tags(x){
  const out=[],review=x.review||{};
  const statusTag={needs_review:['待核验','warn'],archived:['已归档',''],restricted:['作者禁止传播 · 仅档案记录','bad']}[x.status];
  if(statusTag)out.push(tag(statusTag[0],statusTag[1]));
  if(x.recommendation_status==='recommended')out.push(tag('推荐','ok'));
  if(x.status!=='restricted'){
    const pending=review.license_status==='not_found'||review.license_status==='unknown';
    const license=String(review.license_label||'待核验').split(/[（(]/)[0].trim();
    out.push(tag(pending?'许可证待核验':'许可证 '+license,pending?'':'ok'));
  }
  (x.special_badges||[]).filter(b=>!['许可证待核验','作者禁止传播','仅档案记录'].includes(b)).slice(0,3).forEach(b=>out.push(tag(b)));
  return out.join('');
}
function copyButtons(x){
  const urls=x.subscription_urls||[];
  if(urls.length===1)return '<button class="btn primary" type="button" data-copy="'+esc(urls[0].url)+'">复制订阅地址</button>';
  return '<span class="copy-label">复制</span>'+urls.map(u=>'<button class="btn route-btn" type="button" data-copy="'+esc(u.url)+'" title="'+esc(u.url)+'"><i class="dot '+routeState(x,u.url)+'"></i>'+esc(u.label)+'</button>').join('');
}
function card(x){
  const can=canCopy(x),line=health(x),active=favs().includes(x.id);
  const meta=esc((x.repository||'不提供仓库链接').replace('https://github.com/',''))+' · '+esc(x.category_group)+' · '+pushNote(x);
  const reason=x.status==='restricted'?'<span class="lock-note">仅档案记录，不提供订阅入口、复制功能或仓库直链</span>':x.status==='archived'?'<span class="lock-note">上游仓库已归档，不提供订阅入口</span>':(!can?'<span class="lock-note">仍在核验，暂不提供导入入口</span>':'');
  const actions=can?copyButtons(x):(x.repository?'<a class="btn" href="'+esc(x.repository)+'" target="_blank" rel="noopener">仓库 ↗</a>':'');
  return '<article class="source-item'+(x.status==='restricted'?' is-restricted':'')+'" data-id="'+esc(x.id)+'" data-verification="'+esc(x.verification_status||'')+'" data-copy-eligible="'+String(can)+'">'+
    '<div class="source-top"><div class="source-heading"><h3><a href="./source.html?id='+enc(x.id)+'">'+esc(x.name)+'</a></h3><div class="subline">'+meta+'</div></div>'+
    (x.status==='listed'?'<span class="source-health '+line.key+'"><i class="dot"></i>'+esc(line.text)+'</span>':'')+'</div>'+
    '<p class="source-summary">'+esc(x.summary||x.category||'暂无补充说明')+'</p>'+
    '<div class="source-tags">'+tags(x)+'</div>'+
    '<div class="source-actions">'+reason+actions+'<a class="btn" href="./source.html?id='+enc(x.id)+'">详情</a>'+
    '<button class="btn fav-btn" type="button" data-fav="'+esc(x.id)+'" aria-pressed="'+String(active)+'" aria-label="'+(active?'取消收藏 '+esc(x.name):'收藏 '+esc(x.name))+'">'+(active?'已收藏':'收藏')+'</button></div></article>';
}
const countBy=(items,keyOf)=>items.reduce((counts,x)=>{const k=keyOf(x);counts[k]=(counts[k]||0)+1;return counts},{});
function chip(label,count,active,attrs){return '<button type="button" class="chip" aria-pressed="'+String(active)+'"'+attrs+'>'+esc(label)+'<span class="n">'+count+'</span></button>'}
function renderChips(){
  const statusCounts=countBy(all,x=>x.status),groupCounts=countBy(all,x=>x.category_group);
  $('stateChips').innerHTML=STATUS_FILTERS.map(([key,label])=>chip(label,key?statusCounts[key]||0:all.length,ui.state===key,' data-state="'+esc(key)+'"')).join('');
  $('categoryChips').innerHTML=[['','全部']].concat(GROUP_ORDER.filter(g=>groupCounts[g]).map(g=>[g,g])).map(([key,label])=>chip(label,key?groupCounts[key]:all.length,ui.group===key,' data-group="'+esc(key)+'"')).join('');
}
function filtered(){
  const q=ui.q.trim().toLowerCase();
  const items=all.filter(x=>(!ui.state||x.status===ui.state)&&(!ui.group||x.category_group===ui.group)&&(!q||[x.name,x.summary,x.repository,x.notes,x.category,x.review?.license_label].join(' ').toLowerCase().includes(q)));
  if(ui.sort==='pushed')return items.sort((a,b)=>String((snapshot(b.id).repo_metadata||{}).pushed_at||'').localeCompare(String((snapshot(a.id).repo_metadata||{}).pushed_at||'')));
  if(ui.sort==='name')return items.sort((a,b)=>a.name.localeCompare(b.name,'zh-CN'));
  return items.sort((a,b)=>(STATUS_RANK[a.status]??9)-(STATUS_RANK[b.status]??9));
}
function render(){
  const items=filtered(),filtering=Boolean(ui.q.trim())||Boolean(ui.state)||Boolean(ui.group);
  renderChips();
  $('resultCount').textContent=filtering?'符合条件 '+items.length+' 条':'共 '+items.length+' 条来源档案，已收录的排在前面';
  $('catalogRows').innerHTML=items.length?items.map(card).join(''):'<div class="empty">没有找到匹配项目，试试更短的关键词。</div>';
}
$('stateChips').addEventListener('click',e=>{const b=e.target.closest('[data-state]');if(!b)return;ui.state=b.dataset.state;render()});
$('categoryChips').addEventListener('click',e=>{const b=e.target.closest('[data-group]');if(!b)return;ui.group=b.dataset.group;render()});
$('sort').addEventListener('change',e=>{ui.sort=e.target.value;render()});
$('search').addEventListener('input',e=>{ui.q=e.target.value;render()});
$('quickSearch').addEventListener('submit',e=>{e.preventDefault();const q=$('search').value.trim();$('ruleSearch').value=q;$('ruleCategory').value='';render();renderRuleItems();const sourceHit=filtered().length>0,ruleHit=filteredRules().length>0;document.getElementById(!sourceHit&&ruleHit?'ruleCatalog':'catalog').scrollIntoView({behavior:'smooth'})});
$('catalogRows').addEventListener('click',async e=>{
  const fav=e.target.closest('[data-fav]');
  if(fav){const id=fav.dataset.fav,ok=toggleFav(id);render();if(!ok){const target=[...document.querySelectorAll('[data-fav]')].find(x=>x.dataset.fav===id);if(target)target.textContent='保存失败：请检查浏览器存储'}return}
  const b=e.target.closest('[data-copy]');if(!b)return;
  const original=b.innerHTML,ok=await GKDCopy.writeText(b.dataset.copy);
  b.classList.toggle('is-done',ok);b.textContent=ok?'已复制':'复制失败，请手动复制';
  if(ok)setTimeout(()=>{if(b.isConnected){b.classList.remove('is-done');b.innerHTML=original}},1600);
});
$('today').textContent=new Date().toLocaleDateString('zh-CN',{year:'numeric',month:'long',day:'numeric'});
Promise.all([
  fetch('./data/sources.json').then(r=>r.json()),
  fetch('./status/status.json').then(r=>r.json()).catch(()=>({results:[]})),
  fetch('./status/candidates.json').then(r=>r.json()).catch(()=>({candidates:[]}))
]).then(([d,s,c])=>{
  all=d;states=s.results||[];
  const usable=d.filter(canCopy).length,candidates=(c.candidates||[]).length;
  $('sourceCount').textContent=usable;
  $('candidateCount').textContent=candidates;
  $('failedCount').textContent=d.filter(x=>health(x).key==='bad').length;
  $('catalogSummary').textContent=d.length+' 条来源档案 · '+usable+' 条可复制入口 · '+candidates+' 条候选待审';
  render();
  return fetch('./data/rules.json').then(r=>{if(!r.ok)throw Error('HTTP '+r.status);return r.json()});
}).then(d=>{ruleItems=(d.rules||[]).filter(x=>canCopy(all.find(s=>s.id===x.source_id)||{}));$('ruleCategory').innerHTML='<option value="">全部规则类型</option>'+[...new Set(ruleItems.map(x=>x.category).filter(Boolean))].sort().map(x=>'<option value="'+esc(x)+'">'+esc(x)+'</option>').join('');renderRuleItems()}).catch(()=>$('catalogRows').innerHTML='<div class="empty">目录加载失败，请稍后重试。</div>');
fetch('./data/gkd-releases.json').then(r=>r.json()).then(d=>{$('releaseTag').textContent=d.latest_stable_tag||'—'}).catch(()=>{$('releaseTag').textContent='—'});

// Private links are stored only in this browser's localStorage. They are never uploaded.
const PRIVATE_LINKS_KEY='gkd-hub-private-links-v1';
function readPrivateLinks(){try{const value=JSON.parse(localStorage.getItem(PRIVATE_LINKS_KEY)||'[]');return Array.isArray(value)?value.filter(x=>typeof x==='string'):[]}catch(_){return[]}}
function renderPrivateLinks(){
  const host=$('privateLinkRows');if(!host)return;
  const links=readPrivateLinks();
  host.innerHTML=links.length?links.map((url,i)=>'<div class="private-link-row"><code>'+esc(url)+'</code><div class="private-link-actions"><button type="button" class="btn" data-private-copy="'+i+'">复制链接</button><button type="button" class="btn" data-private-remove="'+i+'">移除</button></div></div>').join(''):'<div class="private-empty">这里还没有本机私藏链接。添加后只在当前浏览器显示。</div>';
}
const privateAdd=$('privateLinkAdd');
if(privateAdd){
  privateAdd.addEventListener('click',()=>{
   const input=$('privateLinkInput'),value=input.value.trim();
   let parsed;try{parsed=new URL(value)}catch(_){parsed=null}
   if(!parsed||parsed.protocol!=='https:'||!parsed.hostname){$('privateLinkHint').textContent='请输入有效的 HTTPS 订阅链接。';return}
   const links=readPrivateLinks();if(links.includes(value)){$('privateLinkHint').textContent='这条链接已经保存在本机。';return}
   links.push(value);try{localStorage.setItem(PRIVATE_LINKS_KEY,JSON.stringify(links));input.value='';$('privateLinkHint').textContent='已保存到当前浏览器，不会上传到公开目录。';renderPrivateLinks()}catch(_){$('privateLinkHint').textContent='浏览器本地存储不可用，未能保存。'}
  });
  $('privateLinkRows').addEventListener('click',async e=>{
   const copy=e.target.closest('[data-private-copy]');if(copy){const url=readPrivateLinks()[Number(copy.dataset.privateCopy)];if(url)copy.textContent=await GKDCopy.writeText(url)?'已复制':'复制失败';return}
   const remove=e.target.closest('[data-private-remove]');if(remove){const links=readPrivateLinks();links.splice(Number(remove.dataset.privateRemove),1);try{localStorage.setItem(PRIVATE_LINKS_KEY,JSON.stringify(links));$('privateLinkHint').textContent='已从本机列表移除。';renderPrivateLinks()}catch(_){$('privateLinkHint').textContent='移除失败：浏览器本地存储不可用。'}}
  });
  renderPrivateLinks();
}

// App-level rule index: each row links to the author's original subscription.
function ruleFreshness(x){
  if(!x.source_updated_at)return '<div class="rule-freshness unknown">来源版本日期未注明，建议导入前查看作者仓库。</div>';
  const days=Math.floor((Date.now()-new Date(x.source_updated_at+'T00:00:00Z').getTime())/86400000);
  const old=days>180;
  return '<div class="rule-freshness '+(old?'stale':'current')+'">来源版本 '+esc(x.source_version||'未注明')+' · '+esc(x.source_updated_at)+(old?' · 已超过 180 天，建议先核对上游更新':'')+'</div>';
}
function filteredRules(){
  const q=$('ruleSearch').value.trim().toLowerCase(),cat=$('ruleCategory').value;
  return ruleItems.filter(x=>(!q||[x.app,x.package,x.rule,x.source_name].join(' ').toLowerCase().includes(q))&&(!cat||x.category===cat));
}
function renderRuleItems(){
  const host=$('ruleRows');if(!host)return;
  const rows=filteredRules(),collapsed=!rulesOpen&&!$('ruleSearch').value.trim();
  $('ruleResultCount').textContent='显示 '+rows.length+' / '+ruleItems.length+' 条规则';
  host.innerHTML=rows.length?rows.map((x,i)=>'<article class="rule-item"'+(collapsed&&i>=RULES_PREVIEW?' hidden':'')+'>'+
    '<div class="rule-main"><h3>'+esc(x.app)+'</h3><p>'+esc(x.rule)+'</p></div>'+
    '<button class="btn primary" type="button" data-rule-copy="'+esc(x.source_url)+'">复制整份订阅</button>'+
    '<div class="rule-meta"><span class="tag">'+esc(x.category)+'</span><span>来源：'+esc(x.source_name)+'</span>'+(x.risk_flags?.length?'<span class="tag warn">需留意</span><span>'+esc(x.risk_flags.join('；'))+'</span>':'')+'<a href="./source.html?id='+enc(x.source_id)+'">来源详情</a></div>'+
    ruleFreshness(x)+'</article>').join(''):'<div class="empty">没有找到匹配的规则条目。</div>';
  const toggle=$('ruleToggle');
  toggle.hidden=rulesOpen?rows.length<=RULES_PREVIEW:!collapsed;
  toggle.textContent=rulesOpen?'收起列表':'展开全部 '+rows.length+' 条规则';
  toggle.setAttribute('aria-expanded',String(rulesOpen));
}
$('ruleSearch').addEventListener('input',renderRuleItems);$('ruleCategory').addEventListener('change',renderRuleItems);
$('ruleToggle').addEventListener('click',()=>{rulesOpen=!rulesOpen;renderRuleItems();if(!rulesOpen)document.getElementById('ruleCatalog').scrollIntoView({behavior:'smooth'})});
$('ruleRows').addEventListener('click',async e=>{const b=e.target.closest('[data-rule-copy]');if(!b)return;const old=b.textContent;b.textContent=await GKDCopy.writeText(b.dataset.ruleCopy)?'已复制作者订阅':'复制失败';setTimeout(()=>b.textContent=old,1600)});
