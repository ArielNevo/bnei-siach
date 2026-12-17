document.documentElement.classList.add('js');
try{const s=JSON.parse(localStorage.getItem('bnei-siach')||'{}'),c=document.documentElement.classList;if(s.size)c.add('s'+s.size);if(s.hc)c.add('hc');if(s.calm)c.add('calm')}catch(e){}
