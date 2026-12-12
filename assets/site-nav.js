(function(){
const path=location.pathname.split('/').pop()||'index.html';
const active=path==='status.html'?'status':path==='candidates.html'?'candidates':path==='guide.html'?'guide':path==='ecosystem.html'?'tools':path==='index.html'?'home':'';
const links=[['index.html','订阅目录','home'],['status.html','运行状态','status'],['candidates.html','候选项目','candidates'],['guide.html','使用手册','guide'],['ecosystem.html','工具生态','tools']];
const h=document.createElement('header');h.className='sitehead';h.innerHTML='<div class="wrap headin"><a class="wordmark" href="./"><span class="wordmark-icon">G</span><span>GKD 订阅索引<small>COMMUNITY DIRECTORY</small></span></a><nav class="mainnav" id="mainnav">'+links.map(([p,t,k])=>'<a href="./'+p+'" '+(k===active?'aria-current="page"':'')+'>'+t+'</a>').join('')+'</nav><div class="headtools"><a class="headbtn" href="https://github.com/yunyu614/GKD-Subscription-Hub" target="_blank" rel="noopener">GitHub ↗</a><button class="headbtn menu-toggle" id="menuToggle" aria-expanded="false" aria-controls="mainnav">菜单</button></div></div>';
document.body.insertBefore(h,document.body.firstChild);
document.getElementById('menuToggle').addEventListener('click',()=>{const n=document.getElementById('mainnav'),b=document.getElementById('menuToggle'),o=n.classList.toggle('open');b.setAttribute('aria-expanded',String(o));});
})();
