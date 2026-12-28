/* Nút "Lưu ảnh" trên ảnh mẫu (anh Toàn báo 28/12/2026: nhấn giữ ảnh không còn ra mục lưu). Trình duyệt trong Zalo, Facebook có thể
   không cho nhấn giữ, nên có nút riêng: điện thoại mở bảng chia sẻ có "Lưu hình ảnh", máy tính tải tệp về. Trang gọi tệp này kèm ?v=. */
(function(){
var KHO={},s=document.createElement('style');
s.textContent='.g-main{position:relative}.g-main img,.pd-main img,.lb img{-webkit-touch-callout:default}.nut-luu,.lb .nut-luu{position:absolute;top:10px;left:10px;right:auto;z-index:3;display:inline-flex;align-items:center;gap:6px;width:auto;height:auto;min-height:38px;margin:0;padding:6px 12px;border:1px solid var(--line);border-radius:10px;background:rgba(255,255,255,.94);color:var(--burg);font:600 .84rem/1 var(--sans);cursor:pointer}.nut-luu svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}.nut-luu:disabled{opacity:.6}.lb .nut-luu{top:auto;bottom:20px;left:50%;transform:translateX(-50%);min-height:44px}.lb.vd .nut-luu{display:none}';
document.head.appendChild(s);
function anh(b){var h=b.closest('.g-main,.pd-main,.lb');return h&&h.querySelector('img')}
function tep(i){var u=i.currentSrc||i.src;
 if(!KHO[u])KHO[u]=fetch(u).then(function(r){if(!r.ok)throw 0;return r.blob()}).then(function(b){var m=/\d{4}[A-ZĐ]*/.exec(i.alt||''),k=/png/.test(b.type)?'png':/webp/.test(b.type)?'webp':'jpg';
  return new File([b],'TOMI-GIFT'+(m?'-'+m[0].replace(/Đ/g,'D'):'')+'.'+k,{type:b.type||'image/jpeg'})}).catch(function(e){delete KHO[u];throw e});
 return KHO[u]}
function chamTay(){return matchMedia('(pointer:coarse)').matches}
/* Không chia sẻ được tệp: mở riêng tấm ảnh để khách nhấn giữ. */
function mo(u){if(!window.open(u,'_blank'))location.href=u}
document.addEventListener('pointerdown',function(e){var b=e.target.closest&&e.target.closest('.nut-luu'),i=b&&anh(b);if(i&&i.src)tep(i).catch(function(){})});
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.nut-luu');if(!b)return;e.preventDefault();var i=anh(b);if(!i||!i.src)return;var u=i.currentSrc||i.src;b.disabled=true;
 tep(i).then(function(f){
  if(chamTay()){if(navigator.canShare&&navigator.canShare({files:[f]}))return navigator.share({files:[f]}).catch(function(x){if(x&&x.name==='AbortError')return;mo(u)});
   if(/iPhone|iPad|iPod/.test(navigator.userAgent))return mo(u)}
  var a=document.createElement('a');a.href=URL.createObjectURL(f);a.download=f.name;document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},5000)})
 .catch(function(){mo(u)}).then(function(){b.disabled=false})});
})();
