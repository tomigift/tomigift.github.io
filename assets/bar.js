/* Các trang con: tô mục đang xem ở menu đáy, số trên giỏ hàng, nút Thêm vào giỏ. Giỏ mở và đặt đơn ở trang chủ (/#gio-hang). */
(function(){
var p=location.pathname,i=p==='/'?0:p.indexOf('/cam-nang')===0?3:p.indexOf('/mau/nguon-hang')===0?2:p.indexOf('/mau')===0?1:-1,a=document.querySelectorAll('.mbar a');
if(a[i])a[i].setAttribute('aria-current','page');
if(i===0)return; /* trang chủ tự quản giỏ hàng */
function lay(k,d){try{return JSON.parse(localStorage.getItem(k))||d}catch(e){return d}}
function gio(){var g=lay('tomi_saved',[]);return Array.isArray(g)?g:[]}
function ve(){var g=gio();document.querySelectorAll('.gio-n').forEach(function(x){x.textContent=g.length});
 document.querySelectorAll('[data-gio]').forEach(function(b){(b.querySelector('span')||b).textContent=g.indexOf(b.getAttribute('data-gio'))>-1?'Xem giỏ hàng':'Thêm vào giỏ hàng'})}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-gio]');if(!b)return;var id=b.getAttribute('data-gio'),g=gio();
 if(g.indexOf(id)>-1){location.href='/#gio-hang';return}
 var sl=lay('tomi_sl',{});g.push(id);sl[id]=5;try{localStorage.setItem('tomi_saved',JSON.stringify(g));localStorage.setItem('tomi_sl',JSON.stringify(sl))}catch(x){}
 if(window.gtag)gtag('event','add_to_cart',{item_id:id});if(window.fbq)fbq('track','AddToCart',{item_id:id});ve()});
addEventListener('pageshow',ve);ve();
})();
