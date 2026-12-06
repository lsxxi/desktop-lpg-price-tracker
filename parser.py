#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ürün Verisi Çekme - JavaScript Kodu (AYGAZ)
replaceAll yerine split/join kullanılıyor (eski tarayıcı uyumluluğu için)
"""

import json

# ══════════════════════════════════════════════════════════════════════════════
# POLYFILL - Eski JS engine uyumluluğu için gerekli fonksiyonlar
# Bu polyfill sayfa yüklenmeden ÖNCE enjekte edilmeli!
# ══════════════════════════════════════════════════════════════════════════════

POLYFILL_JS = """
(function() {
    // String.prototype.replaceAll polyfill
    if (!String.prototype.replaceAll) {
        String.prototype.replaceAll = function(search, replacement) {
            var target = this;
            if (search instanceof RegExp) {
                if (!search.global) {
                    throw new TypeError('replaceAll must be called with a global RegExp');
                }
                return target.replace(search, replacement);
            }
            return target.split(search).join(replacement);
        };
    }
    
    // Array.prototype.at polyfill
    if (!Array.prototype.at) {
        Array.prototype.at = function(index) {
            index = Math.trunc(index) || 0;
            if (index < 0) index += this.length;
            if (index < 0 || index >= this.length) return undefined;
            return this[index];
        };
    }
    
    // String.prototype.at polyfill
    if (!String.prototype.at) {
        String.prototype.at = function(index) {
            index = Math.trunc(index) || 0;
            if (index < 0) index += this.length;
            if (index < 0 || index >= this.length) return undefined;
            return this.charAt(index);
        };
    }
    
    // Object.hasOwn polyfill
    if (!Object.hasOwn) {
        Object.hasOwn = function(obj, prop) {
            return Object.prototype.hasOwnProperty.call(obj, prop);
        };
    }
    
    // Array.prototype.flatMap polyfill
    if (!Array.prototype.flatMap) {
        Array.prototype.flatMap = function(callback, thisArg) {
            return this.map(callback, thisArg).flat();
        };
    }
    
    // Array.prototype.flat polyfill
    if (!Array.prototype.flat) {
        Array.prototype.flat = function(depth) {
            depth = depth === undefined ? 1 : Math.floor(depth);
            if (depth < 1) return Array.prototype.slice.call(this);
            return (function flat(arr, depth) {
                var result = [];
                arr.forEach(function(item) {
                    if (Array.isArray(item) && depth > 0) {
                        result = result.concat(flat(item, depth - 1));
                    } else {
                        result.push(item);
                    }
                });
                return result;
            })(this, depth);
        };
    }
    
    // globalThis polyfill
    if (typeof globalThis === 'undefined') {
        if (typeof window !== 'undefined') {
            window.globalThis = window;
        }
    }
    
    // Promise.allSettled polyfill
    if (!Promise.allSettled) {
        Promise.allSettled = function(promises) {
            return Promise.all(promises.map(function(p) {
                return Promise.resolve(p).then(
                    function(value) { return { status: 'fulfilled', value: value }; },
                    function(reason) { return { status: 'rejected', reason: reason }; }
                );
            }));
        };
    }
    
    // String.prototype.matchAll polyfill (basit versiyon)
    if (!String.prototype.matchAll) {
        String.prototype.matchAll = function(regexp) {
            var flags = regexp.flags;
            if (flags.indexOf('g') === -1) {
                throw new TypeError('matchAll must be called with a global RegExp');
            }
            var result = [];
            var match;
            var re = new RegExp(regexp.source, flags);
            while ((match = re.exec(this)) !== null) {
                result.push(match);
            }
            return result[Symbol.iterator] ? result[Symbol.iterator]() : result;
        };
    }
    
    console.log('[Polyfill] ES2021+ polyfills injected successfully');
})();
"""

# ══════════════════════════════════════════════════════════════════════════════
# KONUM SEÇİMİ JavaScript KODLARI
# ──────────────────────────────────────────────────────────────────────────────
# Aygaz sitesi artık klasik <select> değil, react-select bileşeni kullanıyor:
#   .location-selector              -> başlıktaki "Konum" butonu
#   .dropdown.location form         -> açılan konum formu
#   .select__control (0: İL, 1: İLÇE), .select__option, button[type=submit] (KAYDET)
# Menüler asenkron render edildiğinden bu kodlar async fonksiyon gövdesidir ve
# webtasks.run_async_js() ile çalıştırılır. Değer olarak il/ilçe ADI kullanılır.
# ══════════════════════════════════════════════════════════════════════════════

_LOCATION_HELPERS_JS = """
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const waitFor = async (fn, timeout) => {
    const t0 = Date.now();
    timeout = timeout || 8000;
    while (Date.now() - t0 < timeout) {
        const v = fn();
        if (v) return v;
        await sleep(150);
    }
    return null;
};
const norm = (s) => (s || '').toLocaleLowerCase('tr-TR').replace(/\\s+/g, ' ').trim();

const getForm = () => {
    const f = document.querySelector('.dropdown.location form');
    if (f) return f;
    const hidden = document.querySelector('input[name="ProvinceID"]');
    return hidden ? hidden.closest('form') : null;
};

const openForm = async () => {
    let form = getForm();
    if (form) return form;
    const btn = document.querySelector('.location-selector .inner') ||
                document.querySelector('.location-selector') ||
                document.querySelector('[class*="location-selector"]');
    if (!btn) throw new Error('Konum seçici bulunamadı (site yapısı değişmiş olabilir)');
    btn.click();
    form = await waitFor(getForm, 8000);
    if (!form) throw new Error('Konum formu açılamadı');
    return form;
};

const getContainer = (form, idx) => {
    const ctls = form.querySelectorAll('.select__control');
    if (ctls.length <= idx) return null;
    return ctls[idx].closest('.select-container') || ctls[idx].parentElement;
};

const openMenu = async (form, idx, timeout) => {
    const label = idx === 0 ? 'İl' : 'İlçe';
    const container = await waitFor(() => getContainer(form, idx), timeout || 8000);
    if (!container) throw new Error(label + ' seçim kutusu bulunamadı');
    const getOpts = () => {
        const o = container.querySelectorAll('.select__option');
        return o.length ? Array.from(o) : null;
    };
    let opts = getOpts();
    if (opts) return opts;
    // Menü, giriş kutusuna odaklanıp ArrowDown gönderilerek açılır (programatik
    // mousedown, form JS ile açıldığında react-select'te güvenilir çalışmıyor).
    // İlçe listesi il seçiminden sonra sunucudan geldiği için birkaç kez denenir.
    for (let attempt = 0; attempt < 5; attempt++) {
        const input = container.querySelector('input.select__input');
        if (input) {
            input.focus();
            input.dispatchEvent(new KeyboardEvent('keydown', {key: 'ArrowDown', code: 'ArrowDown', keyCode: 40, which: 40, bubbles: true, cancelable: true}));
            opts = await waitFor(getOpts, 2000);
            if (opts) return opts;
        }
        const ctl = container.querySelector('.select__control');
        if (ctl) {
            ctl.dispatchEvent(new MouseEvent('mousedown', {bubbles: true, cancelable: true, button: 0}));
            opts = await waitFor(getOpts, 1500);
            if (opts) return opts;
        }
        closeMenu(form);
        await sleep(500);
    }
    throw new Error(label + ' listesi yüklenemedi');
};

const closeMenu = (form) => {
    const inputs = form.querySelectorAll('input.select__input');
    for (let i = 0; i < inputs.length; i++) {
        inputs[i].dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true}));
        inputs[i].blur();
    }
};

const selectedText = (form, idx) => {
    const c = getContainer(form, idx);
    const v = c ? c.querySelector('.select__single-value') : null;
    return v ? v.textContent.trim() : '';
};

const pickOption = async (form, idx, name) => {
    if (norm(selectedText(form, idx)) === norm(name)) return true;
    const opts = await openMenu(form, idx, 10000);
    const target = opts.find((o) => norm(o.textContent) === norm(name));
    if (!target) {
        closeMenu(form);
        throw new Error((idx === 0 ? 'İl' : 'İlçe') + ' bulunamadı: ' + name);
    }
    target.click();
    const ok = await waitFor(() => norm(selectedText(form, idx)) === norm(name), 5000);
    if (!ok) throw new Error((idx === 0 ? 'İl' : 'İlçe') + ' seçilemedi: ' + name);
    return true;
};

const listOptions = async (form, idx) => {
    const opts = await openMenu(form, idx, 10000);
    const items = opts.map((o) => o.textContent.trim()).filter((t) => t);
    closeMenu(form);
    return items.map((t) => ({val: t, txt: t}));
};
"""

# Başlıktaki mevcut konum metni (senkron) - ör. "Konum Ankara Çankaya"
GET_CURRENT_LOCATION_JS = """
(function() {
    var el = document.querySelector('.location-selector .text') ||
             document.querySelector('.location-selector');
    return el ? el.textContent.replace(/\\s+/g, ' ').trim() : '';
})();
"""

LOAD_CITIES_JS = _LOCATION_HELPERS_JS + """
const form = await openForm();
const cities = await listOptions(form, 0);
if (!cities.length) return {success: false, error: 'İl listesi boş'};
return {success: true, cities: cities};
"""

LOAD_DISTRICTS_JS = _LOCATION_HELPERS_JS + """
const form = await openForm();
const districts = await listOptions(form, 1);
if (!districts.length) return {success: false, error: 'İlçe listesi boş'};
return {success: true, districts: districts};
"""


def get_select_city_js(city_name):
    """İli seçer (async gövde). city_name: il adı, ör. 'Ankara'"""
    city = json.dumps(str(city_name), ensure_ascii=False)
    return _LOCATION_HELPERS_JS + f"""
const form = await openForm();
await pickOption(form, 0, {city});
return {{success: true}};
"""


def get_select_district_and_save_js(district_name, city_name=None):
    """(İsteğe bağlı ili,) ilçeyi seçer ve KAYDET'e basar (async gövde)."""
    district = json.dumps(str(district_name), ensure_ascii=False)
    city = json.dumps(str(city_name), ensure_ascii=False) if city_name else 'null'
    return _LOCATION_HELPERS_JS + f"""
const form = await openForm();
const city = {city};
if (city) await pickOption(form, 0, city);
await pickOption(form, 1, {district});
await sleep(300);
let saveBtn = form.querySelector('button[type="submit"]');
if (!saveBtn) {{
    const btns = form.querySelectorAll('button');
    for (let i = 0; i < btns.length; i++) {{
        if (norm(btns[i].textContent).indexOf('kaydet') !== -1) {{ saveBtn = btns[i]; break; }}
    }}
}}
if (!saveBtn) throw new Error('Kaydet butonu bulunamadı');
saveBtn.click();
await sleep(1500);
return {{success: true}};
"""


# ══════════════════════════════════════════════════════════════════════════════
# AYGAZ ÜRÜN ÇEKME JavaScript KODU
# ══════════════════════════════════════════════════════════════════════════════

EXTRACT_PRODUCTS_JS = """
(() => {
    try {
        const products = [];
        const baseUrl = 'https://www.aygaz.com.tr';

        // 1090.5 -> "1.090,50 TL" (Türk formatı)
        const formatPrice = (num) => {
            const parts = num.toFixed(2).split('.');
            const intPart = parts[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.');
            return intPart + ',' + parts[1] + ' TL';
        };

        const pidOf = (href) => {
            const m = href ? href.match(/-pid-(\\d+)/) : null;
            return m ? m[1] : '';
        };

        const absUrl = (u) => {
            if (!u) return '';
            if (u.indexOf('http') === 0) return u;
            if (u.indexOf('//') === 0) return 'https:' + u;
            return baseUrl + (u.charAt(0) === '/' ? '' : '/') + u;
        };

        // Ürün kartını bul: linkten yukarı çıkarken yalnızca AYNI ürüne (pid) ait
        // linkleri içeren en geniş kapsayıcı. Böylece fiyat aramasında komşu
        // ürünlerin / tüm ızgaranın fiyatları karışmaz.
        const findCard = (el, pid) => {
            let card = el;
            let cur = el.parentElement;
            for (let i = 0; i < 10 && cur && cur !== document.body; i++) {
                const links = cur.querySelectorAll('a[href*="-pid-"]');
                let samePid = true;
                for (let j = 0; j < links.length; j++) {
                    if (pidOf(links[j].getAttribute('href')) !== pid) { samePid = false; break; }
                }
                if (!samePid) break;
                card = cur;
                cur = cur.parentElement;
            }
            return card;
        };

        // Fiyat pattern: "79,90 TL", "1.090 TL", "51.590 TL", "1090 TL", "₺1.090,00"
        // (\\d+ alternatifi, noktasız 4+ haneli fiyatların "090 TL" diye kesilmesini
        //  önler; (?<![\\d.,]) sayının ortasından başlamayı engeller)
        const priceRegex = /(?:(?<![\\d.,])(\\d{1,3}(?:\\.\\d{3})+|\\d+)(?:,(\\d{1,2}))?\\s*(?:TL|₺))|(?:₺\\s*(\\d{1,3}(?:\\.\\d{3})+|\\d+)(?:,(\\d{1,2}))?)/g;

        const extractPrices = (text) => {
            const prices = [];
            let m;
            priceRegex.lastIndex = 0;
            while ((m = priceRegex.exec(text)) !== null) {
                const intPart = (m[1] || m[3] || '').split('.').join('');
                const decPart = m[2] || m[4] || '0';
                const num = parseFloat(intPart + '.' + decPart);
                if (num > 0) prices.push(num);
            }
            return prices;
        };

        // Linkleri ürün ID'sine göre grupla (her üründe genelde resim + başlık linki var)
        const groups = new Map();
        const allLinks = document.querySelectorAll('a[href*="/urunler/"][href*="-pid-"]');
        for (let i = 0; i < allLinks.length; i++) {
            const href = allLinks[i].getAttribute('href');
            const pid = pidOf(href);
            if (!pid) continue;
            if (!groups.has(pid)) groups.set(pid, {href: href, links: []});
            groups.get(pid).links.push(allLinks[i]);
        }

        groups.forEach((group, pid) => {
            try {
                // Ad: öncelik resimsiz (başlık) linkin metni, yoksa resim alt metni
                let name = '';
                let img = null;
                for (let i = 0; i < group.links.length; i++) {
                    const link = group.links[i];
                    const linkImg = link.querySelector('img');
                    if (linkImg) {
                        if (!img) img = linkImg;
                    } else if (!name && link.textContent && link.textContent.trim()) {
                        name = link.textContent.trim().replace(/\\s+/g, ' ');
                    }
                }
                if (!name && img && img.alt) name = img.alt.trim();
                if (!name) return;

                // Resim URL (lazy-load'da src boş/placeholder (data:) olabilir)
                let imgSrc = '';
                if (img) {
                    const dataSrc = img.getAttribute('data-src') || '';
                    imgSrc = (img.src && img.src.indexOf('data:') !== 0) ? img.src : dataSrc;
                    imgSrc = absUrl(imgSrc);
                }

                const card = findCard(group.links[0], pid);
                const cardText = card.textContent || '';

                let price = '';
                let oldPrice = '';

                // 1) Sitenin kendi fiyat elemanları (en güvenilir):
                //    .product-card__price > [class*="price-new"] / [class*="price-old"]
                const newEl = card.querySelector('[class*="price-new"]');
                const oldEl = card.querySelector('[class*="price-old"]');
                const newPrices = newEl ? extractPrices(newEl.textContent || '') : [];
                if (newPrices.length) {
                    price = formatPrice(newPrices[0]);
                    const oldPrices = oldEl ? extractPrices(oldEl.textContent || '') : [];
                    if (oldPrices.length && oldPrices[0] > newPrices[0]) {
                        oldPrice = formatPrice(oldPrices[0]);
                    }
                } else {
                    // 2) Yedek: kart metninden, indirim rozetleri ("345 TL" gibi) hariç
                    const clone = card.cloneNode(true);
                    const badges = clone.querySelectorAll('[class*="badge"]');
                    for (let i = 0; i < badges.length; i++) badges[i].remove();
                    const prices = extractPrices(clone.textContent || '');
                    if (prices.length >= 2) {
                        const minPrice = Math.min.apply(null, prices);
                        const maxPrice = Math.max.apply(null, prices);
                        price = formatPrice(minPrice);
                        if (minPrice !== maxPrice) oldPrice = formatPrice(maxPrice);
                    } else if (prices.length === 1) {
                        price = formatPrice(prices[0]);
                    }
                }

                // Badge (ör. "345 TL indirim", "Ücretsiz Kargo")
                const badgeTexts = [];
                const badgeEls = card.querySelectorAll('[class*="badge-item"][title]');
                for (let i = 0; i < badgeEls.length; i++) {
                    const t = (badgeEls[i].getAttribute('title') || '').trim();
                    if (!t) continue;
                    const src = (badgeEls[i].innerHTML || '').toLowerCase();
                    badgeTexts.push(src.indexOf('indirim') !== -1 && t.indexOf('indirim') === -1 ? t + ' indirim' : t);
                }
                if (cardText.indexOf('Ücretsiz Kargo') !== -1) badgeTexts.push('Ücretsiz Kargo');
                if (cardText.indexOf('Ücretsiz Montaj') !== -1) badgeTexts.push('Ücretsiz Montaj');
                const badge = badgeTexts.filter((t, i) => badgeTexts.indexOf(t) === i).join(', ');

                products.push({
                    id: pid,
                    name: name,
                    campaign_price: price,
                    normal_price: oldPrice,
                    image: imgSrc,
                    badge: badge,
                    link: absUrl(group.href),
                    // "Fiyat Göster" butonlu ürünlerde (konum seçilmemiş tüpler) fiyat yoktur
                    has_price: price !== ''
                });
            } catch (e) {
                console.log('Ürün parse hatası:', e);
            }
        });

        let withPrice = 0;
        for (let i = 0; i < products.length; i++) {
            if (products[i].has_price) withPrice++;
        }

        return {
            success: products.length > 0,
            products: products,
            count: products.length,
            with_price: withPrice,
            timestamp: new Date().toISOString()
        };

    } catch (e) {
        return {success: false, error: e.message};
    }
})();
"""

# ══════════════════════════════════════════════════════════════════════════════
# SAYFA SCROLL JavaScript KODU (Lazy loading için)
# ══════════════════════════════════════════════════════════════════════════════

SCROLL_PAGE_JS = """
(function() {
    var totalHeight = 0;
    var distance = 500;
    var scrollDelay = 200;
    var maxTime = 10000;
    var startTime = Date.now();
    
    function scrollStep() {
        window.scrollBy(0, distance);
        totalHeight += distance;
        
        if (totalHeight >= document.body.scrollHeight - window.innerHeight || Date.now() - startTime > maxTime) {
            window.scrollTo(0, 0);
            return;
        }
        
        setTimeout(scrollStep, scrollDelay);
    }
    
    scrollStep();
    return {success: true};
})();
"""
