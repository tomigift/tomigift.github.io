/* 3 nút tròn bên phải (ẩn khi đang vuốt, dừng lại thì hiện ở chỗ không che giá và nút),
   kèm bong bóng chào: 3 chấm như đang soạn tin rồi mới ra câu. Số đỏ = số câu chào đã hiện, bấm vào thì hết.
   Vào web hoặc tải lại trang thì chạy lại từ đầu, kể cả đã tắt; sang trang khác trong cùng lần xem thì chạy tiếp. */
(function(){
var fab=document.querySelector('.fab');if(!fab||!fab.offsetWidth)return;
var B=document.body,nut={z:fab.querySelector('.fb-z'),m:fab.querySelector('.fb-m')},box=null;
function chan(ds){return [].map.call(document.querySelectorAll(ds),function(e){return e.getBoundingClientRect()}).filter(function(r){return r.width&&r.bottom>0&&r.top<innerHeight})}
function de(a,c,x){return c.left<a.right+x&&c.right>a.left-x&&c.top<a.bottom+x&&c.bottom>a.top-x}

/* ---- chỗ đứng của 3 nút tròn ---- */
var GIU='.btn,.pr,.pc-price,.pc-2,.pc-sv,.mc-p,.price,.nhom a,main input,main select,main textarea',cuon=0,hen1=0;
function xep(){
 var c=chan(GIU),n=[].map.call(fab.children,function(a){var r=a.getBoundingClientRect(),y=lech;return{left:r.left,right:r.right,top:r.top+y,bottom:r.bottom+y}}),d=0,ok=false;
 for(;d<=280;d+=6){if(n[0].top-d<120)break;
  ok=!n.some(function(r){return c.some(function(k){return de({left:r.left,right:r.right,top:r.top-d,bottom:r.bottom-d},k,2)})});if(ok)break}
 if(!ok)return; /* không còn chỗ trống, ví dụ đang ở biểu mẫu: để ẩn */
 lech=d;fab.style.bottom='calc(var(--fd) + env(safe-area-inset-bottom) + '+d+'px)';fab.classList.remove('an')}
var lech=0;
function dung(){clearTimeout(hen1);hen1=setTimeout(function(){fab.style.transition='none';fab.style.transform='none';xep();fab.offsetWidth;fab.style.transition=fab.style.transform=''},260)}
addEventListener('scroll',function(){cuon=Date.now();fab.classList.add('an');if(box)an();dung()},{passive:true});
addEventListener('resize',dung);addEventListener('load',dung);dung();

/* ---- bong bóng chào ---- */
/* anh Toàn chốt 26/12/2026: Zalo phương án 1, Messenger phương án 2 */
var CHAO=[['z','Chào Anh/Chị ạ!'],['z','Mình tặng công ty hay lấy sỉ ạ?'],['z','Nhắn em gửi mẫu và giá nhé!'],
['m','Em chào Anh/Chị!'],['m','Mình cần khoảng bao nhiêu set ạ?'],['m','Em chọn mẫu hợp ngân sách nhé!']],
CHO=2500,SOAN=1600,HIEN=4200,NGHI=1800, /* chờ câu đầu, 3 chấm, câu chữ, nghỉ giữa hai câu (mili giây) */
KHOA='tomi-chao',S={i:0,so:{z:0,m:0},tat:false},hen=0;
try{var nv=performance.getEntriesByType('navigation')[0];if(nv&&nv.type==='reload')sessionStorage.removeItem(KHOA);
 var s=JSON.parse(sessionStorage.getItem(KHOA));if(s&&s.so)S=s}catch(e){}
function luu(){try{sessionStorage.setItem(KHOA,JSON.stringify(S))}catch(e){}}
function so(){['z','m'].forEach(function(k){var b=nut[k].querySelector('.fb-n');if(!S.so[k]){if(b)b.remove();return}
 if(!b){b=document.createElement('span');b.className='fb-n';b.setAttribute('aria-hidden','true');nut[k].appendChild(b)}b.textContent=S.so[k]})}
function an(){if(box){box.remove();box=null;clearTimeout(hen);lich(NGHI)}}
function lich(ms){clearTimeout(hen);if(!S.tat&&S.i<CHAO.length)hen=setTimeout(hienCau,ms)}
function daBam(k){S.so[k]=0;while(S.i<CHAO.length&&CHAO[S.i][0]===k)S.i++;luu();so();an()} /* đã nhắn bên này thì thôi chào bên này */
function ban(){var a=document.activeElement;return document.hidden||B.classList.contains('lock')||fab.classList.contains('an')||Date.now()-cuon<900||(a&&/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName))}
/* Bong bóng nằm ngang nút; vướng giá, tên mẫu hay nút bấm thì nhích lên, hết chỗ thì để lúc khác. */
function datCho(k){var c=chan('h1,.pc-code,.mc-t,'+GIU),n=nut[k].getBoundingClientRect(),goc=n.top+n.height/2-box.offsetHeight/2;
 for(var d=0;d<=120;d+=6){box.style.top=goc-d+'px';var r=box.getBoundingClientRect();if(r.top<110)break;if(!c.some(function(x){return de(r,x,2)})){box.classList.toggle('lech',d>12);return true}}return false}
function hienCau(){
 if(ban())return lich(900);
 var c=CHAO[S.i],a=document.createElement('a'),x=document.createElement('button'),t=document.createElement('span'),b=document.createElement('i');
 box=document.createElement('div');box.className='chao';a.href=nut[c[0]].href;a.target='_blank';a.rel='noopener';t.textContent=c[1];
 b.innerHTML='<s></s><s></s><s></s>';b.setAttribute('aria-hidden','true');a.appendChild(t);a.appendChild(b);a.addEventListener('click',function(){daBam(c[0])});
 x.type='button';x.textContent='×';x.setAttribute('aria-label','Tắt lời chào');x.addEventListener('click',function(){S.tat=true;S.so={z:0,m:0};luu();so();an()});
 box.appendChild(a);box.appendChild(x);B.appendChild(box);
 if(!datCho(c[0])){box.remove();box=null;return lich(1500)}
 box.classList.add('soan');
 hen=setTimeout(function(){if(!box)return;box.classList.remove('soan');S.i++;S.so[c[0]]++;luu();so();hen=setTimeout(an,HIEN)},SOAN)}
['z','m'].forEach(function(k){nut[k].addEventListener('click',function(){daBam(k)})});
document.addEventListener('click',function(){if(box&&B.classList.contains('lock'))an()});
so();lich(CHO);
})();
