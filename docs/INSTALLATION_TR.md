# Kurulum Rehberi

> English: [INSTALLATION_EN.md](INSTALLATION_EN.md)

## 1. Gereksinimler

| Öğe | Gereksinim |
|---|---|
| İşletim sistemi | Windows 10 / 11, 64-bit |
| Python | 3.9 veya üstü, **64-bit** (test edilen: 3.11.x ve 3.14.x) |
| Disk | `.venv` için ~300 MB |
| Ağ | `pypi.org` (kurulum) ve `www.aygaz.com.tr` (çalışma) erişimi |

> 32-bit Python **desteklenmez**: PyQtWebEngine'in 32-bit Windows paketi yoktur. `setup.bat` 32-bit kurulumları otomatik olarak atlar.

## 2. Python kurulumu

1. 64-bit yükleyiciyi <https://www.python.org/downloads/windows/> adresinden indirin.
2. Yükleyicide **"Add python.exe to PATH"** seçeneğini işaretleyip **Install Now**'a tıklayın.
3. PowerShell'de kontrol edin:
   ```powershell
   py -0p
   ```
   En az bir satır 3.9+ olmalı ve `-32` ile bitmemelidir.

## 3. Kodu indirme

**ZIP:** Depo sayfasında **Code → Download ZIP**'e tıklayın ve örneğin `C:\Apps\lpg-price-tracker` klasörüne çıkarın.

**Git:**
```powershell
git clone https://github.com/lsxxi/desktop-lpg-price-tracker.git
cd desktop-lpg-price-tracker
```

## 4a. Otomatik kurulum (önerilen)

**`setup.bat`** dosyasına çift tıklayın veya çalıştırın:

```powershell
.\setup.bat
```

Yaptıkları:
1. 64-bit Python 3.9+ bulur (`py -3.14` … `py -3.9`, sonra `python` dener),
2. `.venv` içinde sanal ortam oluşturur,
3. `requirements.txt` içindeki `PyQt5`, `PyQtWebEngine` ve `requests` paketlerini kurar,
4. paketlerin yüklenebildiğini doğrular.

`setup.bat` istenildiği zaman tekrar çalıştırılabilir; mevcut `.venv` kullanılır.

## 4b. Elle kurulum

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 5. Başlatma

| Yöntem | Açıklama |
|---|---|
| `run.bat` | Önerilen. `.venv` kullanır, konsol penceresi açmaz. İlk kullanımda `setup.bat` çalıştırır. |
| `.\.venv\Scripts\python.exe main.py` | Konsol çıktısıyla (hata ayıklama için). |
| `Aygaz_Baslat.bat` | Orijinal başlatıcı. **Sistem** Python'unu kullanır, eksik paketleri ona kurar. |

## 6. İsteğe bağlı: Windows ile başlatma

Uygulamada otomatik başlatma yoktur. Elle eklemek için:
1. `Win + R` → `shell:startup` yazıp Enter'a basın.
2. Sağ tık → **Yeni → Kısayol**, hedef: `run.bat` dosyasının tam yolu.

## 7. Güncelleme

Program dosyalarını yeni sürümle değiştirin (veya `git pull`) ve `setup.bat`'ı tekrar çalıştırın.
`aygaz_config.json` ve `aygaz_price_history.json` dosyalarınız korunur.

## 8. Kaldırma

Tepsi menüsünden **Çıkış** ile uygulamayı kapatın ve klasörü silin. Uygulama kendi klasörü dışına dosya yazmaz ve kayıt defterine (registry) giriş eklemez.
