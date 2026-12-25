/* Mã theo dõi Facebook (Meta Pixel) cho các trang con; trang chủ tự gắn trong index.html. Mã số lấy từ pixelId của trang chủ khi tạo trang. */
(function(){var id=document.currentScript.getAttribute('data-id');if(!id||window.fbq)return;
!function(f,b,e,v,n,t,s){n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
fbq('set','autoConfig',false,id);fbq('init',id);fbq('track','PageView');
var m=location.pathname.match(/^\/mau\/(\d{4}[a-z]*)\/$/);if(m)fbq('track','ViewContent',{item_id:m[1].toUpperCase()});
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;var h=a.getAttribute('href');
 if(h.indexOf('zalo.me/g/')<0&&/zalo\.me|m\.me\/|^tel:/.test(h))fbq('track','Contact',{link:h})});
})();
