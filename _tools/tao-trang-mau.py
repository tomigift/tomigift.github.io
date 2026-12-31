#!/usr/bin/env python3
"""Sinh trang riêng cho từng mẫu (/mau/<ma>/), trang tổng /mau/ và sitemap.xml cho web 1.
Chạy:  python3 _tools/tao-trang-mau.py   (từ thư mục gốc web 1)
Dữ liệu lấy trực tiếp từ Google Apps Script (cùng nguồn với trang chủ); lỗi mạng thì dùng bản dự phòng trong index.html.
Bài cẩm nang (/cam-nang/): mỗi bài một tệp trong _tools/cam-nang/*.md, xem _tools/cam-nang-huong-dan.txt.
Thư mục _tools không được GitHub Pages xuất bản."""
import json, re, os, sys, html, hashlib, datetime, unicodedata, urllib.request, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://tomigift.com'
PHONE, PHONE_TXT = '0938455222', '0938 455 222'
STATE = os.path.join(ROOT, '_tools', 'lastmod.json')
TODAY = datetime.date.today().isoformat()

idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
ENDPOINT = re.search(r"formEndpoint:'([^']+)'", idx).group(1)
GA4 = re.search(r"ga4Id:'([^']*)'", idx).group(1)
PDATA = json.loads(re.search(r'<script type="application/json" id="pdata">(.*?)</script>', idx, re.S).group(1))

def norm(s):
    s = str(s or '').upper().replace('Đ', 'D')
    s = re.sub(r'^SET', '', s); s = re.sub(r'[^0-9A-Z]', '', s)
    return re.sub(r'^270(1\d)', r'27\1', s)

def plain(x):
    x = unicodedata.normalize('NFD', str(x or ''))
    x = re.sub(r'[\u0300-\u036f]', '', x).replace('đ', 'd').replace('Đ', 'D')
    return x.lower()

def clean(x):
    return re.sub(r'^[\s\u2726\u2728\u2022\-*\u2013\U0001F37E\U0001F377]+', '', str(x or '')).strip()

NOTE = re.compile(r'^(set \d+ mon|vip|(set |ma )?khong ruou|ma san pham|(set|hop) qua cao cap)')
ALC = re.compile(r'vang|ruou|chivas|ballantine|balentine|label|whisky|choya|sangria|ambler|amber 999')
COLK = {'D': 'd', 'V': 'v', 'T': 't', 'X': 'xd', 'XD': 'xd', 'XL': 'xl'}
COL = {'d': ('Đỏ', 'c-d'), 'v': ('Vàng', 'c-v'), 't': ('Trắng', 'c-t'), 'xd': ('Xanh dương', 'c-xd'), 'xl': ('Xanh lá', 'c-xl')}
BUD = [('duoi-300k', 'Dưới 300.000đ', lambda p: p < 300000, 'qua-tet-duoi-300k', 'dưới 300.000đ'),
       ('300k-500k', '300.000đ – dưới 500.000đ', lambda p: 300000 <= p < 500000, 'qua-tet-300k-500k', 'từ 300.000đ đến dưới 500.000đ'),
       ('500k-800k', '500.000đ – dưới 800.000đ', lambda p: 500000 <= p < 800000, 'qua-tet-500k-800k', 'từ 500.000đ đến dưới 800.000đ'),
       ('800k-1tr', '800.000đ – 1.000.000đ', lambda p: 800000 <= p <= 1000000, 'qua-tet-800k-1-trieu', 'từ 800.000đ đến 1.000.000đ'),
       ('tren-1tr', 'Trên 1.000.000đ', lambda p: p > 1000000, 'qua-tet-tren-1-trieu', 'trên 1.000.000đ')]
SERV = 'Doanh nghiệp đặt quà có thể cá nhân hóa theo nhận diện thương hiệu, duyệt mẫu trước khi sản xuất, được hỗ trợ xuất hóa đơn VAT và giao hàng toàn quốc.'

# Quy cách theo cột "Quy Cách" của Sheet catalogue (24/12/2026). Đổi thì sửa cả QCV/QCG trong index.html.
QC = {'hop': 'Hộp quà', 'gio': 'Giỏ quà', 'vali': 'Vali khung tranh'}
QCV = re.compile(re.search(r'QCV=/(.*?)/', idx).group(1)); QCG = re.compile(re.search(r'QCG=/(.*?)/', idx).group(1))
def qc(p):
    c = norm(p['code'])
    return 'vali' if QCV.match(c) else 'gio' if QCG.match(c) else 'hop' if re.match(r'27(?!40)([0-7]\d|8[0-5])', c) else ''

KTXT = {'qua-tet-duoi-300k': 'dưới 300k', 'qua-tet-300k-500k': 'từ 300k đến 500k', 'qua-tet-500k-800k': 'từ 500k đến 800k',
        'qua-tet-800k-1-trieu': 'từ 800k đến 1 triệu', 'qua-tet-tren-1-trieu': 'trên 1 triệu'}

def goods(p): return [g for g in (clean(x) for x in p['items']) if g and not NOTE.match(plain(g))]
def alc(p): return any(ALC.search(plain(x)) for x in goods(p))
def vnd(n): return '{:,}'.format(n).replace(',', '.') + 'đ'
def cols(p): return [c for c in str(p['colors'] or '').split(' ') if c in COL]
def e(x): return html.escape(str(x), quote=True)
def thumb(u, w=600): return re.sub(r'=w\d+$', '=w%d' % w, u) if 'googleusercontent.com/d/' in u else u
# Ảnh đã sửa chữ, dùng chung bảng ANHSUA trong index.html
ANHBO = json.loads(re.search(r'var ANHBO=(\[.*?\]);', idx).group(1))
ANHSUA = json.loads(re.search(r'var ANHSUA=(\{.*?\});', idx).group(1))
def absimg(u): return u if u.startswith('http') else '/' + u.lstrip('/')
def bud(p): return next((b for b in BUD if p['price'] and b[2](p['price'])), None)

def load_pages():
    """Chạy với --tu-trang: dựng lại dữ liệu từ các trang mẫu đã có (khi máy không vào được Google)."""
    out, un = [], html.unescape
    for d in sorted(os.listdir(os.path.join(ROOT, 'mau'))):
        fp = os.path.join(ROOT, 'mau', d, 'index.html')
        if not re.match(r'^\d{4}', d) or not os.path.exists(fp): continue
        t = open(fp, encoding='utf-8').read(); gal = t[t.index('<div class="gal">'):t.index('<div class="info">')]
        m = re.search(r'<p class="pr">([\d.]+)đ', t); it = re.search(r'<ul class="it">(.*?)</ul>', t, re.S)
        im = [(un(a), un(b)) for a, b in re.findall(r'<button type="button" data-src="([^"]+)".*?alt="([^"]*)"', gal)] or \
             [(un(a), un(b)) for a, b in re.findall(r'<img id="gm" src="([^"]+)" alt="([^"]*)"', gal)]
        cl = re.search(r'<p class="mt">(?:<span class="dots">(.*?)</span>)?', t).group(1) or ''
        out.append({'colors': ' '.join(re.findall(r'class="c-(\w+)"', cl)), 'code': un(re.search(r'<h1>.*?(\d{4}[A-ZĐ]*)', t).group(1)), 'price': int(m.group(1).replace('.', '')) if m else None,
                    'items': [un(x) for x in re.findall(r'<li>(.*?)</li>', it.group(1))] if it else [],
                    'images': [{'src': a if a.startswith('http') else a.lstrip('/'), 'alt': b} for a, b in im]})
    return out

def load_live():
    if '--tu-trang' in sys.argv: return load_pages()
    try:
        with urllib.request.urlopen(ENDPOINT + '?action=products', timeout=60) as r:
            d = json.load(r)
        if d.get('ok') is True and d.get('products'): return d['products']
    except Exception as ex:
        print('Không tải được dữ liệu trực tiếp:', ex, file=sys.stderr)
    return None

def merge(live):  # giống hàm merge() trong index.html
    byK, used, out = {}, set(), []
    for p in PDATA:
        byK[norm(p['code'])] = p
        for a in p.get('aliases') or []: byK[norm(a)] = p
    for r in live:
        k = norm(r['code']); b = byK.get(k)
        if k.startswith('2786'): continue  # mã nội bộ, chỉ để lên đơn trong app: không lên web (giống MANB trong index.html)
        if b and b.get('aliases'):
            if b['id'] in used: continue
            used.add(b['id'])
        m = re.match(r'^(\d+)([A-Z]*)$', k); suf = m.group(2) if m else ''
        code = b['code'] if b and b.get('aliases') else re.sub(r'^270(1\d)', r'27\1', str(r['code']))
        imgs = r.get('images') or (b['images'] if b else [])
        imgs = [im for im in imgs if not any(k in im['src'] for k in ANHBO)]
        imgs = [dict(im, alt=re.sub(r'([Ss])et quà', lambda m: ('H' if m.group(1) == 'S' else 'h') + 'ộp quà', im.get('alt') or ''), src=next((v for k, v in ANHSUA.items() if k in im['src']), im['src'])) for im in imgs]
        out.append({'id': b['id'] if b else k, 'code': code,
                    'colors': (b and b.get('colors')) or COLK.get(suf) or r.get('colors') or '',
                    'price': r.get('price') or None,
                    'items': r.get('items') or (b['items'] if b else []),
                    'images': imgs, 'note': b.get('note', '') if b else '', 'show': len(imgs) > 0 and (r.get('price') or 0) > 0})  # không có giá = mã đã dừng sản xuất
    def key(p):
        m = re.match(r'^(\d+)(\D*)', norm(p['code'])); return (int(m.group(1)), m.group(2))
    return sorted(out, key=key)

# trang chủ gọi luu.js bằng địa chỉ ghi tay: lệch bản thì dừng để sửa ?v= trong index.html
if 'luu.js?v=' + hashlib.sha1(open(os.path.join(ROOT, 'assets/luu.js'), 'rb').read()).hexdigest()[:8] not in idx: sys.exit('index.html: đổi ?v= của assets/luu.js')
live = load_live()
P = [p for p in (merge(live) if live else PDATA) if p.get('show', True) and p['images']]
if not P: sys.exit('Không có mẫu nào, dừng.')
for p in P: p['slug'] = p['id'].lower()

def title_of(p):
    n = len(goods(p)); return '%s %s%s' % (QC.get(qc(p), 'Hộp quà'), p['code'], ' · %d món' % n if n else '')

GA = ('<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>'
      '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("js",new Date());gtag("config","%s");</script>' % (GA4, GA4)) if GA4 else ''
FB = re.search(r"pixelId:'(\d*)'", idx).group(1)
if FB: GA += '<script src="/assets/fb.js" data-id="%s"></script>' % FB
ZALO = 'https://zalo.me/' + PHONE

def head(title, desc, path, img, ld):
    return ('<!DOCTYPE html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n'
            '<meta name="theme-color" content="#650D1D">\n<link rel="canonical" href="%s%s">\n'
            '<meta property="og:type" content="website">\n<meta property="og:url" content="%s%s">\n'
            '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n'
            '<meta property="og:image" content="%s">\n<meta property="og:locale" content="vi_VN">\n'
            '<meta property="og:site_name" content="TOMI GIFT">\n<meta name="twitter:card" content="summary_large_image">\n'
            '<link rel="icon" type="image/png" href="/assets/favicon.png">\n'
            '<link rel="preload" href="/assets/fonts/bvp-la-400.woff2" as="font" type="font/woff2" crossorigin>\n'
            '<link rel="preload" href="/assets/fonts/ns-la-600.woff2" as="font" type="font/woff2" crossorigin>\n'
            '<link rel="stylesheet" href="/assets/mau.css">\n'
            '<script type="application/ld+json">%s</script>\n%s</head>\n<body>\n'
            '<header class="top"><div class="top-in">'
            '<a class="logo" href="/"><img src="/assets/logo.png" alt="Logo TOMI GIFT" width="50" height="48"><b>TOMI GIFT</b></a>'
            '<nav class="top-nav" aria-label="Menu"><a href="/mau/">Mẫu quà<i class="hot">Hot</i></a><a class="tn-cn" href="/cam-nang/">Cẩm nang</a><a href="/mau/nguon-hang-qua-tet-si/">Giá sỉ</a><a class="tn-bg" href="/#lien-he">Báo giá</a>'
            '<a class="zl" href="%s" target="_blank" rel="noopener">Zalo</a><a class="hd-tel" href="tel:0938455222" aria-label="Gọi 0938 455 222"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3h4l2 5-2.500 1.500a12 12 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/></svg>0938 455 222</a><a class="gio" href="/#gio-hang" aria-label="Mở giỏ hàng"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2.500 4H5l2.600 11h10.200L20.500 7H5.800"/><circle cx="9" cy="19.500" r="1.300"/><circle cx="16.500" cy="19.500" r="1.300"/></svg><span class="gio-t">Giỏ hàng</span><span class="gio-n">0</span></a></nav></div></header>\n'
            % (e(title), e(desc), SITE, path, SITE, path, e(title), e(desc), e(img),
               json.dumps(ld, ensure_ascii=False), GA, ZALO))

def crumbs(items):
    ld = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(items)]}
    nav = '<nav class="bc" aria-label="Đường dẫn">' + ' <span>›</span> '.join(
        ('<a href="%s">%s</a>' % (u, e(n)) if i < len(items) - 1 else '<span aria-current="page">%s</span>' % e(n))
        for i, (n, u) in enumerate(items)) + '</nav>'
    return ld, nav

GIA_JS = '<script src="/assets/gia.js" data-api="%s" defer></script>\n' % e(ENDPOINT)
FOOT = GIA_JS + ('<footer class="ft"><div class="wrap"><p class="ft-s">Quà Từ Tâm – Tặng Xứng Tầm</p>'
        '<p>TOMI GIFT – Xưởng quà Tết doanh nghiệp tại Hà Nội · Số 84A, ngõ 264, đường Ngọc Thụy, phường Bồ Đề, Hà Nội</p>'
        '<p>Hotline / Zalo: <a href="tel:%s">%s</a> · <a href="https://www.facebook.com/tomi.gift.vn/" target="_blank" rel="noopener">Fanpage</a></p>'
        '<p><a href="/">Trang chủ TOMI GIFT</a> · <a href="/mau/">Mẫu quà Tết 2027</a> · <a href="/cam-nang/">Cẩm nang quà Tết</a></p></div></footer>\n'
        % (PHONE, PHONE_TXT))

# Nhãn Hot / Bán chạy / Mới: lấy từ NHAN trong index.html
NHAN = {c: k for k, v in json.loads(re.search(r'var NHAN=(\{.*?\});', idx, re.S).group(1)).items() for c in v.split()}
TEN_NHAN = {'hot': 'Hot', 'ban': 'Bán chạy', 'moi': 'Mới'}
def nhan(p):
    k = NHAN.get(norm(p['code'])); return '<i class="mc-n n-%s">%s</i>' % (k, TEN_NHAN[k]) if k else ''

# Ảnh đại diện không có chữ in: lấy từ ANHBIA trong index.html (giống hàm bia() ở đó)
ANHBIA = json.loads(re.search(r'var ANHBIA=(\{.*?\});', idx, re.S).group(1))
def bia(p):
    v = (ANHBIA.get(p['id']) or '').split('|')
    if v[0] and any(v[0] in i['src'] for i in p['images']):
        return 'https://lh3.googleusercontent.com/d/%s=w600%s' % (v[0], '-fcrop64=1,' + v[1] if len(v) > 1 else '')
    return thumb(absimg(p['images'][0]['src']))

def mini(p):
    im = p['images'][0]; n = len(goods(p))
    pr = '<span class="mc-p">%s<small>giá sỉ</small></span>' % vnd(p['price']) if p['price'] else '<span class="mc-p">Liên hệ báo giá</span>'
    return ('<li><a class="mc" href="/mau/%s/"><img src="%s" alt="%s" loading="lazy" decoding="async" width="600" height="600">'
            '%s<span class="mc-t">%s</span>%s</a></li>' % (p['slug'], e(bia(p)), e(im.get('alt') or 'Hộp quà ' + p['code']), nhan(p), e(title_of(p)), pr))

def desc_of(p):
    g = goods(p); b = bud(p); cl = cols(p)
    s = 'Mã %s là %s Tết 2027%s%s, %s' % (e(p['code']), {'hop': 'hộp quà', 'gio': 'giỏ quà', 'vali': 'vali khung tranh quà'}.get(qc(p), 'hộp quà'), ' màu ' + ' và '.join(COL[c][0].lower() for c in cl) if cl else '',
        ' gồm %d món' % len(g) if g else '', 'có rượu' if alc(p) else 'không có rượu')
    if b: s += ', thuộc nhóm <a href="/mau/%s/">quà Tết %s</a>' % (b[3], b[4])
    return s + '. ' + SERV

# 3 nút liên hệ và menu đáy trên điện thoại: lấy từ trang chủ để luôn giống nhau
THANH = re.search(r'<div class="fab".*?</nav>', idx, re.S).group(0).replace('href="#trang-chu"', 'href="/"').replace('href="#', 'href="/#')
def thanh(bao_gia='/#lien-he'):
    return THANH.replace('/#lien-he', bao_gia) + '\n<script src="/assets/bar.js" defer></script>\n<script src="/assets/chao.js" defer></script>\n'

# ?v= đổi theo nội dung: máy chủ web giữ tệp .js, .css cũ nhiều giờ (lỗi gặp 26/12/2026)
def ban(f): return '/assets/%s?v=%s' % (f, hashlib.sha1(open(os.path.join(ROOT, 'assets', f), 'rb').read()).hexdigest()[:8])
DAT_CSS = '<link rel="stylesheet" href="%s">\n</head>' % ban('dat.css')
CHON_SL = '<div class="sl-c">%s<input name="sl" type="number" inputmode="numeric" min="1" max="1000000" placeholder="Số khác" aria-label="Số lượng khác"></div>'
def chon_sl(mac): return CHON_SL % ''.join('<button type="button" value="%d" aria-pressed="%s">%d<span> set</span></button>' % (n, 'true' if n == mac else 'false', n) for n in (15, 50, 100, 300))

# Khối tạo niềm tin, dùng ở trang mẫu và hai trang quảng cáo (anh Toàn duyệt 28/12/2026: ảnh xưởng thật, không lời khách khen,
# câu bảo hành do anh chốt). Không dùng ảnh dong-goi-tai-xuong vì chữ in trên ảnh bị cắt.
TIN_ANH = [('day-chuyen-dong-gio-qua', 'Các bàn đóng gói giỏ quà Tết đỏ tại xưởng'), ('dong-goi-gio-qua-vang', 'Nhân sự đóng gói giỏ quà Tết vàng tại xưởng'),
           ('ke-gio-qua-hoan-thien', 'Giỏ quà Tết vàng và đỏ đã hoàn thiện trên kệ kho'), ('xep-gio-qua-len-xe', 'Xếp giỏ quà Tết lên xe giao hàng')]
TIN = ('<section class="tin" id="yen-tam"><h2>Xưởng thật, hàng thật</h2><div class="tin-a">%s'
       '<video src="/assets/nang-luc/hop-qua-xanh-hoan-thien.mp4" poster="/assets/nang-luc/hop-qua-xanh-hoan-thien-nho.jpg" preload="none" controls playsinline muted aria-label="Video hộp quà Tết xanh đã hoàn thiện xếp kín sàn"></video></div>'
       '<ul class="tin-d"><li><b>Bảo hành kỹ thuật 100%%</b>Đổi mới 1 đổi 1 trong 48 giờ với mọi lỗi kỹ thuật.</li><li><b>Xuất hóa đơn VAT</b>Hàng thương hiệu, có hóa đơn chứng từ.</li>'
       '<li><b>Giao hàng toàn quốc</b>Đóng gói lên đến 2.000 phần quà/ngày.</li><li><b>Xưởng tại Hà Nội</b>Số 84A, ngõ 264, đường Ngọc Thụy, phường Bồ Đề.</li></ul></section>'
       ) % ''.join('<img src="/assets/nang-luc/%s-nho.jpg" alt="%s" loading="lazy" decoding="async" width="640" height="800">' % (a, e(b)) for a, b in TIN_ANH)
# Chỉ ghi điều đã chốt trong bản chốt; in logo từ 10 set, làm hàng 3 đến 5 ngày (anh Toàn chốt 28/12/2026). Tỷ lệ cọc và phí giao hàng anh dặn KHÔNG ghi lên web, vẫn ghi giao toàn quốc.
HOI_DAP = [('Giá đã gồm VAT chưa?', 'Chưa. Giá trên trang là giá sỉ, chưa bao gồm VAT. TOMI GIFT hỗ trợ xuất hóa đơn VAT.'),
           ('Đặt tối thiểu bao nhiêu set?', 'Khách doanh nghiệp không áp dụng số lượng tối thiểu chung. Khách sỉ, đại lý lấy từ 15–20 set, mỗi mã từ 5 set.'),
           ('Có giao hàng toàn quốc không?', 'Có. Ngày và địa điểm giao được hẹn cụ thể khi xác nhận đơn.'),
           ('Có in logo công ty không?', 'Có, nhận in logo từ 10 set. TOMI GIFT gửi hình mẫu có logo để quý khách duyệt trước khi làm. Chi phí in được ghi trong báo giá.'),
           ('Bao lâu thì có hàng?', 'Từ 3 đến 5 ngày, tùy số lượng và thời điểm. Ngày giao được hẹn cụ thể khi xác nhận đơn.'),
           ('Hàng lỗi thì xử lý thế nào?', 'Bảo hành kỹ thuật 100%, đổi mới 1 đổi 1 trong 48 giờ với mọi lỗi kỹ thuật. Quý khách báo qua hotline ' + PHONE_TXT + '.'),
           ('Nhận đơn đến khi nào?', 'Nhận đơn quà Tết đến 27/01/2027 (20 tháng Chạp). Đơn in logo nên đặt sớm để kịp duyệt mẫu.')]
TRUOC_DAT = ('<section><h2>Đặt hàng diễn ra thế nào</h2><ol class="st"><li><b>Gửi đơn</b>Chọn số lượng, để lại số điện thoại. Chưa cần thanh toán.</li><li><b>Xác nhận</b>TOMI GIFT gọi lại chốt giá, ngày giao.</li>'
             '<li><b>Duyệt mẫu</b>Xem thành phần và hình mẫu có logo trước khi làm.</li><li><b>Nhận hàng</b>Đóng gói, kiểm tra và giao tận nơi.</li></ol></section>'
             '<section class="hd"><h2>Thông tin trước khi đặt</h2>%s</section>') % ''.join('<details><summary>%s</summary><p>%s</p></details>' % (e(a), e(b)) for a, b in HOI_DAP)
def dat_hang(p):
    return ('<form class="dh" id="dat-hang" data-ma="%s" data-id="%s" novalidate><h2>Đặt hàng</h2><span class="lb">Số lượng</span>%s'
            '<p class="tt"%s><span>Tạm tính, chưa VAT</span><b>%s</b></p>'
            '<fieldset class="dh-k"><legend class="sr">Nhóm khách hàng</legend><label><input type="radio" name="khach" value="Doanh nghiệp đặt quà" checked>Doanh nghiệp</label><label><input type="radio" name="khach" value="Khách sỉ, đại lý">Khách sỉ, đại lý</label></fieldset>'
            '<div class="dh-g"><input name="phone" type="tel" inputmode="tel" autocomplete="tel" maxlength="20" placeholder="Số điện thoại (Zalo)" aria-label="Số điện thoại (Zalo)"><button class="btn btn-red" type="submit">Gửi đơn</button></div>'
            '<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><p class="dh-s" role="status" aria-live="polite"></p>'
            '<p class="dh-l">Chưa cần thanh toán. Bấm Gửi đơn là quý khách đồng ý để TOMI GIFT liên hệ về đơn này theo <a href="/chinh-sach-bao-mat.html" target="_blank" rel="noopener">chính sách bảo mật</a>. Cần gấp, gọi <a href="tel:%s">%s</a>.</p></form>') % (
            e(p['code']), e(p['id']), chon_sl(15), '' if p['price'] else ' hidden', vnd(p['price'] * 15) if p['price'] else '', PHONE, PHONE_TXT)

def page(p):
    g = goods(p); b = bud(p); t = title_of(p); cl = cols(p)
    first = absimg(p['images'][0]['src'])
    ttl = '%s – Quà Tết 2027%s | TOMI GIFT' % (t, ' giá sỉ ' + vnd(p['price']) if p['price'] else '')
    desc = '%s Tết 2027 mã %s%s%s %sTư vấn và báo giá qua Zalo %s.' % (
        {'hop': 'Hộp quà', 'gio': 'Giỏ quà', 'vali': 'Vali khung tranh quà'}.get(qc(p), 'Hộp quà Tết'), p['code'], ' gồm %d món: ' % len(g) if g else '', ', '.join(g[:4]) + ('…' if len(g) > 4 else '.'),
        'Giá sỉ %s/set. ' % vnd(p['price']) if p['price'] else '', PHONE_TXT)
    path = '/mau/%s/' % p['slug']
    ldb, nav = crumbs([('Trang chủ', '/'), ('Mẫu quà Tết 2027', '/mau/'), (QC.get(qc(p), 'Hộp quà') + ' ' + p['code'], path)])
    imgs = p['images']
    gal = '<div class="g-main"><img id="gm" src="%s" alt="%s" width="1000" height="1000" fetchpriority="high"><button type="button" class="nut-luu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11m-5-5 5 5 5-5M5 20h14"/></svg>Lưu ảnh</button></div>' % (e(thumb(first, 1000)), e(imgs[0].get('alt') or 'Hộp quà ' + p['code']))
    if len(imgs) > 1:
        gal += '<div class="g-th">' + ''.join(
            '<button type="button" data-src="%s"%s aria-label="Ảnh %d"><img src="%s" alt="%s" loading="lazy" width="120" height="120"></button>'
            % (e(thumb(absimg(im['src']), 1000)), ' aria-current="true"' if i == 0 else '', i + 1, e(thumb(absimg(im['src']), 200)), e(im.get('alt') or ''))
            for i, im in enumerate(imgs)) + '</div>'
    meta = []
    if cl: meta.append('<span class="dots">%s</span> %s' % (''.join('<i class="%s"></i>' % COL[c][1] for c in cl), ', '.join(COL[c][0] for c in cl)))
    if qc(p): meta.insert(0, QC[qc(p)])
    meta.append('Có rượu' if alc(p) else 'Không rượu')
    price = ('<p class="pr">%s <small>giá sỉ / set</small></p><p class="nt">Giá sỉ, chưa bao gồm VAT. Giá số lượng lớn được xác nhận khi báo giá.</p>' % vnd(p['price'])
             if p['price'] else '<p class="pr">Liên hệ báo giá</p>')
    items = ('<ul class="it">' + ''.join('<li>%s</li>' % e(clean(x)) for x in p['items'] if clean(x)) + '</ul>') if p['items'] else '<p>Liên hệ để nhận danh sách thành phần.</p>'
    rel = sorted([q for q in P if q is not p and b and bud(q) is b], key=lambda q: abs(q['price'] - p['price']))[:6] if b else []
    relh = ('<section class="rel wrap"><h2>Mẫu cùng tầm giá</h2><ul class="grid">%s</ul><p class="more"><a href="/mau/%s/">Xem tất cả mẫu quà Tết %s</a></p></section>'
            % (''.join(mini(q) for q in rel), b[3], b[4])) if rel else ''
    body = ('<main>\n<div class="wrap">%s</div>\n<article class="pd wrap"><div class="gal">%s</div><div class="info">'
            '<p class="ey">Quà Tết 2027</p><h1>%s</h1><p class="mt">%s</p>%s%s<h2>Thành phần</h2>%s%s'
            '<div class="act"><button type="button" class="btn btn-ln btn-gio" data-gio="%s"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2.500 4H5l2.600 11h10.200L20.500 7H5.800"/><circle cx="9" cy="19.500" r="1.300"/><circle cx="16.500" cy="19.500" r="1.300"/></svg><span>Thêm vào giỏ hàng</span></button><a class="btn btn-bg" href="/#bao-gia=%s">Báo giá</a>'
            '<a class="btn btn-zl" href="%s" target="_blank" rel="noopener">Hỏi qua Zalo</a></div>'
            '<p class="ds">%s</p>'
            '<p class="bk"><a href="/#%s">Xem mẫu này trong bộ sưu tập</a></p></div></article>\n<div class="wrap">%s%s</div>\n%s</main>\n'
            % (nav, gal, e(t), ' · '.join(meta), price, '<p class="nt">%s</p>' % e(p['note']) if p.get('note') else '',
               items, dat_hang(p), e(p['id']), e(p['id']), ZALO, desc_of(p), e(p['id']), TIN, TRUOC_DAT, relh))
    js = ('<script>document.querySelectorAll(".g-th button").forEach(function(b){b.addEventListener("click",function(){'
          'var m=document.getElementById("gm");m.src=b.getAttribute("data-src");m.alt=b.querySelector("img").alt;'
          'document.querySelectorAll(".g-th button").forEach(function(x){x.removeAttribute("aria-current")});b.setAttribute("aria-current","true")})})</script>\n')
    # điện thoại: thanh Zalo, Thêm giỏ, Đặt hàng thay menu đáy và 3 nút tròn, chỉ ở trang mẫu
    bar = ('<div class="dk"><a class="btn btn-zl" href="%s" target="_blank" rel="noopener">Zalo</a><button type="button" class="btn btn-ln" data-gio="%s"><span class="sr">Thêm vào giỏ hàng</span><b aria-hidden="true">Thêm giỏ</b></button>'
           '<button type="button" class="btn btn-red" data-dat>Đặt hàng</button></div>\n') % (ZALO, e(p['id'])) + re.sub(r'<nav class="mbar".*?</nav>', '', thanh(), flags=re.S) + (
           '<script src="%s" data-api="%s" defer></script>\n<script src="%s" defer></script>\n' % (ban('dat.js'), e(ENDPOINT), ban('luu.js')))
    ld = [ldb, product_ld(p, t, path)] if p['price'] else ldb
    return head(ttl, desc, path, thumb(first, 1000), ld).replace('</head>\n<body>', DAT_CSS + '\n<body class="co-dk">', 1) + body + FOOT + bar + js + '</body>\n</html>\n'

def product_ld(p, t, path):
    g = goods(p)
    return {'@context': 'https://schema.org', '@type': 'Product', 'name': '%s – Quà Tết 2027' % t, 'sku': p['code'],
            'image': [thumb(absimg(im['src']), 1000) for im in p['images'][:3]],
            'description': 'Hộp quà Tết 2027 mã %s%s.' % (p['code'], ' gồm: ' + ', '.join(g) if g else ''),
            'brand': {'@type': 'Brand', 'name': 'TOMI GIFT'}, 'category': 'Quà Tết doanh nghiệp',
            'offers': {'@type': 'Offer', 'url': SITE + path, 'priceCurrency': 'VND', 'price': p['price'],
                       'priceSpecification': {'@type': 'UnitPriceSpecification', 'price': p['price'], 'priceCurrency': 'VND', 'valueAddedTaxIncluded': False},
                       'availability': 'https://schema.org/InStock', 'itemCondition': 'https://schema.org/NewCondition',
                       'seller': {'@type': 'Organization', 'name': 'TOMI GIFT', 'url': SITE + '/'}}}

def hub():
    path = '/mau/'
    ldb, nav = crumbs([('Trang chủ', '/'), ('Mẫu quà Tết 2027', path)])
    groups = [(b, sorted([p for p in P if bud(p) is b], key=lambda p: -p['price'])) for b in BUD]
    other = [p for p in P if not bud(p)]
    chips = ''.join('<a href="#%s">%s <em>%d</em></a>' % (b[0], b[1], len(ps)) for b, ps in groups if ps)
    secs = ''.join('<section id="%s"><h2><a href="/mau/%s/">%s</a> <small>%d mẫu</small></h2><ul class="grid">%s</ul></section>'
                   % (b[0], b[3], b[1], len(ps), ''.join(mini(p) for p in ps)) for b, ps in groups if ps)
    if other: secs += '<section id="khac"><h2>Mẫu khác</h2><ul class="grid">%s</ul></section>' % ''.join(mini(p) for p in other)
    ttl = 'Báo giá quà Tết 2027 – catalogue %d mẫu theo ngân sách | TOMI GIFT' % len(P)
    desc = 'Báo giá, catalogue quà Tết 2027 của TOMI GIFT: %d mẫu hộp quà, giỏ quà Tết theo mức ngân sách, có ảnh thật, giá sỉ và thành phần từng set. Zalo %s.' % (len(P), PHONE_TXT)
    body = ('<main>\n<div class="wrap">%s<h1 class="hh">Báo giá quà Tết 2027 <em>theo ngân sách</em></h1>'
            '<p class="lead">Catalogue %d mẫu hộp quà, giỏ quà Tết, giá sỉ cho từng set. Bấm vào mẫu để xem ảnh và thành phần.</p>'
            '<nav class="chips" aria-label="Mức ngân sách">%s</nav><nav class="chips nd" aria-label="Theo nhu cầu">%s</nav>%s</div>\n</main>\n'
            % (nav, len(P), chips, ''.join('<a href="/mau/%s/">%s</a>' % (t[0], t[1]) for t in TOPIC), secs))
    return head(ttl, desc, path, SITE + '/assets/hero.jpg', ldb) + body + FOOT + thanh() + '</body>\n</html>\n'

TOPIC = [('qua-tet-doanh-nghiep-in-logo', 'Quà Tết doanh nghiệp in logo', None),
         ('qua-tet-khong-ruou', 'Quà Tết không rượu', lambda p: not alc(p)),
         ('qua-tet-co-ruou-vang', 'Quà Tết có rượu vang', lambda p: alc(p)),
         ('hop-qua-tet', 'Hộp quà Tết', lambda p: qc(p) == 'hop'),
         ('gio-qua-tet', 'Giỏ quà Tết', lambda p: qc(p) == 'gio'),
         ('vali-qua-tet-khung-tranh', 'Vali khung tranh quà Tết', lambda p: qc(p) == 'vali'),
         ('qua-tet-mau-do', 'Quà Tết màu đỏ', lambda p: 'd' in cols(p)),
         ('nguon-hang-qua-tet-si', 'Quà Tết giá sỉ cho đại lý', None)]
# Tiêu đề trên Google theo cụm khách hay gõ (phan-mem-qua-tet/tu-dong/bo-tu-khoa.md)
TTL = {'hop-qua-tet': 'Mẫu hộp quà Tết 2027 – %d mẫu kèm giá sỉ | TOMI GIFT',
       'gio-qua-tet': 'Mẫu giỏ quà Tết 2027 – %d mẫu kèm giá sỉ | TOMI GIFT',
       'qua-tet-khong-ruou': 'Hộp quà Tết, giỏ quà Tết không rượu – %d mẫu 2027 | TOMI GIFT',
       'qua-tet-co-ruou-vang': 'Hộp quà Tết rượu vang, giỏ quà Tết rượu vang – %d mẫu | TOMI GIFT',
       'qua-tet-mau-do': 'Hộp quà Tết màu đỏ, mẫu giỏ quà Tết màu đỏ – %d mẫu 2027 | TOMI GIFT'}

def landing(slug, h1, ttl, desc, intro, ps, extra='', after=''):
    path = '/mau/%s/' % slug
    ldb, nav = crumbs([('Trang chủ', '/'), ('Mẫu quà Tết 2027', '/mau/'), (h1, path)])
    ps = sorted(ps, key=lambda p: -(p['price'] or 0))  # giá cao xuống thấp (anh Toàn chốt 26/12/2026)
    grid = '<ul class="grid">%s</ul>' % ''.join(mini(p) for p in ps) if ps else ''
    other = ''.join('<a href="/mau/%s/">%s</a>' % (b[3], b[1]) for b in BUD if b[3] != slug) + ''.join(
        '<a href="/mau/%s/">%s</a>' % (t[0], t[1]) for t in TOPIC if t[0] != slug)
    body = ('<main>\n<div class="wrap">%s<h1 class="hh">%s</h1><p class="lead">%s</p>%s%s'
            '<div class="cta"><a class="btn btn-red" href="/#lien-he">Báo giá</a>'
            '<a class="btn btn-zl" href="%s" target="_blank" rel="noopener">Nhắn Zalo</a></div>'
            '%s<section><h2>Xem thêm</h2><nav class="chips wr">%s</nav></section></div>\n</main>\n'
            % (nav, e(h1), intro, extra, grid + after, ZALO, doc_them(slug), other))
    img = thumb(absimg(ps[0]['images'][0]['src']), 1000) if ps else SITE + '/assets/hero.jpg'
    return head(ttl, desc, path, img, ldb) + body + FOOT + thanh() + '</body>\n</html>\n'

def rng(ps):
    n = sorted(len(goods(p)) for p in ps if goods(p))
    return ('từ %d đến %d món' % (n[0], n[-1]) if n[0] != n[-1] else '%d món' % n[0]) if n else ''

def si_page(slug):
    pr = [p['price'] for p in P if p['price']]
    segs = ''.join('<li><a href="/mau/%s/"><b>%s</b><span>%d mẫu</span></a></li>' % (b[3], b[1], sum(1 for p in P if bud(p) is b)) for b in BUD if any(bud(p) is b for p in P))
    intro = ('Giỏ quà Tết, hộp quà Tết giá sỉ lấy trực tiếp từ xưởng TOMI GIFT tại phường Bồ Đề, Hà Nội, dành cho cộng tác viên, khách sỉ, đại lý và nhà phân phối. '
             'Bộ sưu tập Tết 2027 có %d mẫu hộp quà, giá sỉ từ %s đến %s mỗi set, chia theo 5 mức ngân sách để quý đối tác chọn hàng theo phân khúc khách của mình.') % (len(P), vnd(min(pr)), vnd(max(pr)))
    ban = [p for k in ('ban', 'hot') for p in P if NHAN.get(norm(p['code'])) == k][:8]
    dau = ('<div class="si"><div><b>Chính sách đại lý gửi riêng</b><p>Giá trên web là giá sỉ, áp dụng từ 15–20 set, mỗi mã từ 5 set. Chính sách cho đại lý, cộng tác viên, nhà phân phối được gửi riêng qua Zalo.</p></div>'
           '<div class="cta"><a class="btn btn-red" href="%s" target="_blank" rel="noopener">Nhắn Zalo nhận chính sách</a></div></div>'
           '<section><h2>Mẫu bán chạy</h2><ul class="grid">%s</ul><p class="more"><a href="/mau/">Xem toàn bộ %d mẫu</a></p></section>') % (ZALO, ''.join(mini(p) for p in ban), len(P))
    body = ('<section><h2>Vì sao nhập hàng từ xưởng</h2><ul class="bn">'
            '<li><b>Tối ưu chi phí nhập hàng</b>Nguồn quà Tết theo mùa lấy trực tiếp từ xưởng.</li>'
            '<li><b>Mẫu mã đa dạng để cạnh tranh</b>Nhiều phân khúc giá, nhiều màu hộp, có set có rượu và không rượu.</li>'
            '<li><b>Chủ động nguồn hàng mùa cao điểm</b>Công suất đóng gói lên đến 2.000 phần quà/ngày; vật tư và bao bì được chuẩn bị theo kế hoạch mùa vụ.</li></ul></section>'
            '<section><h2>Danh mục theo phân khúc giá</h2><ul class="bg">%s</ul><p class="more"><a href="/mau/">Xem toàn bộ %d mẫu kèm ảnh thật và thành phần</a></p></section>'
            '<section><h2>Nguồn hàng minh bạch</h2><ul class="it">'
            '<li>Bánh kẹo, đồ uống là hàng thương hiệu có hóa đơn chứng từ.</li>'
            '<li>Thành phần ghi rõ cho từng mẫu trên website.</li>'
            '<li>Kiểm tra thành phần, hình thức, quy cách và số lượng trước khi xuất hàng.</li>'
            '<li>Hỗ trợ xuất hóa đơn VAT; giao hàng toàn quốc.</li></ul></section>'
            '<section><h2>Chính sách theo từng nhóm đối tác</h2><dl class="fq">'
            '<dt>Cộng tác viên, khách sỉ và đại lý</dt><dd>Chính sách nhập hàng và giá đại lý được gửi riêng khi quý đối tác liên hệ qua Zalo hoặc hotline %s.</dd>'
            '<dt>Nhà phân phối</dt><dd>Chính sách riêng theo quy mô và doanh số hợp tác. Quý đối tác gửi nhu cầu qua form hoặc gọi hotline %s để trao đổi trực tiếp.</dd>'
            '<dt>Nhận catalogue như thế nào?</dt><dd>Toàn bộ mẫu, thành phần và giá sỉ có trên website. Chính sách đại lý được gửi riêng khi liên hệ.</dd></dl></section>'
            '<div class="cta"><a class="btn btn-red" href="%s" target="_blank" rel="noopener">Nhắn Zalo nhận chính sách</a>'
            '<a class="btn btn-zl" href="tel:%s">Gọi %s</a><a class="btn btn-ln" href="/#lien-he">Gửi nhu cầu</a></div>') % (
            segs, len(P), PHONE_TXT, PHONE_TXT, ZALO, PHONE, PHONE_TXT)
    path = '/mau/%s/' % slug; h1 = 'Quà Tết giá sỉ 2027'
    ldb, nav = crumbs([('Trang chủ', '/'), ('Mẫu quà Tết 2027', '/mau/'), (h1, path)])
    other = ''.join('<a href="/mau/%s/">%s</a>' % (t[0], t[1]) for t in TOPIC if t[0] != slug)
    html_ = ('<main>\n<div class="wrap">%s<h1 class="hh">Giỏ quà Tết, hộp quà Tết giá sỉ 2027 <em>cho đại lý, cộng tác viên</em></h1><p class="lead">%s</p>%s%s'
             '%s<section><h2>Xem thêm</h2><nav class="chips wr">%s</nav></section></div>\n</main>\n') % (nav, e(intro), dau, body, doc_them(slug), other)
    return head('Giỏ quà Tết giá sỉ, hộp quà Tết giá sỉ 2027 tại xưởng | TOMI GIFT',
                'Nhập sỉ giỏ quà Tết, hộp quà Tết 2027 trực tiếp tại xưởng ở Hà Nội cho cộng tác viên, đại lý, nhà phân phối: %d mẫu, nhiều tầm giá, hàng có hóa đơn. Zalo %s.' % (len(P), PHONE_TXT),
                path, SITE + '/assets/hero.jpg', ldb) + html_ + FOOT + thanh() + '</body>\n</html>\n'

def bud_faq(b, ps):
    pr = [p['price'] for p in ps if p['price']]
    qa = [('Quà Tết %s gồm những mẫu nào?' % b[4],
           'Bộ sưu tập Tết 2027 của TOMI GIFT có %d mẫu hộp quà %s, giá sỉ từ %s đến %s mỗi set. Mỗi mẫu trong danh sách có ảnh thật và danh sách thành phần.' % (len(ps), b[4], vnd(min(pr)), vnd(max(pr)))),
          ('Giá trên website đã gồm VAT chưa?', 'Chưa. Giá sỉ chưa gồm VAT. TOMI GIFT hỗ trợ xuất hóa đơn VAT; giá số lượng lớn được xác nhận khi báo giá.'),
          ('Có in logo doanh nghiệp lên hộp quà %s không?' % b[4], 'Có, nhận in logo từ 10 set. TOMI GIFT cá nhân hóa bộ quà theo nhận diện thương hiệu của doanh nghiệp; mẫu và thiết kế được duyệt trước khi sản xuất.'),
          ('Đặt quà Tết 2027 muộn nhất khi nào?', 'TOMI GIFT nhận đơn quà Tết 2027 đến 20 tháng Chạp (27/01/2027). Đơn số lượng lớn nên liên hệ sớm để chủ động lịch giao.'),
          ('Có giao hàng ngoài Hà Nội không?', 'Có. Xưởng ở phường Bồ Đề, Hà Nội và giao hàng toàn quốc.')]
    return '<section><h2>Câu hỏi thường gặp</h2><dl class="fq">%s</dl></section>' % ''.join('<dt>%s</dt><dd>%s</dd>' % (e(q), e(a)) for q, a in qa)

def lands():
    out = []
    for b in BUD:
        ps = [p for p in P if bud(p) is b]
        if not ps: continue
        na = sum(1 for p in ps if alc(p))
        intro = ('%d mẫu hộp quà Tết 2027 có giá sỉ %s mỗi set, %s%s. '
                 'Giá chưa gồm VAT; giá số lượng lớn được xác nhận khi báo giá. %s') % (
            len(ps), b[4], rng(ps), ', có cả set có rượu và không rượu' if 0 < na < len(ps) else '', SERV)
        out.append((b[3], landing(b[3], 'Quà Tết 2027 ' + b[4], 'Hộp quà, giỏ quà Tết %s – %d mẫu 2027 | TOMI GIFT' % (KTXT[b[3]], len(ps)),
            'Tra cứu %d mẫu hộp quà Tết 2027 giá sỉ %s, kèm ảnh thật và thành phần từng set. Tư vấn, báo giá qua Zalo %s.' % (len(ps), b[4], PHONE_TXT),
            e(intro), ps, '', bud_faq(b, ps))))
    for slug, h1, fn in TOPIC:
        if slug == 'nguon-hang-qua-tet-si':
            out.append((slug, si_page(slug))); continue
        if fn:
            ps = [p for p in P if fn(p)]
            if not ps: continue
            intro = '%d mẫu %s, %s, giá sỉ từ %s đến %s mỗi set. Giá chưa gồm VAT. %s' % (
                len(ps), 'hộp quà Tết 2027 ' + h1.split('Tết ')[1] if 'Tết ' in h1 else h1[0].lower() + h1[1:] + ' 2027', rng(ps), vnd(min(p['price'] for p in ps if p['price'])), vnd(max(p['price'] for p in ps if p['price'])), SERV)
            out.append((slug, landing(slug, h1 + ' 2027', TTL[slug] % len(ps) if slug in TTL else '%s 2027 – %d mẫu giá sỉ | TOMI GIFT' % (h1, len(ps)),
                'Tra cứu %d mẫu %s 2027 kèm ảnh thật, thành phần và giá sỉ. Tư vấn qua Zalo %s.' % (len(ps), h1[0].lower() + h1[1:], PHONE_TXT),
                e(intro), ps)))
        else:
            intro = ('TOMI GIFT thiết kế bộ quà và cá nhân hóa theo nhận diện thương hiệu của doanh nghiệp, dành cho nhân viên, khách hàng và đối tác. '
                     'Xưởng và kho tại phường Bồ Đề, Hà Nội; giao hàng toàn quốc.')
            steps = ('<section><h2>Bốn bước đặt quà</h2><ol class="st">'
                     '<li><b>Tiếp nhận nhu cầu</b>Quý khách gửi số lượng, ngân sách, thời gian và mẫu quan tâm qua form, hotline hoặc Zalo.</li>'
                     '<li><b>Tư vấn và báo giá</b>TOMI GIFT đề xuất mẫu phù hợp và báo giá theo số lượng, yêu cầu cá nhân hóa.</li>'
                     '<li><b>Thống nhất và duyệt mẫu</b>Hai bên chốt mẫu, thành phần, thiết kế và lịch bàn giao.</li>'
                     '<li><b>Triển khai và bàn giao</b>Sản xuất, đóng gói, kiểm tra và giao đến địa điểm đã thống nhất.</li></ol>'
                     '<h2>Chọn mẫu theo ngân sách</h2><ul class="bg">%s</ul></section>') % ''.join(
                '<li><a href="/mau/%s/"><b>%s</b><span>%d mẫu</span></a></li>' % (b[3], b[1], sum(1 for p in P if bud(p) is b)) for b in BUD if any(bud(p) is b for p in P))
            faq = ('<section><h2>Câu hỏi thường gặp</h2><dl class="fq">'
                   '<dt>Có in logo và thiết kế riêng không?</dt><dd>Có, nhận in logo từ 10 set. TOMI GIFT gửi hình mẫu có logo để quý khách duyệt trước khi làm. TOMI GIFT thiết kế bộ quà và cá nhân hóa theo nhận diện thương hiệu của doanh nghiệp. Chi tiết thiết kế và chi phí được thống nhất khi tư vấn.</dd>'
                   '<dt>Có duyệt mẫu trước khi sản xuất không?</dt><dd>Có. Mẫu, thành phần và thiết kế được hai bên thống nhất trước khi sản xuất.</dd>'
                   '<dt>Có xuất hóa đơn VAT không?</dt><dd>Có. TOMI GIFT hỗ trợ xuất hóa đơn VAT. Giá sỉ trên website chưa gồm VAT.</dd>'
                   '<dt>Thời gian hoàn thiện đơn hàng bao lâu?</dt><dd>Từ 3 đến 5 ngày, tùy số lượng và thời điểm. Ngày giao được hẹn cụ thể khi xác nhận đơn. Trong mùa cao điểm, quý khách nên liên hệ sớm để chủ động lịch giao.</dd>'
                   '</dl></section>')
            out.append((slug, landing(slug, h1 + ' 2027', 'Hộp quà Tết in logo công ty – Quà Tết doanh nghiệp 2027 | TOMI GIFT',
                'Đặt hộp quà Tết, giỏ quà Tết in logo công ty theo yêu cầu cho doanh nghiệp; duyệt mẫu trước khi sản xuất, xuất hóa đơn VAT, giao toàn quốc. Zalo %s.' % PHONE_TXT,
                e(intro), [], steps + faq)))
    return out

# ---------- CẨM NANG (/cam-nang/) ----------
BY = {p['slug']: p for p in P}

def cn_tap(k):
    """Tập mẫu theo đường dẫn trang danh mục, 'tong' = tất cả."""
    if k == 'tong': return P
    b = next((b for b in BUD if b[3] == k), None)
    if b: return [p for p in P if bud(p) is b]
    return [p for p in P if next(t[2] for t in TOPIC if t[0] == k)(p)]

def cn_gia(expr):
    """'2758*80+2728*20' -> số tiền; data-g để gia.js tính lại theo catalogue khi khách mở trang."""
    n, parts = 0, []
    for x in expr.split('+'):
        c, _, q = x.partition('*'); p = BY[c]; n += p['price'] * int(q or 1); parts.append(norm(p['code']) + '*' + (q or '1'))
    return '<span data-g="%s">%s</span>' % ('+'.join(parts), vnd(n))

def cn_the(m):
    k, _, a = m.group(1).strip().partition(' ')
    if k == 'gia': return cn_gia(a)
    if k == 'ma': return '<a href="/mau/%s/">%s</a>' % (a, e(BY[a]['code']))
    if k == 'mon': return '%d món' % len(goods(BY[a]))
    if k == 'so': return str(len(cn_tap(a)))
    if k == 'tu': return vnd(min(p['price'] for p in cn_tap(a) if p['price']))
    if k == 'khoang': return rng(cn_tap(a))
    if k == 'chua': return str(sum(1 for p in P if any(re.search(a, plain(g)) for g in goods(p))))
    if k == 'mau': return '<ul class="grid">%s</ul>' % ''.join(mini(BY[c]) for c in a.split())
    raise KeyError(k)

def cn_inline(t):
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(t, quote=False))
    t = re.sub(r'\[([^\]]+)\]\((/[^)\s]*|https://[^)\s]+)\)', lambda m: '<a href="%s"%s>%s</a>' % (
        m.group(2), ' target="_blank" rel="noopener"' if m.group(2).startswith('http') else '', m.group(1)), t)
    return re.sub(r'\{\{(.+?)\}\}', lambda m: cn_the(re.match(r'(.*)', html.unescape(m.group(1)))), t)

def cn_html(md):
    out, li = [], md.strip().split('\n'); i = 0
    def run(rx):
        nonlocal i; r = []
        while i < len(li) and re.match(rx, li[i]): r.append(re.sub(rx, '', li[i], count=1)); i += 1
        return r
    while i < len(li):
        x = li[i]
        if not x.strip(): i += 1
        elif x.startswith('## '): out.append('<h2>%s</h2>' % cn_inline(x[3:])); i += 1
        elif x.startswith('{{mau '): out.append(cn_inline(x)); i += 1
        elif x.startswith('- '): out.append('<ul class="ar-l">%s</ul>' % ''.join('<li>%s</li>' % cn_inline(y) for y in run(r'- ')))
        elif re.match(r'\d+\. ', x):
            st = int(x.split('.')[0]); out.append('<ol class="ar-l"%s>%s</ol>' % (' start="%d"' % st if st > 1 else '', ''.join('<li>%s</li>' % cn_inline(y) for y in run(r'\d+\. '))))
        elif x.startswith('> '): out.append('<blockquote>%s</blockquote>' % cn_inline(x[2:])); i += 1
        elif x.startswith('|'):
            # dấu | trong {{...}} không phải vạch cột
            rows = []
            while i < len(li) and li[i].startswith('|'):
                rows.append([c.strip() for c in re.split(r'\|(?![^{]*\}\})', li[i])[1:-1]]); i += 1
            assert len({len(r) for r in rows}) == 1, rows
            out.append('<div class="tb"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (
                ''.join('<th scope="col">%s</th>' % cn_inline(c) for c in rows[0]),
                ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % cn_inline(c) for c in r) for r in rows[1:])))
        elif x.startswith('? '):
            q = x[2:]; i += 1; out.append('<h3>%s</h3><p>%s</p>' % (cn_inline(q), cn_inline(li[i]))); i += 1
        else: out.append('<p>%s</p>' % cn_inline(x)); i += 1
    return '\n'.join(out)

def cn_doc():
    bai, d = [], os.path.join(ROOT, '_tools', 'cam-nang')
    for f in sorted(os.listdir(d)):
        if not f.endswith('.md'): continue
        dau, _, than = open(os.path.join(d, f), encoding='utf-8').read().partition('\n\n')
        a = dict(x.split(': ', 1) for x in dau.strip().split('\n')); a['slug'] = f[:-3]
        try:
            for k in ('h1', 'title', 'mo_ta', 'tom_tat'): a[k] = html.unescape(re.sub('<.*?>', '', cn_inline(a[k])))
            a['nhanh'], a['than'] = cn_inline(a['nhanh']), cn_html(than)
            a['anh'] = next((BY[c] for c in re.search(r'\{\{mau (.+?)\}\}', than).group(1).split()), None) if '{{mau ' in than else None
        except KeyError as ex: sys.exit('Bài cẩm nang %s nhắc tới mã hoặc thẻ không còn: %s. Sửa _tools/cam-nang/%s rồi chạy lại.' % (a['slug'], ex, f))
        a['trang'] = a['trang'].split(); bai.append(a)
    return sorted(bai, key=lambda a: int(a['thu_tu']))

def cn_the_bai(a):
    return '<li><a class="cn" href="/cam-nang/%s/"><small>%s</small><b>%s</b><span>%s</span></a></li>' % (a['slug'], e(a['nhom']), e(a['h1']), e(a['tom_tat']))

def doc_them(slug):
    r = [a for a in BAI if slug in a['trang']][:3]
    return '<section><h2>Nên đọc trước khi chọn</h2><ul class="cn-g">%s</ul></section>' % ''.join(map(cn_the_bai, r)) if r else ''

def ngay_vn(d): return '/'.join(reversed(d.split('-')))

def cn_page(a):
    path = '/cam-nang/%s/' % a['slug']
    ldb, nav = crumbs([('Trang chủ', '/'), ('Cẩm nang quà Tết', '/cam-nang/'), (a['h1'], path)])
    img = thumb(absimg(a['anh']['images'][0]['src']), 1200) if a['anh'] else '/assets/hero.jpg'
    if img.startswith('/'): img = SITE + img
    ten = {t[0]: t[1] for t in TOPIC}; ten.update({b[3]: 'Quà Tết ' + b[4] for b in BUD})
    khac = sorted([b for b in BAI if b is not a], key=lambda b: (b['nhom'] != a['nhom'], int(b['thu_tu'])))[:3]
    body = ('<main>\n<div class="wrap">%s<article class="ar"><p class="ey">%s</p><h1 class="hh">%s</h1>'
            '<p class="ar-m">TOMI GIFT · Cập nhật <time datetime="@@NGAY@@">@@NGAYVN@@</time></p>'
            '<div class="ar-n"><b>Trả lời nhanh</b><p>%s</p></div>\n%s\n'
            '<div class="cta"><a class="btn btn-red" href="/#lien-he">Nhận báo giá</a>'
            '<a class="btn btn-zl" href="%s" target="_blank" rel="noopener">Hỏi qua Zalo %s</a></div>'
            '<nav class="chips wr ar-t" aria-label="Trang mẫu liên quan">%s</nav></article>'
            '<section><h2>Bài liên quan</h2><ul class="cn-g">%s</ul></section></div>\n</main>\n') % (
            nav, e(a['nhom']), e(a['h1']), a['nhanh'], a['than'], ZALO, PHONE_TXT,
            ''.join('<a href="/mau/%s/">%s</a>' % (t, e(ten[t])) for t in a['trang']), ''.join(map(cn_the_bai, khac)))
    org = {'@type': 'Organization', 'name': 'TOMI GIFT', 'url': SITE + '/', 'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/logo.png'}}
    ld = [ldb, {'@context': 'https://schema.org', '@type': 'Article', 'headline': a['h1'], 'description': a['mo_ta'], 'image': [img],
                'datePublished': a['ngay'], 'dateModified': '@@NGAY@@', 'inLanguage': 'vi', 'mainEntityOfPage': SITE + path, 'author': org, 'publisher': org}]
    return head(a['title'] + ' | TOMI GIFT', a['mo_ta'], path, img, ld).replace('content="website"', 'content="article"', 1) + body + FOOT + thanh() + '</body>\n</html>\n'

def cn_hub():
    path = '/cam-nang/'
    ldb, nav = crumbs([('Trang chủ', '/'), ('Cẩm nang quà Tết', path)])
    nh = list(dict.fromkeys(a['nhom'] for a in BAI))
    secs = ''.join('<section><h2>%s</h2><ul class="cn-g">%s</ul></section>' % (e(n), ''.join(cn_the_bai(a) for a in BAI if a['nhom'] == n)) for n in nh)
    body = ('<main>\n<div class="wrap">%s<h1 class="hh">Cẩm nang quà Tết 2027</h1>'
            '<p class="lead">Cách chọn quà theo ngân sách, theo người nhận, đặt quà in logo và kinh nghiệm nhập giỏ quà Tết về bán. Giá trong bài lấy theo catalogue Tết 2027.</p>%s'
            '<p class="more"><a href="/mau/">Xem báo giá %d mẫu quà Tết 2027</a></p></div>\n</main>\n') % (nav, secs, len(P))
    return head('Cẩm nang quà Tết 2027: chọn quà, đặt quà, kinh doanh quà Tết | TOMI GIFT',
                'Cẩm nang quà Tết 2027: nên tặng gì cho nhân viên, khách hàng, đối tác; đặt quà in logo, lịch đặt quà, lời chúc Tết và kinh nghiệm kinh doanh giỏ quà Tết.',
                path, SITE + '/assets/hero.jpg', ldb) + body + FOOT + thanh() + '</body>\n</html>\n'

def trang_404():
    s = head('Không tìm thấy trang | TOMI GIFT', 'Trang không còn hoặc địa chỉ gõ nhầm.', '/404.html', SITE + '/assets/hero.jpg', {'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Không tìm thấy trang'})
    s = re.sub(r'<link rel="canonical"[^>]*>', '<meta name="robots" content="noindex">', s)
    chips = ''.join('<a href="/mau/%s/">%s</a>' % (x[3], x[1]) for x in BUD) + ''.join('<a href="/mau/%s/">%s</a>' % (t[0], t[1]) for t in TOPIC)
    return s + ('<main><div class="wrap"><h1 class="hh" style="padding-top:40px">Trang này không còn</h1><p class="lead">Mẫu có thể đã dừng sản xuất hoặc địa chỉ bị gõ nhầm. Quý khách xem các nhóm mẫu đang có bên dưới, hoặc nhắn Zalo %s để được tìm giúp.</p>'
                '<div class="cta"><a class="btn btn-red" href="/mau/">Xem tất cả mẫu quà Tết</a><a class="btn btn-zl" href="%s" target="_blank" rel="noopener">Hỏi qua Zalo</a></div>'
                '<nav class="chips wr" style="margin-top:22px">%s</nav></div></main>\n') % (PHONE_TXT, ZALO, chips) + FOOT + thanh() + '</body>\n</html>\n'

# Trang đích cho quảng cáo Google (25/12/2026): CHỈ mẫu không rượu, không link sang trang có set rượu,
# vì Google chỉ cho quảng cáo đồ uống có cồn tới 5,5 độ ở Việt Nam. Không vào sitemap, noindex.
QC_MA = '2706d 2710d 2723xd 2771d 2758 2711d 2772d 2742 2762 2763 2764 2715d 2773 2768'.split()
# Đoạn riêng cho từng nhóm người nhận, khớp với từ khóa quảng cáo Google
QC_NHOM = [
    ('nhan-vien', 'Quà Tết cho nhân viên', 'Cả công ty thường nhận chung một mẫu, nên Quý doanh nghiệp chốt số người và ngân sách mỗi phần trước, rồi chọn mẫu sau. Bánh, kẹo và ô mai là những món cả nhà cùng dùng được trong mấy ngày Tết.', '2723xd 2706d 2710d'),
    ('khach-hang', 'Quà Tết cho khách hàng', 'Hộp quà đến tay khách là lời cảm ơn sau một năm đồng hành. Quý doanh nghiệp có thể chọn mẫu nhiều món, đủ bánh, trà và socola, rồi in logo để khách nhớ quà đến từ công ty nào.', '2758 2742 2764'),
    ('doi-tac', 'Quà Tết cho đối tác', 'Số phần thường ít hơn quà nhân viên nên có thể dành ngân sách cao hơn cho mỗi phần. Quý doanh nghiệp duyệt mẫu và thành phần trước, yên tâm khi mang quà đi biếu.', '2715d 2773 2768'),
    ('cong-doan', 'Quà Tết công đoàn', 'Mỗi mẫu ghi rõ thành phần và giá sỉ, tiện trình duyệt với ban chấp hành. TOMI GIFT báo giá theo số lượng và hỗ trợ xuất hóa đơn VAT để công đoàn làm hồ sơ quyết toán.', '2710d 2771d 2711d'),
]
# Trang báo giá sỉ cho quảng cáo tới shop, đại lý (26/12/2026, video đại lý trên TikTok). Cùng luật: chỉ mẫu không rượu, noindex,
# không vào sitemap, không ghi mức giảm đại lý, không link nhóm Zalo.
SI_NHOM = [
    ('duoi-300k', 'Dưới 300.000đ', 'Nhóm giá dễ chọn cho khách mua biếu số lượng nhiều: hàng xóm, nhân viên, khách quen của cửa hàng.', '2723xd 2706d 2710d'),
    ('400k-600k', 'Từ 400.000đ đến dưới 600.000đ', 'Nhiều món hơn, hợp khách mua biếu gia đình, thầy cô, đối tác.', '2771d 2711d 2742 2764'),
    ('tren-600k', 'Trên 600.000đ', 'Cho khách cần phần quà biếu trang trọng. Shop có thể lấy ít mã này để đủ phân khúc trên kệ.', '2715d 2773 2768'),
]
def si_nhom(ps):
    co = {p['slug']: p for p in ps}
    return '<section id="phan-khuc"><h2>Chọn hàng theo phân khúc giá</h2><ul class="qn qn-3">%s</ul></section>' % ''.join(
        '<li id="%s"><h3>%s</h3><p>%s</p><p class="qn-m"><b>Mẫu gợi ý</b>%s</p></li>' % (i, e(t), e(d), ''.join(
            '<a href="#m-%s">%s, <span data-g="%s*1">%s</span></a>' % (p['slug'], e(p['code']), re.sub(r'[^0-9A-Z]', '', norm(p['code'])), vnd(p['price']))
            for p in (co[x] for x in ma.split() if x in co))) for i, t, d, ma in SI_NHOM)

def qc_nhom(ps):
    co = {p['slug']: p for p in ps}; ra = []
    for i, t, d, ma in QC_NHOM:
        m = sorted((co[x] for x in ma.split() if x in co), key=lambda p: p['price'])
        ra.append('<li id="%s"><h3>%s</h3><p>%s</p>%s</li>' % (i, e(t), e(d), ('<p class="qn-m"><b>Mẫu gợi ý</b>%s</p>' % ''.join(
            '<a href="#m-%s">%s, <span data-g="%s*1">%s</span></a>' % (p['slug'], e(p['code']), re.sub(r'[^0-9A-Z]', '', norm(p['code'])), vnd(p['price'])) for p in m)) if m else ''))
    return ('<section id="nguoi-nhan"><h2>Chọn quà theo người nhận</h2><ul class="qn">%s<li id="in-logo" class="qn-w"><h3>Hộp quà Tết in logo công ty</h3>'
            '<p>Nhận in từ 10 set. Quý doanh nghiệp gửi logo, số lượng và ngân sách. TOMI GIFT tư vấn mẫu hộp phù hợp, thống nhất vị trí logo và chi phí in trong báo giá. Duyệt mẫu xong mới sản xuất.</p>'
            '<p><a class="btn btn-ln" href="#bao-gia">Gửi yêu cầu in logo</a></p></li></ul></section>') % ''.join(ra)

# (đoạn của trang doanh nghiệp, đoạn thay cho trang sỉ)
SI_CHU = [
    ('<h1 class="hh">Quà Tết doanh nghiệp 2027</h1>', '<h1 class="hh">Giỏ, hộp quà Tết giá sỉ 2027</h1>'),
    ('Quà Tết cho nhân viên, khách hàng và đối tác, có in logo công ty. Quý doanh nghiệp chọn mẫu, số lượng và để lại số điện thoại, TOMI GIFT đề xuất mẫu và gửi báo giá.',
     'Hàng lấy thẳng từ xưởng cho shop quà, tạp hóa, đại lý. Anh chị để lại số điện thoại, TOMI GIFT gọi lại và gửi báo giá sỉ.'),
    ('<li>In logo từ 10 set, cá nhân hóa theo nhận diện của doanh nghiệp</li><li>Duyệt mẫu, thành phần, thiết kế trước khi sản xuất</li>',
     '<li>Giá sỉ áp dụng từ 15–20 set, mỗi mã từ 5 set</li><li>Kiểm tra thành phần, hình thức và số lượng trước khi xuất hàng</li>'),
    ('data-type="Doanh nghiệp đặt quà"', 'data-type="Khách sỉ, đại lý"'),
    ('<h2>Nhận báo giá</h2>', '<h2>Nhận báo giá sỉ</h2>'),
    ('Tên công ty<input', 'Tên shop, khu vực bán<input'),
    ('Nhận giá theo số lượng</button>', 'Nhận báo giá sỉ</button>'),
    ('tên, công ty (không', 'tên, shop (không'),
    ('Mẫu quà Tết cho doanh nghiệp <small>', 'Mẫu quà Tết giá sỉ <small>'),
    ('Giá số lượng lớn được xác nhận khi báo giá.', 'Chính sách cho đại lý được gửi riêng khi báo giá.'),
    ('<h2>Bốn bước đặt quà</h2>', '<h2>Bốn bước lấy hàng</h2>'),
    ('Chọn mẫu, số lượng, để lại số điện thoại.', 'Chọn mẫu, số lượng, để lại số điện thoại của shop.'),
    ('TOMI GIFT đề xuất mẫu phù hợp và báo giá theo số lượng.', 'TOMI GIFT gọi lại, gửi mẫu phù hợp và báo giá sỉ.'),
    ('<b>Duyệt mẫu</b>Chốt mẫu, thành phần, thiết kế logo và lịch giao.', '<b>Chốt đơn</b>Chốt mã, số lượng từng mã và lịch giao.'),
    ('<b>Sản xuất, giao hàng</b>', '<b>Đóng gói, giao hàng</b>'),
    ('<dt>Đặt tối thiểu bao nhiêu set?</dt><dd>Khách doanh nghiệp không áp dụng số lượng tối thiểu chung. TOMI GIFT tư vấn theo số lượng thực tế của từng đơn.</dd>',
     '<dt>Lấy tối thiểu bao nhiêu set?</dt><dd>Giá sỉ áp dụng từ 15–20 set, mỗi mã từ 5 set.</dd>'),
    ('<dt>Có in logo công ty không?</dt><dd>Có, nhận in logo từ 10 set. TOMI GIFT gửi hình mẫu có logo để quý doanh nghiệp duyệt trước khi làm. Chi phí in được thống nhất khi báo giá.</dd>',
     '<dt>Đại lý có chính sách riêng không?</dt><dd>Có. Chính sách được gửi riêng cho từng anh chị khi TOMI GIFT liên hệ lại.</dd>'),
    ('Từ 3 đến 5 ngày, tùy số lượng và thời điểm, được hẹn cụ thể khi báo giá. Quý doanh nghiệp nên đặt sớm để chủ động lịch giao.', 'Từ 3 đến 5 ngày, tùy số lượng và thời điểm, được hẹn cụ thể khi báo giá. Anh chị nên đặt sớm để có hàng bán trước Tết.'),
]
def qc_page(si=False):
    ps = [BY[m] for m in QC_MA if m in BY and BY[m]['price'] and not alc(BY[m])]
    ps.sort(key=lambda p: p['price'])
    def the(p):
        im = p['images'][0]; k = re.sub(r'[^0-9A-Z]', '', norm(p['code']))
        return ('<li class="mc" id="m-%s"><img src="%s" alt="%s" loading="lazy" decoding="async" width="600" height="600">%s<span class="mc-t">%s</span>'
                '<span class="mc-p"><span data-g="%s*1">%s</span><small>giá sỉ / set</small></span><p class="qc-i">%s</p>'
                '<button type="button" class="btn btn-ln qc-b" data-ma="%s" data-k="%s">Chọn mẫu này</button></li>') % (
                p['slug'], e(bia(p)), e(im.get('alt') or 'Hộp quà ' + p['code']), nhan(p), e(title_of(p)), k, vnd(p['price']), e(', '.join(goods(p))), e(p['code']), k)
    chon = [BY[m] for m in (('2723xd', '2771d', '2715d') if si else ('2706d', '2742', '2773')) if m in BY and BY[m] in ps]
    san = chon[len(chon) // 2]; nhom_ten = () if si else ('Nhân viên', 'Khách hàng', 'Đối tác')
    def khoa(p): return re.sub(r'[^0-9A-Z]', '', norm(p['code']))
    qm = ''.join('<button type="button" data-chon="%s" data-k="%s" aria-pressed="%s"><img src="%s" alt="%s" width="300" height="300" decoding="async">%s<b data-g="%s*1">%s</b></button>' % (
        e(p['code']), khoa(p), 'true' if p is san else 'false', e(thumb(bia(p), 360)), e('Hộp quà ' + p['code']),
        nhom_ten[i] if len(chon) == len(nhom_ten) else QC.get(qc(p), 'Hộp quà') + ' ' + e(p['code']), khoa(p), vnd(p['price'])) for i, p in enumerate(chon))
    sl0 = 15 if si else 50
    if si:
        s = head('Giỏ quà Tết, hộp quà Tết giá sỉ 2027 cho shop, đại lý | TOMI GIFT',
                 'Giỏ quà Tết, hộp quà Tết giá sỉ 2027 tại xưởng Hà Nội: %d mẫu không rượu kèm giá sỉ, lấy từ 15–20 set, mỗi mã từ 5 set. Để lại số để nhận báo giá sỉ.' % len(ps),
                 '/bao-gia-si/', SITE + '/assets/hero.jpg', {'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Giỏ, hộp quà Tết giá sỉ 2027'})
    else:
        s = head('Quà Tết doanh nghiệp 2027, in logo, báo giá theo số lượng | TOMI GIFT',
                 'Quà Tết doanh nghiệp 2027: %d mẫu không rượu kèm giá sỉ, in logo công ty, duyệt mẫu trước khi sản xuất, xuất hóa đơn VAT. Zalo %s.' % (len(ps), PHONE_TXT),
                 '/bao-gia-doanh-nghiep/', SITE + '/assets/hero.jpg', {'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Quà Tết doanh nghiệp 2027'})
    s = re.sub(r'<link rel="canonical"[^>]*>', '<meta name="robots" content="noindex">', s)
    s = re.sub(r'<header class="top">.*?</header>', lambda m: ('<header class="top"><div class="top-in"><span class="logo"><img src="/assets/logo.png" alt="Logo TOMI GIFT" width="50" height="48"><b>TOMI GIFT</b></span>'
               '<nav class="top-nav" aria-label="Liên hệ"><a href="tel:%s">%s</a><a class="zl" href="%s" target="_blank" rel="noopener">Zalo</a></nav></div></header>') % (PHONE, PHONE_TXT, ZALO), s, flags=re.S)
    css = ('<style>.qc-h{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);grid-template-areas:"a f" "b f";grid-template-rows:auto 1fr;gap:0 40px;padding:34px 0 8px;align-items:start}.qc-a{grid-area:a}.qc-b2{grid-area:b}.qc-h .qf{grid-area:f}.tu-tt .btn-zl,.tu-tt .top-nav .zl{display:none}.tu-tt .bar{display:block}.tu-tt .bar .btn{display:flex}.tu-tt .bar .btn-zl{display:none}@media(min-width:861px){.tu-tt .bar{display:none}}.qn-3{grid-template-columns:repeat(3,1fr)!important}.qc-h .it{margin-top:14px}'
           '.qf{background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px;box-shadow:0 14px 34px rgba(58,25,20,.08);scroll-margin-top:80px}.qf h2{font-size:1.4rem;margin-bottom:12px}'
           '.qf label{display:block;font-weight:700;font-size:.86rem;margin-bottom:12px}.qf input:not([type=checkbox]),.qf select{display:block;width:100%;min-height:46px;margin-top:4px;padding:10px 12px;border:1px solid #cdbfa9;border-radius:10px;font:400 16px var(--sans);background:#fff;color:var(--text)}'
           '.qf .btn{width:100%}'
           '.qf-s{margin-top:10px;font-size:.9rem}.qf-s.err{color:#b3261e}.qf-s a{font-weight:700;text-decoration:underline}'
           '.qc-i{color:var(--muted);font-size:.84rem;line-height:1.5;padding:0 12px 12px}.qc-b{margin:auto 12px 14px;min-height:44px;padding:8px 12px;font-size:.88rem;background:#fff}'
           '.qn{list-style:none;padding:0;margin:18px 0 0;display:grid;grid-template-columns:1fr 1fr;gap:16px}.qn>li{background:#fff;border:1px solid var(--line);border-radius:16px;padding:20px;scroll-margin-top:90px}.qn h3{font-size:1.15rem;margin:0 0 8px}.qn p{margin:0 0 12px}.qn p:last-child{margin:0}.qn-w{grid-column:1/-1}'
           '.qn-m b{display:block;font-size:.86rem;margin-bottom:6px}.qn-m a{display:inline-block;padding:9px 12px;margin:0 6px 6px 0;border:1px solid var(--line);border-radius:10px;font-size:.88rem}.grid .mc{scroll-margin-top:90px}@media(max-width:700px){.qn,.qn-3{grid-template-columns:1fr!important}}'
           '@media(max-width:860px){.qc-a .lead{display:none}.qc-h{grid-template-columns:minmax(0,1fr);grid-template-areas:"a" "f" "b";grid-template-rows:none;gap:18px;padding-top:20px}}@media(max-width:480px){.qc-i{font-size:.78rem}.top-nav{gap:10px}.logo b{display:none}}</style></head>')
    s = s.replace('</head>', DAT_CSS, 1).replace('</head>', css, 1)
    body = ('<main><div class="wrap"><div class="qc-h"><div class="qc-a"><p class="ey">Xưởng tại Hà Nội</p><h1 class="hh">Quà Tết doanh nghiệp 2027</h1>'
            '<p class="lead">Quà Tết cho nhân viên, khách hàng và đối tác, có in logo công ty. Quý doanh nghiệp chọn mẫu, số lượng và để lại số điện thoại, TOMI GIFT đề xuất mẫu và gửi báo giá.</p></div>'
            '<div class="qc-b2"><ul class="it"><li>In logo từ 10 set, cá nhân hóa theo nhận diện của doanh nghiệp</li><li>Duyệt mẫu, thành phần, thiết kế trước khi sản xuất</li>'
            '<li>Nhận đơn quà Tết đến 27/01/2027 (20 tháng Chạp)</li></ul>'
            '<div class="cta"><a class="btn btn-zl" href="%s" target="_blank" rel="noopener">Nhắn Zalo %s</a><a class="btn btn-ln" href="tel:%s">Gọi %s</a></div></div>'
            '<form class="qf" id="bao-gia" data-type="Doanh nghiệp đặt quà" novalidate><h2>Nhận báo giá</h2>'
            '<span class="lb">1. Chạm mẫu quý khách thích</span><div class="qm">%s</div><p class="qm-c" aria-live="polite">Đang chọn: <b>Mã %s</b></p>'
            '<span class="lb">2. Cần khoảng bao nhiêu set?</span>%s<p class="tt"><span>Tạm tính, chưa VAT</span><b>%s</b></p>'
            '<label>3. Số điện thoại (Zalo)<input name="phone" type="tel" inputmode="tel" autocomplete="tel" maxlength="20" placeholder="09xx xxx xxx" required></label>'
            '<input type="hidden" name="code" value="%s"><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">'
            '<button class="btn btn-red" type="submit">Nhận giá theo số lượng</button><p class="qf-s" role="status" aria-live="polite"></p>'
            '<details><summary>Ghi thêm tên, công ty (không bắt buộc)</summary><label>Họ tên người liên hệ<input name="name" autocomplete="name" maxlength="80"></label>'
            '<label>Tên công ty<input name="company" autocomplete="organization" maxlength="120"></label></details>'
            '<p class="dh-l">Bấm gửi là quý khách đồng ý để TOMI GIFT liên hệ lại theo <a href="/chinh-sach-bao-mat.html" target="_blank" rel="noopener">chính sách bảo mật</a>.</p></form></div>'
            '%s'
            '%s'
            '<section id="mau"><h2>Mẫu quà Tết cho doanh nghiệp <small>%d mẫu không rượu</small></h2><p class="lead">Giá sỉ một set, chưa gồm VAT và phí vận chuyển. Giá số lượng lớn được xác nhận khi báo giá.</p><ul class="grid">%s</ul></section>'
            '<section id="quy-trinh"><h2>Bốn bước đặt quà</h2><ol class="st"><li><b>Gửi nhu cầu</b>Chọn mẫu, số lượng, để lại số điện thoại.</li><li><b>Nhận báo giá</b>TOMI GIFT đề xuất mẫu phù hợp và báo giá theo số lượng.</li>'
            '<li><b>Duyệt mẫu</b>Chốt mẫu, thành phần, thiết kế logo và lịch giao.</li><li><b>Sản xuất, giao hàng</b>Đóng gói, kiểm tra và giao đến địa điểm đã thống nhất.</li></ol></section>'
            '<section><h2>Câu hỏi thường gặp</h2><dl class="fq"><dt>Đặt tối thiểu bao nhiêu set?</dt><dd>Khách doanh nghiệp không áp dụng số lượng tối thiểu chung. TOMI GIFT tư vấn theo số lượng thực tế của từng đơn.</dd>'
            '<dt>Có in logo công ty không?</dt><dd>Có, nhận in logo từ 10 set. TOMI GIFT gửi hình mẫu có logo để quý doanh nghiệp duyệt trước khi làm. Chi phí in được thống nhất khi báo giá.</dd>'
            '<dt>Có xuất hóa đơn VAT không?</dt><dd>Có. Giá trên trang chưa gồm VAT.</dd>'
            '<dt>Hàng lỗi thì xử lý thế nào?</dt><dd>Bảo hành kỹ thuật 100%%, đổi mới 1 đổi 1 trong 48 giờ với mọi lỗi kỹ thuật.</dd>'
            '<dt>Có giao hàng toàn quốc không?</dt><dd>Có. Ngày và địa điểm giao được hẹn cụ thể khi xác nhận đơn.</dd>'
            '<dt>Bao lâu thì nhận được hàng?</dt><dd>Từ 3 đến 5 ngày, tùy số lượng và thời điểm, được hẹn cụ thể khi báo giá. Quý doanh nghiệp nên đặt sớm để chủ động lịch giao.</dd></dl></section>'
            '</div></main>\n') % (ZALO, PHONE_TXT, PHONE, PHONE_TXT, qm, e(san['code']), chon_sl(sl0), vnd(san['price'] * sl0), e(san['code']), TIN, si_nhom(ps) if si else qc_nhom(ps), len(ps), ''.join(map(the, ps)))
    if si:
        for a, b in SI_CHU:
            if body.count(a) != 1: sys.exit('Trang báo giá sỉ: không khớp đoạn "%s"' % a[:60])
            body = body.replace(a, b)
    foot = GIA_JS + ('<footer class="ft"><div class="wrap"><p>CÔNG TY TNHH TC GIFT CN HÀ NỘI · MST 0110745421</p><p>Số 84A, ngõ 264, đường Ngọc Thụy, phường Bồ Đề, Hà Nội</p>'
            '<p>Hotline / Zalo: <a href="tel:%s">%s</a> · <a href="/chinh-sach-bao-mat.html">Chính sách bảo mật</a></p></div></footer>\n'
            '<div class="bar"><a class="btn btn-zl" href="%s" target="_blank" rel="noopener">Zalo</a><a class="btn btn-red" href="#bao-gia">Báo giá</a></div>\n') % (PHONE, PHONE_TXT, ZALO)
    js = '<script src="%s" data-api="%s" defer></script>\n' % (ban('qc.js'), e(ENDPOINT))
    return s + body + foot + js + '</body>\n</html>\n'

BAI = cn_doc()

def write(rel, s):
    fp = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf-8').write(s)

state = json.load(open(STATE)) if os.path.exists(STATE) else {}
def stamp(path, content):
    h = hashlib.sha1(content.encode()).hexdigest()
    old = state.get(path)
    if not old or old['h'] != h: state[path] = {'h': h, 'd': TODAY}
    return state[path]['d']

# xoa trang cua mau khong con
mdir = os.path.join(ROOT, 'mau')
LANDS = lands()
for a in BAI:  # liên kết trong bài phải có thật
    for u in re.findall(r'href="(/(?:mau|cam-nang)/[^"#]*)"', a['than'] + a['nhanh']):
        k = u.strip('/').split('/')
        if len(k) > 1 and k[1] not in ({x['slug'] for x in P} | {x for x, _ in LANDS} if k[0] == 'mau' else {x['slug'] for x in BAI}): sys.exit('Bài %s có link hỏng: %s' % (a['slug'], u))
keep = {p['slug'] for p in P} | {k for k, _ in LANDS}
if os.path.isdir(mdir):
    for d in os.listdir(mdir):
        if os.path.isdir(os.path.join(mdir, d)) and d not in keep: shutil.rmtree(os.path.join(mdir, d))
urls = []
for p in P:
    s = page(p); write('mau/%s/index.html' % p['slug'], s); urls.append(('/mau/%s/' % p['slug'], stamp('/mau/%s/' % p['slug'], s)))
for k, s in LANDS:
    write('mau/%s/index.html' % k, s); urls.append(('/mau/%s/' % k, stamp('/mau/%s/' % k, s)))
s = hub(); write('mau/index.html', s); urls.insert(0, ('/mau/', stamp('/mau/', s)))
urls.insert(0, ('/', stamp('/', idx)))
cdir = os.path.join(ROOT, 'cam-nang')
if os.path.isdir(cdir):
    for d in os.listdir(cdir):
        if os.path.isdir(os.path.join(cdir, d)) and d not in {a['slug'] for a in BAI}: shutil.rmtree(os.path.join(cdir, d))
s = cn_hub(); write('cam-nang/index.html', s); urls.append(('/cam-nang/', stamp('/cam-nang/', s)))
for a in BAI:
    u = '/cam-nang/%s/' % a['slug']; s = cn_page(a); d = stamp(u, s); urls.append((u, d))
    write(u.strip('/') + '/index.html', s.replace('@@NGAYVN@@', ngay_vn(d)).replace('@@NGAY@@', d))
write('404.html', trang_404())
# đủ mẫu cho trang chủ dùng ngay khi mở, trước khi giá mới về (index.html chỉ chép sẵn một phần)
write('data/tat-ca-mau.json', json.dumps([{k: v for k, v in p.items() if k != 'slug'} for p in P], ensure_ascii=False, separators=(',', ':')))
write('bao-gia-doanh-nghiep/index.html', qc_page())
write('bao-gia-si/index.html', qc_page(True))
for k in list(state):
    if k not in dict(urls): del state[k]
json.dump(state, open(STATE, 'w'), ensure_ascii=False, indent=0, sort_keys=True)
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      ''.join('  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (SITE, u, d) for u, d in urls) + '</urlset>\n')
print('Đã tạo %d trang mẫu + %d bài cẩm nang + trang tổng + sitemap (%d URL). Nguồn: %s' % (len(P), len(BAI), len(urls), 'trực tiếp' if live else 'dự phòng'))
