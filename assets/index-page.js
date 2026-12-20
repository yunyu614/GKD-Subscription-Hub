const $=id=>document.getElementById(id);let all=[];const favs=()=>GKDFavorites.read();function toggleFav(id){return GKDFavorites.toggle(id).ok}
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function render(){const q=$('catalogSearch').value.trim().toLowerCase(),cat=$('category').value,st=$('state').value;const rows=all.filter(x=>(!q||[x.name,x.repository,x.notes,x.category].join(' ').toLowerCase().includes(q))&&(!cat||x.category===cat)&&(!st||x.status===st));$('resultCount').textContent='显示 '+rows.length+' / '+all.length+' 个项目';$('catalogRows').innerHTML=rows.length?rows.map(x=>{const can=x.status==='listed'&&x.verification_status==='verified'&&x.subscription_urls?.length;const label=x.status==='listed'?'入口已核验':x.status==='restricted'?'作者禁止传播 · 仅档案':x.status==='archived'?'已归档':'待核验';const cls=x.status==='listed'?'ok':x.status==='restricted'||x.status==='archived'?'bad':'warn';const special=(x.special_badges||[]).map(v=>'<span class="tag special-tag">'+esc(v)+'</span>').join('');return '<article class="source-item" data-verification="'+esc(x.verification_status||'')+'" data-copy-eligible="'+String(!!can)+'"><div class="source-top"><div><h3>'+esc(x.name)+'</h3><div class="subline">'+esc((x.repository||'作者禁止传播 · 不提供直链').replace('https://github.com/',''))+'</div></div><div class="source-tags"><span class="tag '+cls+'">'+label+'</span>'+special+'</div></div><p>'+esc(x.notes||x.category||'暂无补充说明')+'</p><div class="subline">'+esc(x.category)+' · '+(x.review?.license_label?esc(x.review.license_label):'许可证信息待核验')+'</div><div class="source-actions"><a class="btn" href="./source.html?id='+encodeURIComponent(x.id)+'">查看详情</a>'+(x.repository?'<a class="btn" href="'+esc(x.repository)+'" target="_blank" rel="noopener">仓库说明 ↗</a>':'')+''+(can?'<button class="btn primary" data-copy="'+esc(x.subscription_urls[0].url)+'">复制订阅</button>':'')+'<button class="btn" data-fav="'+esc(x.id)+'" aria-pressed="'+String(favs().includes(x.id))+'">'+(favs().includes(x.id)?'已收藏':'收藏')+'</button></div></article>'}).join(''):'<div class="empty">没有找到匹配项目，试试更短的关键词。</div>'}
$('catalogSearch').addEventListener('input',render);$('category').addEventListener('change',render);$('state').addEventListener('change',render);
$('quickSearch').addEventListener('submit',e=>{e.preventDefault();const q=$('search').value.trim();$('catalogSearch').value=q;$('ruleSearch').value=q;$('category').value='';$('state').value='listed';$('ruleCategory').value='';render();renderRuleItems();const sourceHit=all.some(x=>(x.status==='listed')&&[x.name,x.repository,x.notes,x.category].join(' ').toLowerCase().includes(q.toLowerCase()));const ruleHit=ruleItems.some(x=>[x.app,x.package,x.rule,x.source_name].join(' ').toLowerCase().includes(q.toLowerCase()));document.getElementById(!sourceHit&&ruleHit?'ruleCatalog':'catalog').scrollIntoView({behavior:'smooth'})});
$('catalogRows').addEventListener('click',async e=>{const fav=e.target.closest('[data-fav]');if(fav){const id=fav.dataset.fav,ok=toggleFav(id);render();if(!ok){const target=[...document.querySelectorAll('[data-fav]')].find(x=>x.dataset.fav===id);if(target)target.textContent='保存失败：请检查浏览器存储'}return}const b=e.target.closest('[data-copy]');if(!b)return;b.textContent=await GKDCopy.writeText(b.dataset.copy)?'已复制':'复制失败，请手动复制'});
$('today').textContent=new Date().toLocaleDateString('zh-CN',{year:'numeric',month:'long',day:'numeric'});
fetch('./data/sources.json').then(r=>r.json()).then(d=>{all=d;$('sourceCount').textContent=d.filter(x=>x.status==='listed'&&x.verification_status==='verified'&&x.subscription_urls?.length).length;$('category').innerHTML='<option value="">所有类型</option>'+[...new Set(d.map(x=>x.category).filter(Boolean))].sort().map(x=>'<option value="'+esc(x)+'">'+esc(x)+'</option>').join('');render()}).catch(()=>$('catalogRows').innerHTML='<div class="empty">目录加载失败，请稍后重试。</div>');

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

Promise.all([fetch('./status/candidates.json').then(r=>r.json()),fetch('./status/status.json').then(r=>r.json())]).then(([c,s])=>{$('candidateCount').textContent=(c.candidates||[]).length;$('failedCount').textContent=(s.results||[]).filter(x=>(x.checks||[]).some(y=>y.type==='subscription'&&!y.ok&&y.availability!=='unknown')).length}).catch(()=>{$('candidateCount').textContent='—';$('failedCount').textContent='—'});
fetch('./data/gkd-releases.json').then(r=>r.json()).then(d=>{$('releaseTag').textContent=d.latest_stable_tag||'—'}).catch(()=>{$('releaseTag').textContent='—'});


// App-level rule index: each row links to the author's original subscription.
const ruleEsc=esc;
let ruleItems=[];
function ruleFreshness(x){
 if(!x.source_updated_at)return '<div class="rule-freshness unknown">来源版本日期未注明，建议导入前查看作者仓库。</div>';
 const days=Math.floor((Date.now()-new Date(x.source_updated_at+'T00:00:00Z').getTime())/86400000);
 const old=days>180;
 return '<div class="rule-freshness '+(old?'stale':'current')+'">来源版本 '+ruleEsc(x.source_version||'未注明')+' · '+ruleEsc(x.source_updated_at)+(old?' · 已超过 180 天，建议先核对上游更新':'')+'</div>';
}
function renderRuleItems(){
 const host=$('ruleRows');if(!host)return;
 const q=$('ruleSearch').value.trim().toLowerCase(),cat=$('ruleCategory').value;
 const rows=ruleItems.filter(x=>(!q||[x.app,x.package,x.rule,x.source_name].join(' ').toLowerCase().includes(q))&&(!cat||x.category===cat));
 $('ruleResultCount').textContent='显示 '+rows.length+' / '+ruleItems.length+' 条规则';
 host.innerHTML=rows.length?rows.map(x=>'<article class="source-item"><div class="source-top"><div><h3>'+ruleEsc(x.app)+'</h3><div class="subline">'+ruleEsc(x.package||'未单独登记包名')+'</div></div><div class="source-tags"><span class="tag">'+ruleEsc(x.category)+'</span>'+(x.risk_flags?.length?'<span class="tag warn">需留意</span>':'')+'</div></div><p>'+ruleEsc(x.rule)+'</p><div class="subline">来源：'+ruleEsc(x.source_name)+'</div>'+ruleFreshness(x)+(x.risk_flags?.length?'<p class="subline">'+ruleEsc(x.risk_flags.join('；'))+'</p>':'')+'<div class="source-actions"><button class="btn primary" type="button" data-rule-copy="'+ruleEsc(x.source_url)+'">复制整份订阅</button><a class="btn" href="'+(x.source_id?'./source.html?id='+encodeURIComponent(x.source_id):'#ruleCatalog')+'">来源详情</a></div></article>').join(''):'<div class="empty">没有找到匹配的规则条目。</div>';
}
if($('ruleRows')){
 $('ruleSearch').addEventListener('input',renderRuleItems);$('ruleCategory').addEventListener('change',renderRuleItems);
 $('ruleRows').addEventListener('click',async e=>{const b=e.target.closest('[data-rule-copy]');if(!b)return;const old=b.textContent;b.textContent=await GKDCopy.writeText(b.dataset.ruleCopy)?'已复制作者订阅':'复制失败';setTimeout(()=>b.textContent=old,1600)});
 fetch('./data/rules.json').then(r=>{if(!r.ok)throw Error('HTTP '+r.status);return r.json()}).then(d=>{ruleItems=d.rules||[];$('ruleCategory').innerHTML='<option value="">全部规则类型</option>'+[...new Set(ruleItems.map(x=>x.category).filter(Boolean))].sort().map(x=>'<option value="'+ruleEsc(x)+'">'+ruleEsc(x)+'</option>').join('');renderRuleItems()}).catch(()=>$('ruleRows').innerHTML='<div class="empty">规则索引加载失败，请稍后重试。</div>');
}
