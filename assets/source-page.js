const $=id=>document.getElementById(id),params=new URLSearchParams(location.search),id=params.get("id");
function favorites(){return GKDFavorites.read()}
function updateFavoriteButton(sourceId){const active=favorites().includes(sourceId),b=$("favoriteToggle");b.textContent=active?"已收藏 · 取消收藏":"收藏";b.setAttribute("aria-pressed",String(active))}
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const date=v=>v?String(v).replace("T"," ").replace("Z"," UTC").slice(0,16):"未知";
const day=v=>v?String(v).slice(0,10):"未记录";
const statusLabels={listed:"已收录",needs_review:"待核验",archived:"已归档",restricted:"作者禁止传播 · 仅档案记录",broken:"链接异常"};
const kindLabels={independent:"独立订阅",personal:"个人维护",integrated:"整合订阅",fork:"社区 Fork",upstream:"上游项目",directory:"导航目录"};
const authorLabels={restricted:"作者明确限制传播",not_stated:"未发现明确传播限制",unknown:"传播限制待核验",unclear:"传播限制不明确",personal_learning_only:"作者声明仅供本人学习",personal_project:"个人项目",non_commercial:"仅限非商业使用",personal_use_notice:"作者声明仅供个人使用"};
const transparencyLabels={readme_links:"作者在 README 中提供订阅链接",directory_only:"仅提供订阅目录，非单一规则源",author_statement:"依据作者公开声明整理",third_party_status:"依据第三方维护信息整理",needs_review:"来源信息待核验",mixed_sources:"整合来源较多，授权关系待核验",readme_and_license:"README 与许可证信息均有记录",author_generated:"规则由作者生成",author_owned:"作者自建规则",author_reimplementation:"作者自行重写实现",author_documented:"依据作者文档整理",public_release_repo:"作者公开发布仓库"};
const behaviorLabels={experimental_coordinate_click:"实验性坐标点击",broad_default_scope:"默认启用范围较广",automated_coupon_claims:"领券/签到自动点击",default_enabled_clicks:"多项点击规则默认开启",mode_conflict:"脚本任务模式存在规则互斥要求",automated_ad_skip:"自动跳过广告",reward_ad_fallback:"激励广告无视频兜底",update_prompt_dismissal:"自动关闭更新提示",app_specific_ad_skip:"指定应用广告跳过",back_key_fallback:"返回键兜底",automated_uninstall_updates:"自动卸载系统应用更新",default_disabled_side_effect:"有副作用的规则默认关闭"};
function kv(k,v){return '<div class="kv-row"><dt>'+k+'</dt><dd>'+v+'</dd></div>'}
function link(url,text){return '<a href="'+esc(url)+'" target="_blank" rel="noopener">'+esc(text)+' ↗</a>'}
function render(source,status,history){
  const r=source.review||{},meta=status?.repo_metadata||{},flags=r.risk_flags||[],behavior=r.behavior_flags||[];
  const urls=source.subscription_urls||[];
  const entryVerified=source.status==="listed"&&urls.length>0&&source.verification_status==="verified";
  const recommendation=source.recommendation_status==="recommended";
  const caution=source.recommendation_status==="caution";
  const specialBadges=(source.special_badges||[]).map(x=>'<span class="pill">'+esc(x)+'</span>').join("");
  $("name").textContent=source.name;
  $("description").textContent=[source.category,source.repository||"作者禁止传播 · 不提供直链"].filter(Boolean).join(" · ");
  $("badges").innerHTML='<span class="pill '+esc(source.status)+'">'+esc(statusLabels[source.status]||source.status)+'</span>'+(entryVerified?'<span class="pill ok">订阅入口已核验</span>':source.status==="listed"?'<span class="pill">目录信息已核验</span>':'')+(recommendation?'<span class="pill ok">推荐</span>':'')+(caution?'<span class="pill caution">需谨慎</span>':'')+specialBadges;
  let out='<section class="panel"><h2>订阅入口</h2>';
  if(entryVerified){
    const checks=status?.checks||[];
    out+=urls.map(u=>{
      const c=checks.find(x=>x.url===u.url)||{};
      const tone=c.ok===true?"ok":c.ok===false?"bad":"";
      const label=c.ok===true?"正常":c.ok===false?"异常":"未检测";
      return '<div class="route-row"><div><div class="route-name"><b>'+esc(u.label)+'</b><span class="route-state '+tone+'"><i class="dot"></i>'+label+(c.http_status?' · HTTP '+esc(c.http_status):'')+'</span></div><code>'+esc(u.url)+'</code></div><button class="btn primary" data-url="'+esc(u.url)+'" type="button">复制地址</button></div>';
    }).join("");
  }else{
    out+='<p class="notice">该条目当前不提供站内复制功能。待核验、作者禁止传播及来源边界不明的项目不会提供导入直链；禁止传播档案仅作记录与特殊标注。</p>';
  }
  out+='<p class="hint">本站只链接作者托管的入口，不复制或镜像规则文件。</p></section>';
  out+='<div class="grid detail-grid"><section class="panel"><h2>导入前请留意</h2>';
  out+=flags.length?flags.map(x=>'<div class="flag">'+esc(x)+'</div>').join(""):'<p class="hint hint-first">当前目录没有记录额外风险提示；这不代表规则已通过安全检测。</p>';
  if(behavior.length)out+='<dl class="kv">'+kv("已知自动化行为",behavior.map(x=>esc(behaviorLabels[x]||x)).join("、"))+'</dl>';
  out+='<p class="hint">风险提示来自公开说明和人工整理记录，不是规则内容审计。未找到许可证不等于违法，也不代表允许转载或再分发。</p></section>';
  out+='<section class="panel"><h2>许可证与来源</h2><dl class="kv">'+kv("许可证状态",esc(r.license_label||"待核验"))+kv("作者传播限制",esc(authorLabels[r.author_restriction]||"待核验"))+kv("来源透明度",esc(transparencyLabels[r.source_transparency]||"待核验"))+kv("核验说明",esc(r.evidence_note||"暂无具体说明"))+'</dl><p class="links">';
  const links=[];
  if(source.license_url)links.push(link(source.license_url,source.license_link_label||"查看许可证 / License 声明"));
  if(source.author_statement_url)links.push(link(source.author_statement_url,"查看作者 README 声明"));
  if(source.repository)links.push(link(source.repository,"打开上游仓库"));
  out+=links.length?links.join(""):'<span class="hint hint-first">当前没有登记可直达的许可证或作者声明链接；请勿将仓库主页视为许可证文件。</span>';
  out+='</p></section></div>';
  out+='<section class="panel"><h2>目录信息</h2><dl class="kv">'+kv("项目类型",esc(kindLabels[source.kind]||source.kind||"未分类"))+(source.subscription_id!==undefined?kv("上游订阅 ID",esc(source.subscription_id)):"")+kv("目录核验来源",esc(source.verified_from||"未记录"))+kv("目录核验日期",esc(day(source.verified_at)))+kv("目录说明",esc(source.notes||"暂无说明"));
  if(entryVerified&&source.verification_note)out+=kv("入口核验说明",esc(source.verification_note));
  if(recommendation&&source.recommendation_note)out+=kv("推荐依据",esc(source.recommendation_note));
  if(caution&&source.recommendation_note)out+=kv("收录提醒",esc(source.recommendation_note));
  out+='</dl></section>';
  const chain=source.source_chain_review;
  if(chain){
    out+='<section class="panel"><h2>来源链核验</h2><dl class="kv">'+kv("核验状态",esc(chain.status||"已记录"))+kv("核验日期",esc(day(chain.checked_at)))+kv("结论",esc(chain.summary||"暂无结论"))+'</dl>';
    out+=(chain.sources||[]).map(item=>'<div class="chain-item"><b>'+esc(item.name)+'</b><small>'+esc(item.role||"来源")+' · '+esc(item.license||"许可信息未记录")+'</small>'+(item.repository?'<p>'+link(item.repository,"上游仓库")+'</p>':'')+(item.author_notice?'<p>'+esc(item.author_notice)+'</p>':'')+(item.handling?'<p>'+esc(item.handling)+'</p>':'')+(item.evidence_url?'<p>'+link(item.evidence_url,"查看核验依据")+'</p>':'')+'</div>').join("");
    out+='<p class="hint">来源链核验依据上游公开 README、许可证及作者声明整理，不代表逐条规则溯源，也不构成法律意见或规则安全认证。</p></section>';
  }
  out+='<section class="panel"><h2>线路检测与上游维护</h2><dl class="kv">';
  if(status){
    const checks=status.checks||[],repoCheck=checks.find(x=>x.type==="repository");
    out+=kv("最近检测时间",esc(date(status.checked_at)))+kv("仓库页面",repoCheck?(repoCheck.ok?"HTTP "+esc(repoCheck.http_status)+" · 可访问":"不可访问 · 连续失败 "+esc(repoCheck.failure_streak||0)+" 次"):"暂无仓库检测");
    if(meta.ok||meta.previous){const m=meta.ok?meta:meta.previous;out+=kv("最近推送",esc(day(m.pushed_at)))+kv("GitHub Star",esc(Number(m.stars||0).toLocaleString()))+kv("GitHub 归档状态",m.archived?"已归档":"未归档")}
    else out+=kv("仓库元数据","暂不可用");
  }
  out+='</dl><p class="hint">HTTP 检测只观察线路可访问性，不下载或解析订阅正文，也不构成规则安全审计。</p></section>';
  out+='<section class="panel"><h2>该项目的维护历史</h2>';
  const events=(history?.events||[]).filter(e=>e.source_id===source.id);
  out+=events.length?events.slice(0,30).map(e=>'<div class="event"><strong>'+esc(e.summary||e.type)+'</strong><small>'+esc(date(e.at))+' · '+esc(e.type)+'</small>'+(e.url?'<div class="hint hint-first">'+esc(e.url)+'</div>':'')+'</div>').join("")+'<p class="links"><a href="./history.html">查看完整维护历史 →</a></p>':'<p class="hint hint-first">当前没有该项目的历史变化事件。首次检测建立基线不会生成事件。</p>';
  out+='</section>';
  $("content").innerHTML=out;
}
$("content").addEventListener("click",async e=>{const b=e.target.closest("button[data-url]");if(!b)return;const url=b.dataset.url;const old=b.textContent;if(await GKDCopy.writeText(url)){b.textContent="✓ 已复制";setTimeout(()=>b.textContent=old,1600)}else b.textContent="复制失败，请手动复制";});
async function init(){
  if(!id){$("name").textContent="未指定订阅源";$("content").innerHTML='<div class="empty">请从导航首页打开具体项目详情。</div>';return}
  try{
    const [a,b,c]=await Promise.all([fetch("./data/sources.json"),fetch("./status/status.json").catch(()=>null),fetch("./status/history.json").catch(()=>null)]);
    if(!a.ok)throw Error("订阅索引加载失败");
    const sources=await a.json(),source=sources.find(x=>x.id===id);
    if(!source)throw Error("未找到该订阅源");
    const st=b&&b.ok?await b.json():null,h=c&&c.ok?await c.json():null;
    render(source,(st?.results||[]).find(x=>x.id===id),h);
    $("favoriteToggle").hidden=false;updateFavoriteButton(id);
  }catch(e){$("name").textContent="详情加载失败";$("content").innerHTML='<div class="empty">'+esc(e.message)+'</div>'}
}
init();
$("favoriteToggle").addEventListener("click",()=>{const result=GKDFavorites.toggle(id);if(!result.ok){$("favoriteToggle").textContent="保存失败：请检查浏览器存储";return}updateFavoriteButton(id)});
