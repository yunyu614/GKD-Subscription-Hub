(function(){
 const repo='https://github.com/yunyu614/GKD-Subscription-Hub';
 const path=(location.pathname.split('/').pop()||'index.html').toLowerCase();
 const groups=[
  {label:'工作台',items:[['index.html#catalog','订阅目录','▦','home'],['source.html','订阅详情','◫','source']]},
  {label:'数据管理',items:[['candidates.html','候选审核','⌕','candidates'],['lineage.html','来源档案','⌘','lineage'],['compare.html','订阅对比','⇄','compare'],['favorites.html','我的收藏','♡','favorites']]},
  {label:'运行维护',items:[['status.html','运行状态','◉','status'],['history.html','维护历史','↻','history'],['feed.xml','RSS 维护动态','≋','feed']]},
  {label:'GKD 工具',items:[['download.html','应用下载','↓','download'],['guide.html','使用文档','▤','guide'],['ecosystem.html','工具生态','◇','ecosystem']]},
  {label:'项目与设置',items:[['https://github.com/yunyu614/GKD-Subscription-Hub#收录与审核原则','收录规则','✓','rules'],[repo,'GitHub 项目仓库','↗','github']]}
 ];
 const active=path==='index.html'?'home':(path==='feed.xml'?'feed':path.replace('.html',''));
 const brand='<a class="workspace-brand" href="./"><span class="workspace-mark">G</span><span>GKD 订阅中心<small>COMMUNITY WORKSPACE</small></span></a>';
 const aside=document.createElement('aside');aside.className='workspace-sidebar';aside.id='workspace-sidebar';aside.setAttribute('aria-label','主导航');aside.setAttribute('aria-hidden','true');
 aside.innerHTML='<div class="workspace-sidebar-brand">'+brand+'</div><nav class="workspace-nav">'+groups.map(g=>'<section class="workspace-nav-group"><div class="workspace-nav-label">'+g.label+'</div>'+g.items.map(([href,label,icon,key])=>'<a href="'+href+'" '+(key===active?'aria-current="page"':'')+'><span class="nav-icon" aria-hidden="true">'+icon+'</span><span>'+label+'</span></a>').join('')+'</section>').join('')+'</nav><div class="workspace-sidebar-foot">独立社区索引 · 与 GKD 官方无隶属关系<br>数据以公开仓库与作者声明为准</div>';
 const top=document.createElement('header');top.className='workspace-topbar';top.innerHTML='<button class="workspace-menu-button" type="button" aria-label="打开站点导航菜单" aria-expanded="false" aria-controls="workspace-sidebar"><span class="menu-glyph" aria-hidden="true"><i></i><i></i><i></i></span><span class="menu-label">导航菜单</span></button>'+brand+'<div class="workspace-top-actions"><a href="./">工作台</a><a class="workspace-github" href="'+repo+'" target="_blank" rel="noopener">GitHub 项目 ↗</a></div>';
 const overlay=document.createElement('div');overlay.className='workspace-overlay';overlay.setAttribute('aria-hidden','true');
 document.body.insertBefore(aside,document.body.firstChild);document.body.insertBefore(top,document.body.firstChild);document.body.appendChild(overlay);
 const button=top.querySelector('button');
 aside.setAttribute('aria-hidden',String(window.innerWidth<=720));
 aside.inert=window.innerWidth<=720;
 function close(){document.body.classList.remove('workspace-menu-open');button.setAttribute('aria-expanded','false');aside.setAttribute('aria-hidden','true');aside.inert=true;document.body.style.overflow='';if(aside.contains(document.activeElement))button.focus();}
 button.addEventListener('click',()=>{const open=!document.body.classList.contains('workspace-menu-open');if(open){document.body.classList.add('workspace-menu-open');document.body.style.overflow='hidden';aside.setAttribute('aria-hidden','false');aside.inert=false;button.setAttribute('aria-expanded','true');const first=aside.querySelector('a');if(first)first.focus()}else close()});
 overlay.addEventListener('click',close);
 document.addEventListener('keydown',e=>{
  const isOpen=document.body.classList.contains('workspace-menu-open');
  if(e.key==='Escape'&&isOpen){close();return}
  if(e.key!=='Tab'||!isOpen)return;
  const focusable=[...aside.querySelectorAll('a[href],button:not([disabled]),[tabindex]:not([tabindex="-1"])')].filter(el=>el.getClientRects().length);
  if(!focusable.length)return;
  const first=focusable[0],last=focusable[focusable.length-1];
  if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus()}
  else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus()}
 });
 aside.addEventListener('click',e=>{if(e.target.closest('a')&&innerWidth<=720){close();button.focus()}});
 window.addEventListener('resize',()=>{if(innerWidth>720){close();aside.setAttribute('aria-hidden','false');aside.inert=false}else if(!document.body.classList.contains('workspace-menu-open')){aside.setAttribute('aria-hidden','true');aside.inert=true}});
})();