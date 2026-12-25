/* Bong bóng lời chào cạnh nút Zalo và Messenger trên điện thoại: mỗi nút 3 câu, hiện lần lượt từng câu.
   Số đỏ = số câu chào khách chưa xem. Vào web hoặc tải lại trang thì hiện lại từ đầu, kể cả đã tắt;
   bấm sang trang khác trong cùng lần xem thì chạy tiếp, không lặp lại (sessionStorage). */
(function(){
var fab=document.querySelector('.fab');if(!fab||!fab.offsetWidth)return;
var gio=(new Date().getUTCHours()+7)%24,truc=gio>=8&&gio<22, /* giờ trả lời ngay: 8h đến 22h, giờ Việt Nam */
CHAO=[
['z','Em chào anh chị, anh chị đang tìm set quà Tết ạ?'],
['m','Em chào anh chị, anh chị cần tư vấn quà Tết cho doanh nghiệp ạ?'],
['z','Anh chị lấy sỉ làm đại lý ạ? Nhắn Zalo em gửi bảng giá sỉ nhé.'],
['m','Anh chị cho em số lượng và ngân sách, em gợi ý mẫu phù hợp nhé.'],
['z','Anh chị nhắn Zalo cho TOMI nhé, '+(truc?'em trả lời ngay ạ.':'sáng em trả lời ạ.')],
['m','Anh chị nhắn Messenger cho TOMI nhé, '+(truc?'em trả lời ngay ạ.':'sáng em trả lời ạ.')]],
CHO=4000,HIEN=7000,NGHI=15000, /* chờ câu đầu, mỗi câu hiện bao lâu, nghỉ giữa hai câu (mili giây) */
TRANH='h1,.pc-code,.btn,.pr,.pc-price,.pc-2,.pc-sv,.pd-price,.mc-p,.price,.cta a,input,select,textarea',
KHOA='tomi-chao',nut={z:fab.querySelector('.fb-z'),m:fab.querySelector('.fb-m')},
xem=[],tat=false,box=null,hen=0,yBox=0,cuon=0;
try{var nv=performance.getEntriesByType('navigation')[0];if(nv&&nv.type==='reload')sessionStorage.removeItem(KHOA);
 var s=JSON.parse(sessionStorage.getItem(KHOA));if(s){xem=s.xem||[];tat=!!s.tat}}catch(e){}
function luu(){try{sessionStorage.setItem(KHOA,JSON.stringify({xem:xem,tat:tat}))}catch(e){}}
function so(){['z','m'].forEach(function(k){
 var n=tat?0:CHAO.filter(function(c,i){return c[0]===k&&xem.indexOf(i)<0}).length,b=nut[k].querySelector('.fb-n');
 if(!n){if(b)b.remove();return}
 if(!b){b=document.createElement('span');b.className='fb-n';b.setAttribute('aria-hidden','true');nut[k].appendChild(b)}
 b.textContent=n})}
function daXem(k){CHAO.forEach(function(c,i){if(c[0]===k&&xem.indexOf(i)<0)xem.push(i)});luu();so()}
function an(){if(box){box.remove();box=null}}
function lich(ms){clearTimeout(hen);if(!tat&&xem.length<CHAO.length)hen=setTimeout(hienCau,ms)}
function ban(){var b=document.body,a=document.activeElement;
 return document.hidden||b.classList.contains('lock')||b.classList.contains('bar-hide')||Date.now()-cuon<1200||(a&&/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName))}
/* Dời bong bóng lên từng nấc tới khi không đè giá hay nút nào; hết chỗ thì thôi. */
function datCho(k){
 var can=[].map.call(document.querySelectorAll(TRANH),function(e){return e.getBoundingClientRect()}).filter(function(r){return r.width&&r.bottom>0&&r.top<innerHeight}),
 n=nut[k].getBoundingClientRect(),h=box.offsetHeight,goc=n.top+n.height/2-h/2;
 if(goc+h>innerHeight-66)goc=innerHeight-66-h;
 for(var d=0;d<=240;d+=8){var t=goc-d;if(t<64)break;box.style.top=t+'px';var r=box.getBoundingClientRect();
  if(!can.some(function(c){return c.left<r.right+4&&c.right>r.left-4&&c.top<r.bottom+4&&c.bottom>r.top-4}))return true}
 return false}
function hienCau(){
 if(ban())return lich(1500);
 var i=0;while(xem.indexOf(i)>=0)i++;
 var c=CHAO[i],a=document.createElement('a'),x=document.createElement('button'),t=document.createElement('b');
 box=document.createElement('div');box.className='chao chao-'+c[0];
 a.href=nut[c[0]].href;a.target='_blank';a.rel='noopener';t.textContent=c[0]==='z'?'Zalo TOMI GIFT':'Messenger TOMI GIFT';
 a.appendChild(t);a.appendChild(document.createTextNode(c[1]));a.addEventListener('click',function(){daXem(c[0]);an();lich(NGHI)});
 x.type='button';x.textContent='×';x.setAttribute('aria-label','Tắt lời chào');
 x.addEventListener('click',function(){tat=true;clearTimeout(hen);luu();an();so()});
 box.appendChild(a);box.appendChild(x);document.body.appendChild(box);
 if(!datCho(c[0])){an();return lich(1500)}
 yBox=scrollY;xem.push(i);luu();so();
 clearTimeout(hen);hen=setTimeout(function(){an();lich(NGHI)},HIEN)}
['z','m'].forEach(function(k){nut[k].addEventListener('click',function(){daXem(k);an();lich(NGHI)})});
addEventListener('scroll',function(){cuon=Date.now();if(box&&Math.abs(scrollY-yBox)>24){an();lich(NGHI)}},{passive:true});
document.addEventListener('click',function(){if(box&&document.body.classList.contains('lock')){an();lich(NGHI)}});
so();lich(CHO);
})();
