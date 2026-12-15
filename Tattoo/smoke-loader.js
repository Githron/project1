/* Original smoke GIF; bounded, non-blocking entrance on both pages. */
(()=>{'use strict';
 const root=document.documentElement;
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 if(reduced.matches)return;
 let leaving=false, done=false, minimum=0, hard=0, fade=0;
 const start=performance.now();
 function finish(){if(done)return;done=true;clearTimeout(minimum);clearTimeout(hard);clearTimeout(fade);root.classList.remove('smoke-loading','smoke-leaving');}
 function leave(){if(done||leaving)return;leaving=true;clearTimeout(minimum);root.classList.add('smoke-leaving');fade=setTimeout(finish,1050);}
 function ready(){if(done||leaving)return;clearTimeout(minimum);minimum=setTimeout(leave,Math.max(0,650-(performance.now()-start)));}
 root.classList.add('smoke-loading');
 hard=setTimeout(leave,2500);
 addEventListener('load',ready,{once:true});
 if(document.readyState==='complete')ready();
 document.addEventListener('DOMContentLoaded',()=>{const img=document.querySelector('#smoke-preloader img');if(!img||(img.complete&&!img.naturalWidth)){finish();return;}img.addEventListener('error',finish,{once:true});},{once:true});
 document.addEventListener('focusin',finish,{once:true});
 addEventListener('pageshow',e=>{if(e.persisted)finish()});
 reduced.addEventListener?.('change',e=>{if(e.matches)finish()});
})();
