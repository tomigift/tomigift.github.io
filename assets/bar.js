/* Menu đáy và 3 nút liên hệ trên điện thoại: tô mục đang xem, ẩn nút tròn khi cuộn xuống để không che giá. */
(function(){
var p=location.pathname,i=p==='/'?0:p.indexOf('/cam-nang')===0?3:p.indexOf('/mau/nguon-hang')===0?2:p.indexOf('/mau')===0?1:-1,
a=document.querySelectorAll('.mbar a'),y0=scrollY;
if(a[i])a[i].setAttribute('aria-current','page');
if(i!==0)addEventListener('scroll',function(){var y=scrollY;if(Math.abs(y-y0)<8)return;document.body.classList.toggle('bar-hide',y>y0&&y>200);y0=y},{passive:true});
})();
