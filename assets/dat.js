/* Đặt hàng ngay tại trang mẫu /mau/<mã>/. Gửi cùng nơi nhận với giỏ hàng và form báo giá. Trang gọi tệp này kèm ?v=. */
(function(){
var U=document.currentScript.getAttribute('data-api'),f=document.getElementById('dat-hang');if(!f)return;
var MA=f.getAttribute('data-ma'),ID=f.getAttribute('data-id'),pr=document.querySelector('.info .pr'),sl=f.elements.sl,nut=[].slice.call(f.querySelectorAll('.sl-c button')),
tt=f.querySelector('.tt'),st=f.querySelector('.dh-s'),bt=f.querySelector('[type=submit]'),dk=document.querySelector('.dk'),qty=15,chon=false,chonK=false,busy=false,rid=null;
function vnd(n){return String(n).replace(/\B(?=(\d{3})+(?!\d))/g,'.')+'đ'}
function ev(n,o){try{gtag('event',n,o||{})}catch(e){}}
function say(h,er){st.className='dh-s'+(er?' err':'');st.innerHTML=h}
/* Giá đọc từ dòng giá đang hiện, gia.js cập nhật dòng đó theo catalogue. */
function gia(){var m=/^\s*(\d[\d.]*)đ/.exec(pr.textContent);return m?+m[1].replace(/\./g,''):0}
function ve(){
 var ngung=/dừng sản xuất/i.test(pr.textContent),g=gia();
 f.hidden=ngung;if(ngung)document.querySelectorAll('.dk button,.info .btn-gio,.info .btn-bg').forEach(function(b){b.remove()});
 nut.forEach(function(b){b.setAttribute('aria-pressed',String(+b.value===qty))});
 tt.hidden=!g||!qty;if(g&&qty)tt.querySelector('b').textContent=vnd(g*qty)}
function dat(n){qty=n>0&&n<=1e6?Math.floor(n):0;chon=true;rid=null;ve()}
nut.forEach(function(b){b.addEventListener('click',function(){sl.value='';dat(+b.value)})});
sl.addEventListener('input',function(){dat(+sl.value)});
f.querySelectorAll('[name=khach]').forEach(function(r){r.addEventListener('change',function(){chonK=true;rid=null})});
new MutationObserver(ve).observe(pr,{childList:true,characterData:true,subtree:true});ve();
/* Thanh dưới trên điện thoại */
function nhanGio(){if(!dk)return;var b=dk.querySelector('[data-gio]');if(b)b.querySelector('b').textContent=/Xem/.test(b.querySelector('span').textContent)?'Xem giỏ':'Thêm giỏ'}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-gio],[data-dat]');if(!b)return;
 if(b.hasAttribute('data-dat')){f.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:'start'});f.elements.phone.focus({preventScroll:true});ev('begin_checkout',{item_id:MA});return}
 /* bar.js vừa cho mẫu vào giỏ với 5 set; khách đã chọn số lượng ở đây thì lấy đúng số đó */
 if(chon&&qty)try{var s=JSON.parse(localStorage.getItem('tomi_sl'))||{};s[ID]=qty;localStorage.setItem('tomi_sl',JSON.stringify(s))}catch(x){}
 nhanGio()});
addEventListener('pageshow',nhanGio);nhanGio();
/* Nguồn khách, cùng cách đọc với qc.js */
var K=['utm_source','utm_medium','utm_campaign','utm_content','utm_term'],q=new URLSearchParams(location.search),u={};
try{u=JSON.parse(sessionStorage.getItem('tomi_utm')||'{}')||{}}catch(e){}
if(K.some(function(k){return q.get(k)})){u={};K.forEach(function(k){u[k]=(q.get(k)||'').slice(0,120)});try{sessionStorage.setItem('tomi_utm',JSON.stringify(u))}catch(e){}}
f.addEventListener('submit',function(e){e.preventDefault();if(busy||f.elements.website.value)return;
 var ph=f.elements.phone.value.trim().replace(/[\s.\-()]/g,''),g=gia();
 if(!qty){say('Quý khách chọn giúp số lượng set.',true);sl.focus();return}
 if(!/^(\+?84|0)\d{9,10}$/.test(ph)){say('Số điện thoại chưa đúng. VD: 0912 345 678.',true);f.elements.phone.focus();return}
 if(!rid)rid=window.crypto&&crypto.randomUUID?crypto.randomUUID():'r'+Date.now().toString(36)+Math.random().toString(36).slice(2,8);
 var n=qty,sanK=[chon?'':'số lượng',chonK?'':'nhóm khách'].filter(Boolean).join(', '),k=(f.querySelector('[name=khach]:checked')||{}).value||'Doanh nghiệp đặt quà';
 var d={name:'Chưa ghi tên',phone:ph,type:k,company:'',qty:String(n),budget:'Chưa xác định',time:'Chưa xác định',custom:'Chưa xác định',items:[{code:MA,qty:n}],code:MA+' x '+n,
  note:'ĐẶT HÀNG TỪ TRANG MẪU: '+n+' set '+MA+(g?', tạm tính '+vnd(g*n)+' chưa VAT':', chờ báo giá')+(n<15?'. Dưới 15 set':'')+(sanK?'. Khách chưa tự chọn '+sanK+', đang để số có sẵn':'')+'.',
  page:location.href.split(/[?#]/)[0],referrer:document.referrer.split('?')[0],request_id:rid};
 K.forEach(function(x){d[x]=u[x]||''});
 busy=true;bt.disabled=true;bt.textContent='Đang gửi...';say('');
 var ctl=window.AbortController?new AbortController():null,tm=setTimeout(function(){if(ctl)ctl.abort()},20000);
 fetch(U,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(d),signal:ctl?ctl.signal:undefined}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){if(!j||j.ok!==true)throw 0;
  ev('generate_lead',{customer_type:k,quantity:d.qty,item_count:1,from:'product'});if(window.fbq)fbq('track','Lead');rid=null;f.elements.phone.value='';
  var ref=/^[\w-]{1,20}$/.test(j.ref||'')?' (mã '+j.ref+')':'';
  say('<b>TOMI GIFT đã nhận đơn'+ref+'</b>: '+n+' set '+MA+'. Chúng tôi sẽ gọi số '+ph+' để xác nhận giá và ngày giao.')})
 .catch(function(){say('<b>Chưa gửi được đơn.</b> Quý khách bấm Gửi đơn lại, hoặc gọi <a href="tel:0938455222">0938 455 222</a>.',true)})
 .then(function(){clearTimeout(tm);busy=false;bt.disabled=false;bt.textContent='Gửi đơn'})});
})();
