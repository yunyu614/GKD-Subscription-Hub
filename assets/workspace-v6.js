(function(){
 const repo='https://github.com/yunyu614/GKD-Subscription-Hub';
 const path=(location.pathname.split('/').pop()||'index.html').toLowerCase();
 const groups=[
  {label:'工作台',items:[['index.html','总览与订阅中心','▦','home'],['source.html','订阅详情','◫','source']]},
  {label:'数据管理',items:[['candidates.html','候选审核','⌕','candidates'],['lineage.html','来源档案','⌘','lineage'],['compare.html','订阅对比','⇄','compare'],['export.html#favorites','我的收藏与数据','♡','export']]},
  {label:'运行维护',items:[['status.html','运行状态','◉','status'],['history.html','维护历史','↻','history'],['feed.xml','RSS 维护动态','≋','feed']]},
  {label:'GKD 工具',items:[['download.html','应用下载','↓','download'],['guide.html','使用文档','▤','guide'],['ecosystem.html','工具生态','◇','ecosystem']]},
  {label:'项目与设置',items:[['https://github.com/yunyu614/GKD-Subscription-Hub#收录与审核原则','收录规则','✓','rules'],[repo,'GitHub 项目仓库','↗','github']]}
 ];
 const active=path==='index.html'?'home':path.replace('.html','');
 const link=(item)=>{const [href,label,icon,key]=item;const current=key===active||(key==='home'&&path==='');return '<a href="'+href+'" '+(current?'aria-current="page"':'')+'><span class="nav-icon" aria-hidden="true">'+icon+'</span><span>'+label+'</span></a>'};
 const brand='<a class="workspace-brand" href="./"><span class="workspace-mark">G</span><span>GKD 订阅中心<small>COMMUNITY WORKSPACE</small></span></a>';
 const aside=document.createElement('aside');aside.className='workspace-sidebar';aside.setAttribute('aria-label','主导航');
 aside.innerHTML='<div class="workspace-sidebar-brand">'+brand+'</div><nav class="workspace-nav">'+groups.map(g=>'<section class="workspace-nav-group"><div class="workspace-nav-label">'+g.label+'</div>'+g.items.map(link).join('')+'</section>').join('')+'</nav><div class="workspace-sidebar-foot">独立社区索引 · 与 GKD 官方无隶属关系<br>数据以公开仓库与作者声明为准</div>';
 const top=document.createElement('header');top.className='workspace-topbar';top.innerHTML='<button class="workspace-menu-button" type="button" aria-label="打开导航" aria-expanded="false">☰</button>'+brand+'<div class="workspace-top-actions"><a href="./" aria-label="返回工作台">工作台</a><a class="workspace-github" href="'+repo+'" target="_blank" rel="noopener">GitHub 项目 ↗</a></div>';
 const overlay=document.createElement('div');overlay.className='workspace-overlay';overlay.setAttribute('aria-hidden','true');
 document.body.insertBefore(aside,document.body.firstChild);document.body.insertBefore(top,document.body.firstChild);document.body.appendChild(overlay);
 const button=top.querySelector('button');
 function close(){document.body.classList.remove('workspace-menu-open');button.setAttribute('aria-expanded','false')}
 button.addEventListener('click',()=>{const open=document.body.classList.toggle('workspace-menu-open');button.setAttribute('aria-expanded',String(open))});
 overlay.addEventListener('click',close);
 document.addEventListener('keydown',e=>{if(e.key==='Escape')close()});
 aside.addEventListener('click',e=>{if(e.target.closest('a')&&innerWidth<=720)close()});
 window.addEventListener('resize',()=>{if(innerWidth>720)close()});
})();