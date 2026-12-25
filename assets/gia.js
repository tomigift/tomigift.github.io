/* Giá trên các trang /mau/ lấy trực tiếp từ catalogue (cùng nguồn với trang chủ). Mã không còn giá trên catalogue = đã dừng sản xuất. */
(function(){
/* Đếm lượt bấm Zalo, gọi điện. Trang báo giá quảng cáo đã tự đếm trong qc.js. */
if(!document.querySelector('script[src*="qc.js"]'))document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a||!window.gtag)return;var h=a.getAttribute('href');
 if(h.indexOf('zalo.me/g/')>-1)gtag('event','join_wholesale',{link:h});else if(h.indexOf('zalo.me')>-1)gtag('event','click_zalo',{link:h});else if(h.indexOf('m.me/')>-1)gtag('event','click_messenger',{link:h});else if(h.indexOf('tel:')===0)gtag('event','click_phone',{link:h})});
var U=document.currentScript.getAttribute('data-api');if(!U||!window.fetch)return;
function norm(s){return String(s||'').toUpperCase().replace(/Đ/g,'D').replace(/[^0-9A-Z]/g,'').replace(/^270(1\d)/,'27$1')}
function vnd(n){return String(n).replace(/\B(?=(\d{3})+(?!\d))/g,'.')+'đ'}
fetch(U+'?action=products').then(function(r){return r.json()}).then(function(d){
 if(!d||d.ok!==true||!Array.isArray(d.products)||d.products.length<100)return;
 var G={};d.products.forEach(function(p){G[norm(p.code)]=p.price>0?p.price:0});
 document.querySelectorAll('a.mc').forEach(function(a){var k=norm(a.getAttribute('href').split('/')[2]),g=G[k],b=a.querySelector('.mc-p');if(g===undefined)return;
  if(!g){a.parentNode.remove();return}if(b)b.innerHTML=vnd(g)+'<small>giá sỉ</small>'});
 document.querySelectorAll('[data-g]').forEach(function(x){var n=0,mat=0;x.getAttribute('data-g').split('+').forEach(function(k){k=k.split('*');var g=G[k[0]];if(g===undefined)mat=2;else if(!g)mat=mat||1;else n+=g*k[1]});if(!mat)x.textContent=vnd(n);else if(mat===1)x.textContent='mẫu đã dừng sản xuất'});
 var m=location.pathname.match(/\/mau\/(\d{4}[a-z]*)\//),pr=document.querySelector('.info .pr');if(!m||!pr)return;var g=G[norm(m[1])];if(g===undefined)return;
 if(g)pr.innerHTML=vnd(g)+' <small>giá sỉ / set</small>';
 else{pr.textContent='Mẫu đã dừng sản xuất';document.querySelectorAll('.info .nt,.info .btn-red,.bar .btn-red').forEach(function(x){x.remove()})}
}).catch(function(){})})();
