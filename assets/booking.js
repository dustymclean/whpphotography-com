(()=>{const raw=window.WHP_BOOKING_URL;if(!raw)return;let url;try{url=new URL(raw)}catch{return}if(!['cal.com','app.cal.com'].includes(url.hostname)||url.protocol!=='https:'||url.pathname.split('/').filter(Boolean).length<2)return;
const link=document.querySelector('#cal-direct');link.href=url.href;link.hidden=false;document.querySelector('#booking-pending').hidden=true;
const container=document.querySelector('#whp-cal-inline');container.hidden=false;
// Cal.com inline embed queue, initialized only after a verified WHP event URL is configured.
(function(C,A,L){let p=function(a,ar){a.q.push(ar)};let d=C.document;C.Cal=C.Cal||function(){let cal=C.Cal;let ar=arguments;if(!cal.loaded){cal.ns={};cal.q=cal.q||[];let script=d.createElement('script');script.src=A;script.onerror=()=>{container.hidden=true};d.head.appendChild(script);cal.loaded=true}if(ar[0]===L){const api=function(){p(api,arguments)};const namespace=ar[1];api.q=api.q||[];if(typeof namespace==='string'){cal.ns[namespace]=cal.ns[namespace]||api;p(cal.ns[namespace],ar);p(cal,['initNamespace',namespace])}else p(cal,ar);return}p(cal,ar)}})(window,'https://app.cal.com/embed/embed.js','init');
Cal('init','whp',{origin:'https://app.cal.com'});
Cal.ns.whp('inline',{elementOrSelector:'#whp-cal-inline',calLink:url.pathname.replace(/^\//,''),config:{layout:'month_view',theme:'light'}});
})();
