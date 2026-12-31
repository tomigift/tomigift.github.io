/* Form và đo lường cho trang quảng cáo /bao-gia-doanh-nghiep/ và /bao-gia-si/. Gửi cùng nơi nhận với form trang chủ. */
(function(){
var U=document.currentScript.getAttribute('data-api'),f=document.getElementById('bao-gia'),st=f.querySelector('.qf-s'),bt=f.querySelector('[type=submit]'),busy=false,rid=null,BT=bt.textContent;
function ev(n,o){try{gtag('event',n,o||{})}catch(e){}if(n==='generate_lead'&&window.fbq)fbq('track','Lead')}
function say(h,er){st.className='qf-s'+(er?' err':'');st.innerHTML=h}
var K=['utm_source','utm_medium','utm_campaign','utm_content','utm_term'],q=new URLSearchParams(location.search),u={};
try{u=JSON.parse(sessionStorage.getItem('tomi_utm')||'{}')}catch(e){}
if(K.some(function(k){return q.get(k)})){u={};K.forEach(function(k){u[k]=(q.get(k)||'').slice(0,120)});try{sessionStorage.setItem('tomi_utm',JSON.stringify(u))}catch(e){}}
/* Không có utm thì đoán nguồn theo mã bấm của TikTok, Google. */
if(!u.utm_source){var g=q.get('ttclid')?'tiktok':(q.get('gclid')||q.get('gbraid')||q.get('wbraid')||/\/\/(www\.)?google\./.test(document.referrer))?'google':'';if(g){u.utm_source=g;u.utm_medium='cpc';try{sessionStorage.setItem('tomi_utm',JSON.stringify(u))}catch(e){}}}
var S=(u.utm_source||'').toLowerCase(),N=S==='tiktok'?'Từ quảng cáo TikTok':S==='google'?'Từ trang quảng cáo Google':/^(facebook|fb|ig|instagram)$/.test(S)?'Từ Facebook':'Từ trang báo giá';
/* Anh Toàn dặn 26/12/2026: khách từ quảng cáo TikTok về form báo giá, không về Zalo, nên ẩn nút Zalo (CSS .tu-tt). */
if(S==='tiktok')document.documentElement.classList.add('tu-tt');
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a,button');if(!a)return;var h=a.getAttribute('href')||'';
 if(h.indexOf('zalo.me')>-1)ev('click_zalo',{link:h});else if(h.indexOf('tel:')===0)ev('click_phone',{link:h});
 var c=a.getAttribute('data-chon');if(c)chon(c,a.getAttribute('data-k'));
 var m=a.getAttribute('data-ma');if(m){chon(m,a.getAttribute('data-k'));ev('request_quote',{items:m});f.scrollIntoView({behavior:'smooth'});f.elements.phone.focus({preventScroll:true})}});
/* Chọn mẫu, số lượng, tạm tính. Giá đọc từ thẻ data-g của mã đó, gia.js cập nhật theo catalogue. */
var qm=[].slice.call(f.querySelectorAll('.qm button')),qs=[].slice.call(f.querySelectorAll('.sl-c button')),sl=f.elements.sl,tt=f.querySelector('.tt'),KM=(f.querySelector('.qm [aria-pressed=true]')||qm[0]).getAttribute('data-k'),SL=+f.querySelector('.sl-c [aria-pressed=true]').value,tuMa=false,tuSl=false;
function vnd(n){return String(n).replace(/\B(?=(\d{3})+(?!\d))/g,'.')+'đ'}
function gia(){var x=document.querySelector('[data-g="'+KM+'*1"]'),m=x&&/^\s*(\d[\d.]*)đ/.exec(x.textContent);return m?+m[1].replace(/\./g,''):0}
function ngung(k){var x=document.querySelector('[data-g="'+k+'*1"]');return !!x&&/dừng sản xuất/i.test(x.textContent)}
function ve(){
 /* Mã đã dừng sản xuất: khoá nút, đang chọn mã đó thì chuyển sang mẫu còn bán */
 [].forEach.call(document.querySelectorAll('button[data-k]'),function(b){b.disabled=ngung(b.getAttribute('data-k'))});
 if(ngung(KM)){var con=[].slice.call(document.querySelectorAll('button[data-k]')).filter(function(b){return !b.disabled})[0];if(con){KM=con.getAttribute('data-k');f.elements.code.value=con.getAttribute('data-chon')||con.getAttribute('data-ma');tuMa=false;rid=null}}
 var g=gia();qm.forEach(function(b){b.setAttribute('aria-pressed',String(b.getAttribute('data-k')===KM))});qs.forEach(function(b){b.setAttribute('aria-pressed',String(+b.value===SL))});
 f.querySelector('.qm-c b').textContent='Set '+f.elements.code.value;tt.hidden=!g||!SL;if(g&&SL)tt.querySelector('b').textContent=vnd(g*SL)}
function chon(m,k){f.elements.code.value=m;KM=k;tuMa=true;rid=null;ve()}
function dat(n){SL=n>0&&n<=1e6?Math.floor(n):0;tuSl=true;rid=null;ve()}
qs.forEach(function(b){b.addEventListener('click',function(){sl.value='';dat(+b.value)})});
sl.addEventListener('input',function(){dat(+sl.value)});
new MutationObserver(ve).observe(f.querySelector('.qm'),{childList:true,characterData:true,subtree:true});
f.addEventListener('submit',function(e){e.preventDefault();if(busy||f.website.value)return;
 var v=function(n){return f.elements[n].value.trim()},ph=v('phone').replace(/[\s.\-()]/g,'');
 function bad(n,t){say(t,true);f.elements[n].focus()}
 if(!/^(\+?84|0)\d{9,10}$/.test(ph))return bad('phone','Số điện thoại chưa đúng. VD: 0938 455 222.');
 if(!SL)return bad('sl','Quý khách chọn giúp số lượng set.');
 if(!rid)rid=window.crypto&&crypto.randomUUID?crypto.randomUUID():'r'+Date.now().toString(36);
 var d={name:v('name')||'Chưa ghi tên',phone:ph,type:f.getAttribute('data-type')||'Doanh nghiệp đặt quà',company:v('company'),qty:String(SL),budget:'Chưa xác định',time:'Chưa xác định',custom:'Chưa xác định',items:[{code:v('code'),qty:SL}],code:v('code')+' x '+SL,note:N+'. '+SL+' set '+v('code')+(gia()?', tạm tính '+vnd(gia()*SL)+' chưa VAT':'')+(tuMa&&tuSl?'':'. Khách chưa tự chọn '+[tuMa?'':'mẫu',tuSl?'':'số lượng'].filter(Boolean).join(', ')+', đang để số có sẵn')+'.',page:location.href.split(/[?#]/)[0],referrer:document.referrer.split('?')[0],request_id:rid};
 K.forEach(function(k){d[k]=u[k]||''});
 busy=true;bt.disabled=true;bt.textContent='Đang gửi...';say('');
 fetch(U,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(d)}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){if(!j||j.ok!==true)throw 0;
  ev('generate_lead',{customer_type:d.type,quantity:d.qty});rid=null;f.elements.phone.value='';say('<b>TOMI GIFT đã nhận yêu cầu</b> ('+SL+' set '+v('code')+') và sẽ liên hệ lại qua số điện thoại quý khách cung cấp.')})
 .catch(function(){say('<b>Chưa gửi được yêu cầu.</b> Quý khách bấm gửi lại, hoặc gọi <a href="tel:0938455222">0938 455 222</a>.',true)})
 .then(function(){busy=false;bt.disabled=false;bt.textContent=BT})});
})();
