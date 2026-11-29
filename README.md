<div align="center">

# Radiscale Pro

**Universal Video Enhancement & Upscaling**

Android • Windows | Offline FFmpeg Engine | Neon Dashboard

[**Güncel sürümü indir — Android APK & Windows EXE**](https://github.com/radmela5461/Radiscale-Pro-/releases)

[Android kaynak kodu](https://github.com/radmela5461/Radiscale-Pro-/tree/main/app) · [Windows kaynak kodu](https://github.com/radmela5461/Radiscale-Pro-/tree/desktop/desktop) · [Derleme ve testler](https://github.com/radmela5461/Radiscale-Pro-/actions)

**Geliştirme aşaması:** Pre-release / özel test sürümü

</div>

---

## 1. Radiscale Pro nedir?

Radiscale Pro, Android telefonlarda ve Windows bilgisayarlarda videoların çözünürlüğünü, hedef kare hızını, görüntü karakterini ve ses kalitesini ayarlamak için geliştirilen, FFmpeg tabanlı bir video işleme uygulamasıdır.

Projenin amacı, komut satırı üzerinden yapılan video dönüştürme işlemlerini teknik bilgi gerektirmeyen, anlaşılır bir grafik arayüze taşımaktır. Kullanıcı kaynak videoyu seçer, istediği çıktı ayarlarını belirler ve işlem sonucunda ayrı bir MP4 dosyası elde eder. Kaynak video değiştirilmez.

İşleme cihazın kendi CPU'sunda gerçekleştirilir; video dosyalarının bir bulut sunucusuna gönderilmesi gerekmez. FFmpeg ve FFprobe dağıtım paketlerinin içinde bulunur. Android tarafında Termux, Windows tarafında ayrıca Python veya FFmpeg kurulumu gerekmez.

> Radiscale Pro günümüzde geleneksel Lanczos ölçekleme, hareket interpolasyonu ve FFmpeg filtreleri kullanır. Yapay zekâ tabanlı süper çözünürlük veya kayıp detayları gerçek biçimde geri getirme özelliği henüz uygulanmamıştır.

## 2. İndirme ve platform desteği

Tüm dağıtımlar için tek [güncel Releases sayfası](https://github.com/radmela5461/Radiscale-Pro-/releases) kullanılır. Android ve Windows bağımsız sürüm numaralarıyla aynı yayında bulunur.

| Platform | Son doğrulanan sürüm* | Hedef sistem | Dosya türü |
| --- | --- | --- | --- |
| Android Universal Edition | v0.7.2 (versionCode 10) | Android 8.0+; ARM64 / x86_64 | APK |
| Windows Desktop Edition | v0.1.0 | Windows 10/11, x64 | Taşınabilir EXE |

*29 Kasım 2026 itibarıyla doğrulanan sürümler. Sonraki güncellemelerde gerçek sürüm numarası ve dosya adı için Releases sayfasına bakınız.*

- [**Android ve Windows için indirme merkezi**](https://github.com/radmela5461/Radiscale-Pro-/releases)
- Depo özeldir; dosyaları indirmek için yetkili GitHub hesabıyla giriş gerekebilir.
- Android APK debug imzalıdır. Windows EXE üretim sertifikasıyla imzalanmamıştır.
- GitHub'ın otomatik oluşturduğu Source code ZIP ve TAR.GZ dosyaları kurulabilir uygulamalar değildir.
- 32 bit Android, Windows ARM64, Linux ve macOS bu dağıtımda desteklenmez.

## 3. Özellik karşılaştırması

| Özellik | Android | Windows |
| --- | --- | --- |
| FFmpeg / FFprobe ile yerel işleme | Var | Var |
| Birden fazla video seçme | Var | Var |
| 720p, 1080p, 2K, 4K, 8K hedefleri | Var | Var |
| 60, 90, 120 FPS hedefleri | Var | Var |
| 15–1000 Mbps hedef video bitrate | Var | Var |
| Yatay/dikey video ve görüntü oranını koruma | Var | Var |
| Lanczos ölçekleme | Var | Var |
| Hareket interpolasyonu / kare tekrarı | Var | Var |
| H.264 / H.265 yazılımsal kodlama | Var | Var |
| SDR Orijinal / OLED / AMOLED renk profilleri | Var | Var |
| Keskinleştirme | Var | Var |
| Ses gürültüsü azaltma ve normalizasyon | Var | Var |
| AAC 192 / 256 / 320 kbps veya kaynak sesi kopyalama | Var | Var |
| HDR10 SDR → PQ dönüştürme | Deneysel, motor desteğine bağlı | Yok |
| HDR10+, HLG, kaynak HDR koruma | Yok | Yok |
| İşlem ilerlemesi ve iptal | Var | Var |
| Video önizlemesi | Var | Henüz yok |
| İşlemci ailesine göre otomatik profil | Var | CPU sayısına göre profil |
| Kalıcı çıktı seçimi ayarları | Var | Henüz yok |
| 10 dilde temel arayüz | Var | Türkçe |
| Donanımsal GPU kodlama / AI upscale | Henüz yok | Henüz yok |

Buradaki özellikler mevcut kaynak kodun kapsamını belirtir. Her video biçimi, cihaz, filtre kombinasyonu veya yüksek çözünürlük ayarında başarı garantisi değildir.

## 4. Çözünürlük ve görüntü oranı

| Profil | 16:9 yatay hedef | 9:16 dikey hedef |
| --- | --- | --- |
| 720P (HD) | 1280 × 720 | 720 × 1280 |
| 1080P (Full HD) | 1920 × 1080 | 1080 × 1920 |
| 2K (QHD) | 2560 × 1440 | 1440 × 2560 |
| 4K (UHD) | 3840 × 2160 | 2160 × 3840 |
| 8K (UHD) | 7680 × 4320 | 4320 × 7680 |

2K adı bu projede 2560 × 1440 QHD profilini ifade eder. 1:1, 4:3, 21:9 ve diğer görüntü oranlarında tam hedef genişlik ve yükseklik yerine seçili sınırların içine sığan, orijinal görüntü oranına uygun çift sayılı boyutlar hesaplanır.

FFmpeg'in ekran görüntü oranı (DAR) ve otomatik yönlendirmesi dikkate alınır. Lanczos yeniden örnekleme uygulanır; piksel oranı 1:1 olarak düzenlenir. Varsayılan olarak görüntüyü hedef en-boy oranına zorlamak için kırpma, esnetme veya siyah bant ekleme kullanılmaz.

Düşük çözünürlüklü bir videonun 4K/8K olarak kaydedilmesi, kameranın başlangıçta yakalamadığı ayrıntıların gerçekten geri kazanıldığı anlamına gelmez.

## 5. FPS ve hareket interpolasyonu

- **60 FPS:** Daha akıcı izleme için başlangıç hedefi.
- **90 FPS:** Daha yüksek kare hızı isteyen kullanıcılar için seçenek.
- **120 FPS:** Yüksek yenileme hızlı ekranlar için ağır işlem gerektiren hedef.
- Hareket interpolasyonu açıkken FFmpeg `minterpolate` filtresi ara kareler hesaplar.
- Kapalıyken `fps` filtresi gerektiğinde kare tekrarı veya kare düşürme uygular.
- Ara kare üretimi hızlı hareket, sahne geçişi ve karmaşık dokularda görüntü bozulmalarına neden olabilir.

Hedef FPS, cihazın videoyu gerçek zamanlı olarak işlediği hız değildir. Örneğin 120 FPS çıktı seçmek, kodlamanın saniyede 120 kare hızında çalışacağı anlamına gelmez.

## 6. Video bitrate ve codec

Video bitrate 15–1000 Mbps arasında seçilebilir. Bu değer FFmpeg kodlayıcısına verilen **hedef** bitrate'tir; gerçek ortalama bitrate içerik, codec ve kodlayıcı ayarlarına göre farklı olabilir.

| Codec | Motor | Kullanım |
| --- | --- | --- |
| H.264 / AVC | libx264 | Yaygın oynatma uyumluluğu |
| H.265 / HEVC | libx265 | Daha verimli sıkıştırma hedefi; daha ağır işlem olabilir |

Her iki platformda mevcut kodlama CPU tabanlıdır. Yüksek bitrate tek başına görüntü kalitesini garanti etmez. Çözünürlük, kaynak kalitesi, hareket, kodlayıcı ve bitrate birlikte değerlendirilmelidir.

Örnek başlangıç ayarları (zorunlu değerler değildir):

| Kullanım | Çözünürlük | FPS | Hedef bitrate |
| --- | --- | --- | --- |
| Hızlı deneme | 720P | 60 | 15 Mbps |
| Günlük video | 1080P | 60 | 15–30 Mbps |
| Yüksek çözünürlük | 4K | 60 | 50–100 Mbps |
| Ağır kalite denemesi | 4K / 8K | 90 / 120 | Cihaz ve depolamaya göre |

## 7. Görüntü ve renk işleme

| Profil | İşlev |
| --- | --- |
| Orijinal | Ek kontrast ve doygunluk filtresi uygulamaz |
| OLED | Kontrast 1.05, doygunluk 1.08 |
| AMOLED | Kontrast 1.10, doygunluk 1.15 |
| Keskinleştirme | FFmpeg unsharp ile görüntü kenarlarını belirginleştirir |

OLED ve AMOLED renk profilleri SDR video görüntüsüne uygulanan yazılımsal ayarlardır. Fiziksel ekran panelinin renk uzayını veya parlaklık kapasitesini değiştirmez. Uygulama teması ile çıktı video renk profili birbirinden bağımsızdır.

### HDR desteği

Android'de HDR10 deneysel bir SDR BT.709 → BT.2020/PQ dönüşümüdür. Uyumlu zscale filtresi ve HEVC motoru gerekir. Çıktı 10 bit olarak kodlanır. Bu dönüşüm doğal HDR kaynak görüntüsündeki dinamik aralığı yeniden oluşturmaz.

HDR10+ dinamik metadata, HLG ve mevcut HDR videoların güvenilir korunması henüz desteklenmemektedir. Android desteklenmeyen HDR kaynaklarını reddeder; Windows mevcut sürümde SDR işleme ile sınırlıdır.

## 8. Ses işleme

Ses için AAC 192, 256 veya 320 kbps hedef bitrate seçilebilir. Orijinal/copy seçeneği ses akışını yeniden kodlamadan aktarmayı amaçlar; MP4 ile uyumsuz kaynak ses codec'lerinde hata oluşabilir.

Ses iyileştirme etkinse aşağıdaki filtreler kullanılır:

| Filtre | İşlev |
| --- | --- |
| afftdn | Frekans tabanlı gürültü azaltma |
| loudnorm | Ses yüksekliği normalizasyonu (I=-16, TP=-1.5, LRA=11) |
| alimiter | Ses tepe seviyelerini sınırlandırma |

Ses filtreleri ile orijinal ses kopyalama aynı anda kullanılamaz. Ses iyileştirme için AAC seçilmelidir. Yapay zekâ ile konuşma ayrıştırma, surround üretimi veya kayıp ses detaylarının geri kazanımı mevcut değildir.

## 9. Android cihaz profilleri

Android Universal Edition tek bir telefon markası veya modele bağlı değildir. Uygulama SoC üreticisi/modeli, Android donanım tanımlayıcıları, işlemci mimarisi, kullanılabilir CPU çekirdeği sayısı ve toplam RAM bilgilerini değerlendirir.

| Aileler | Algılama kapsamı |
| --- | --- |
| Qualcomm | Snapdragon ve ilgili donanım tanımlayıcıları |
| MediaTek | Dimensity, Helio, MT serisi |
| Samsung | Exynos |
| Google | Tensor |
| HiSilicon | Kirin |
| UNISOC | Spreadtrum, UNISOC |
| Xiaomi | XRING |
| NVIDIA | Tegra |
| Intel / AMD | x86 tabanlı cihazlar |
| Diğer | Rockchip, Allwinner, Amlogic, Broadcom, Marvell, Leadcore, Texas Instruments |
| Generic / unknown | Tanınmayan cihazlar için genel profil |

Algılama, cihazın bildirdiği kimliklere bağlıdır. Aile bazlı iş parçacığı sınırları ölçülmüş donanım benchmark'ı değil, yazılımsal başlangıç kurallarıdır. MediaCodec AVC/HEVC bilgileri ekranda gösterilir ancak mevcut motor bu donanımsal kodlayıcıları kullanmaz.

### Performans modları

| Mod | Amaç |
| --- | --- |
| Otomatik | Mevcut cihaz verilerine göre genel ayar |
| Ekonomik | Daha düşük iş parçacığı sınırı |
| Dengeli | İş yükü ve kalite arasında denge |
| Turbo | Daha hızlı preset ve daha yüksek iş parçacığı bütçesi hedefi |
| Kalite | Daha yavaş fast preset ile sıkıştırma verimliliği hedefi |

Windows sürümü işlemci çekirdeği sayısına göre 1–16 arası iş parçacığı sınırı kullanır; Ekonomik modda en fazla 2, Dengeli modda en fazla 6. Windows'ta ayrı NVIDIA/AMD/Intel GPU kodlama profilleri henüz yoktur.

Android'de düşük RAM sınıfındaki cihazlarda veya toplam RAM 4096 MiB altındaysa 8K işlemi engellenir. Bu sınırın üzerindeki cihazlarda bile 8K işleme başarısı garanti değildir.

## 10. Engine Manager ve çevrimdışı çalışma

### Android

- FFmpegKit full GPL 8.1.7 bağımlılığı APK içinde paketlenir.
- FFmpeg ve FFprobe her açılışta çalıştırılarak kontrol edilir.
- Kurulum/sistem kimliği değiştiğinde veya manuel yeniden kontrolde küçük bir MP4 kodlama ve FFprobe testi yapılır.
- Hareket interpolasyonu, keskinleştirme, renk, ses, HEVC ve HDR filtreleri ayrı ayrı sınanır.
- Desteklenmeyen isteğe bağlı özellikler kullanıldığında ilgili hata gösterilir.
- Motor hazırsa internetten yeniden motor indirilmez.
- Motor çalışmıyorsa desteklenen mimarilerde bir defaya mahsus güncel resmi yayın sayfası açılır.
- Manuel motor onarımı ve yeniden kontrol seçenekleri vardır.

Rootlu telefonlarda da uygulamanın kendi motoru kullanılır. Root yetkisi istenmez, sistem dosyaları değiştirilmez ve rastgele sistem FFmpeg dosyaları yüklenmez. Otomatik sessiz APK veya native kütüphane kurulumu yoktur. Onarım için GitHub erişimi ve Android kurulum onayı gerekebilir.

### Windows

Windows paketinin içine FFmpeg ve FFprobe çalıştırılabilir dosyaları dahil edilir. Başlangıçta her ikisinin sürüm komutu sınanır. Taşınabilir EXE çalışırken paketlenmiş motor öncelikli kullanılır; kaynak koddan çalıştırıldığında yerel bin klasörü veya PATH kullanılabilir.

## 11. Arayüz, temalar ve dil desteği

Android Neon Dashboard; koyu AMOLED/OLED paneller, turkuaz vurgular, Radiscale vektör logosu, kaynak video önizlemesi, seçili FPS/bitrate ve gerçek işlem ilerleme göstergeleri, hızlı seçim butonları ve kaydırma çubuğuyla tasarlanmıştır.

Android temaları: AMOLED Black, OLED Dark, Açık ve Sistem. Temel arayüz dilleri: Türkçe, İngilizce, Japonca, Basitleştirilmiş Çince, Korece, Rusça, Almanca, Arapça, Fransızca ve İtalyanca. Teknik hata günlüklerinin tamamı çevrilmiş değildir.

Windows Desktop Edition iki sütunlu koyu neon kontrol paneli, dosya listesi, işlem göstergesi, ayar menüleri, ses/görüntü filtreleri ve çıktı klasörü seçimi içerir. Mevcut masaüstü arayüz dili Türkçedir.

## 12. Kurulum ve kullanım

### Android

1. [Güncel yayın](https://github.com/radmela5461/Radiscale-Pro-/releases) sayfasından APK dosyasını indir.
2. Android'in kurulum onay ekranından kurulumu tamamla. Yalnızca güvendiğin kaynaktan gelen APK'yı yükle.
3. İlk açılışta istenen video erişim iznini değerlendir. İzin verilmezse sistem dosya seçicisiyle tekil dosya erişimi hâlâ kullanılabilir.
4. Motor hazır olana kadar bekle.
5. Video seç; çözünürlük, FPS, codec, bitrate ve isteğe bağlı filtreleri belirle.
6. İşlemi başlat. Android ön plan servisi ve bildirim üzerinden ilerleme takip edilir.
7. Tamamlanan MP4 dosyaları dahili depolamadaki `DCIM/radiscale/` klasöründe bulunur.

Android 10 ve sonrası MediaStore, Android 8–9 ise eski depolama izinleri ve medya tarayıcısı kullanır. Yeni Android sürümlerindeki ön plan servis sınırlamaları veya üretici pil yönetimi uzun işlemleri etkileyebilir.

### Windows

1. Aynı [güncel yayın](https://github.com/radmela5461/Radiscale-Pro-/releases) sayfasından win64 EXE dosyasını indir.
2. EXE dosyasını çalıştır. Kurulum sihirbazı veya ayrı Python kurulumu gerekmez.
3. Bir veya birden fazla video seç.
4. Çıktı ayarlarını, performans modunu ve kayıt konumunu belirle.
5. UPSCALE BAŞLAT düğmesini kullan. Gerekirse İptal ile işlemi sonlandır.
6. Varsayılan çıktı klasörü kullanıcı profilindeki `Videos/radiscale` dizinidir; başka klasör seçilebilir.

Windows EXE imzasız test paketi olduğundan SmartScreen uyarısı görülebilir. Kaynağı ve SHA-256 değerini doğrulamadan çalıştırma. Android güncellemelerinde farklı debug sertifikası nedeniyle kurulum reddedilirse önce gerekli uygulama verilerini yedekle; mevcut uygulamayı kaldırmak ayarlarını silebilir.

## 13. İşleme mimarisi ve veri gizliliği

```mermaid
flowchart TD
    A[Kaynak video seçimi] --> B[Motor ve ayar kontrolü]
    B --> C[FFprobe ve kaynak analizi]
    C --> D[FPS ve Lanczos ölçekleme]
    D --> E[İsteğe bağlı görüntü filtreleri]
    E --> F[H.264 veya H.265 kodlama]
    F --> G[Ses kodlama veya kopyalama]
    G --> H[MP4 çıktı]
    H --> I[Seçilen kayıt konumu]
```

Android işlem sırasında kaynak dosyanın geçici bir kopyasını ve geçici çıktı dosyasını uygulama önbelleğinde tutar; tamamlanan çıktıyı MediaStore veya eski Android depolama yöntemiyle kaydeder. Windows geçici .partial.mp4 dosyası oluşturur ve başarılı işlem sonunda nihai adına taşır. İptal veya hata durumunda geçici dosyalar temizlenmeye çalışılır.

Video içeriği işleme amacıyla dış sunuculara yüklenmez. Android uygulamasında INTERNET izni bulunmaz; onarım bağlantısı harici tarayıcıda açılabilir. Kaynak dosyalara yazılmaz. Bununla birlikte çok büyük videolarda geçici ve nihai çıktı için yeterli boş alan ayrılması gerekir.

## 14. Kaynak kod yapısı

| Dal / dosya | Görev |
| --- | --- |
| [main](https://github.com/radmela5461/Radiscale-Pro-/tree/main) | Android kaynak kodu |
| [MainActivity.java](app/src/main/java/com/radiscale/app/MainActivity.java) | Ana arayüz, seçimler, izinler ve işlem ayarları |
| [ChoiceBar.java](app/src/main/java/com/radiscale/app/ChoiceBar.java) | Doğrudan çalışan seçim butonları |
| [DashboardStyle.java](app/src/main/java/com/radiscale/app/DashboardStyle.java) | Tema ve görsel göstergeler |
| [EngineManager.java](app/src/main/java/com/radiscale/app/EngineManager.java) | Motor ve filtre öz sınamaları |
| [EngineRepairPolicy.java](app/src/main/java/com/radiscale/app/EngineRepairPolicy.java) | Motor onarım bağlantısı ve tekrar sınırı |
| [DeviceProfile.java](app/src/main/java/com/radiscale/app/DeviceProfile.java) | Android donanım tespiti |
| [PerformanceProfile.java](app/src/main/java/com/radiscale/app/PerformanceProfile.java) | CPU/RAM performans politikası |
| [VideoFilters.java](app/src/main/java/com/radiscale/app/VideoFilters.java) | Ölçekleme, FPS ve görüntü filtreleri |
| [RenderService.java](app/src/main/java/com/radiscale/app/RenderService.java) | Arka planda işleme, ilerleme, çıktı kaydı |
| [desktop](https://github.com/radmela5461/Radiscale-Pro-/tree/desktop/desktop) | Windows kaynak kodu |
| [desktop/main.py](https://github.com/radmela5461/Radiscale-Pro-/blob/desktop/desktop/main.py) | Windows Tkinter arayüzü ve iş kuyruğu |
| [desktop/engine.py](https://github.com/radmela5461/Radiscale-Pro-/blob/desktop/desktop/engine.py) | FFmpeg komutları ve kaynak analizi |
| [release/publish.py](release/publish.py) | Ortak yayın yönetimi |

Android ve Windows dalları ayrı geliştirilir. İki dalı birleştirmek uygulamanın çalışması için gerekli değildir.

## 15. Geliştirme ve derleme

**Android:** Java, Gradle 8.9, JDK 17, Android SDK 35; minSdk 26, targetSdk 34. Geliştirme dalı main. Derleme için uygun SDK ve bağımlılıkların indirilmesi gerekir.

```bash
gradle --no-daemon assembleDebug
```

Çıktı: `app/build/outputs/apk/debug/app-debug.apk`

**Windows:** Python 3.12, Tkinter, PyInstaller 6.11.1, FFmpeg/FFprobe 7.1.1 full build (Windows x64). Geliştirme dalı desktop. Kaynaktan çalıştırmak için FFmpeg ve FFprobe PATH içinde veya desktop/bin altında olmalıdır.

```powershell
git switch desktop
python desktop/main.py
python -m unittest discover -s desktop -p "test_*.py" -v
```

Windows taşınabilir EXE paketlemesi ve doğrulanmış motor indirmesi için [desktop.yml](https://github.com/radmela5461/Radiscale-Pro-/blob/desktop/.github/workflows/desktop.yml) kullanılır.

## 16. Otomatik testler ve tek yayın politikası

GitHub Actions, Android ve Windows dağıtımlarını birbirinden bağımsız derler.

- Android: CPU profili ve onarım karar testleri, Android 34 x86_64 emülatöründe native video kodlama ve minterpolate testi, arayüz seçim durumları, ayar kaydı, render parametreleri, APK imzası ve ARM64/x86_64 kütüphane kontrolleri.
- Windows: yatay ve dikey videonun 720p/60 FPS dönüştürülmesi, geçersiz ayar testi ve paketlenmiş EXE motor başlangıç testi.
- Yayınlama: GitHub değiştirilemez yayın koruması nedeniyle yeni benzersiz etiket altında iki platformun doğrulanmış dosyası taslakta hazırlanır ve yayınlanır. Önceki yayın ancak iki dosya doğrulandıktan sonra kaldırılır. Sabit adres /releases kullanılır; Git etiketleri korunur. Yeni paket için ilgili platformun sürüm numarası artırılır.
- SHA-256 değerleri ayrı indirme dosyaları yerine yayın açıklamasında gösterilir. Eski Git etiketleri ve kaynak geçmişi korunur.

Son doğrulanan [Android derlemesi](https://github.com/radmela5461/Radiscale-Pro-/actions/runs/46241732079) ve [Windows derlemesi](https://github.com/radmela5461/Radiscale-Pro-/actions/runs/46241784537) başarılıdır. Bu sonuçlar tüm fiziksel cihazlar ve tüm çıktı kombinasyonları için performans veya kararlılık garantisi değildir.

### SHA-256 kontrolü

Windows PowerShell örneği:

```powershell
Get-FileHash .\Radiscale_Pro_Desktop_v0.1.0_win64.exe -Algorithm SHA256
```

Sonucu güncel yayın açıklamasındaki ilgili dosyanın SHA-256 değeriyle karşılaştır. Eşleşme dosya bütünlüğünü gösterir; dijital imza veya tek başına güvenlik kanıtı değildir.

## 17. Sık karşılaşılan sorunlar

| Sorun | Kontrol |
| --- | --- |
| Motor hazır değil | Motoru yeniden kontrol et; Android'de güncel APK'yı ve desteklenen mimariyi doğrula |
| Video seçilemiyor | Android medya iznini kontrol et veya sistem dosya seçicisini kullan |
| Çözünürlük/FPS seçimi değişmiyor | Android v0.7.1 ve sonrası seçim düzeltmesini içeren güncel APK'yı kullan |
| İşlem çok yavaş | 720p/60 FPS ile dene, gerekirse hareket interpolasyonunu kapat |
| Yetersiz depolama | Geçici dosya ve nihai çıktı için alan aç, bitrate'i azalt |
| HDR hatası | SDR kaynak ve SDR çıktı ile tekrar dene |
| Ses filtresi hatası | Orijinal/copy yerine AAC 192/256/320 kbps seç |
| EXE açılmıyor | Windows x64 uyumluluğunu, SHA-256 değerini ve güvenlik uyarısını kontrol et |
| APK güncellenemiyor | Android sürümü, ABI ve imza uyumluluğunu kontrol et |

Hata raporlarında uygulama sürümü, işletim sistemi, cihaz/CPU, RAM, kaynak video çözünürlüğü ve codec, hedef ayarlar ve hata mesajı yer almalıdır. Kişisel videoları, erişim anahtarlarını veya gizli bilgileri paylaşma.

## 18. Bilinen sınırlamalar ve yol haritası

Mevcut sürüm yazılımsal bir ön sürümdür. Planlanan ancak henüz tamamlanmayan çalışmalar:

- NVIDIA NVENC, AMD AMF ve Intel Quick Sync donanım hızlandırması ve Android MediaCodec kodlama.
- Gerçek cihaz/PC test matrisi, performans ölçümü, RAM ve termal koruma.
- HDR10+ dinamik metadata, HLG ve gerçek HDR kaynak koruma.
- Neural/AI super-resolution ve daha gelişmiş hareket interpolasyonu araştırmaları.
- Windows çoklu dil, ayar kaydetme, video önizleme, kuyruk geçmişi ve kurulum paketi.
- 32 bit Android ve diğer masaüstü mimarileri için fizibilite.
- Kalıcı üretim imzalama anahtarları ve dağıtım lisans gereklilikleri.

8K/120 FPS ve 1000 Mbps gibi uç ayarlar özellikle ağırdır. Isınma, bellek, disk kapasitesi, işletim sistemi ve kodlayıcı sınırları nedeniyle başarısız olabilir. İşlem sırasında telefonun veya bilgisayarın soğutmasını ve boş depolama alanını göz önünde bulundur.

## 19. Bağımlılıklar ve lisans

- [FFmpeg](https://ffmpeg.org/) / [FFmpeg lisans bilgisi](https://ffmpeg.org/legal.html)
- [FFmpegKit maintained full GPL 8.1.7](https://central.sonatype.com/artifact/dev.ffmpegkit-maintained/ffmpeg-kit-full-gpl/8.1.7)
- Smart Exception Java ve Common 0.2.1
- [Gyan FFmpeg Windows builds](https://github.com/GyanD/codexffmpeg)
- [Python](https://www.python.org/) / Tkinter / [PyInstaller](https://pyinstaller.org/)

FFmpeg full GPL paketleri, x264/x265 ve diğer bağımlılıklar kendi lisans koşullarına tabidir. APK/EXE'nin üçüncü kişilere dağıtımı öncesinde ilgili lisans bildirimleri, karşılık gelen kaynak kod sağlama ve diğer yükümlülüklerin tamamlanması gerekir. Bu README proje için yeni bir lisans tesis etmez veya dağıtım uyumluluğunun tamamlandığını iddia etmez.

---

<div align="center">

**Radiscale Pro — Universal Video Enhancement**

Android ve Windows için yerel, özelleştirilebilir video işleme.

[**Güncel sürüm**](https://github.com/radmela5461/Radiscale-Pro-/releases) · [**Geliştirme ve testler**](https://github.com/radmela5461/Radiscale-Pro-/actions)

</div>

### Windows GPU-first geliştirme dalı

Desktop v0.2.1 kaynak kodunda gerçek kodlama ön sınamasıyla NVIDIA NVENC / AMD AMF / Intel Quick Sync / Windows Media Foundation seçimi, uygun olduğunda Vulkan ölçekleme ve D3D11VA çözme denemesi, 12 dilde temel arayüz, video kare önizlemesi ve kalıcı ayarlar eklendi. GPU bulunmazsa otomatik CPU kodlama yapılmaz; CPU modu açıkça seçilebilir. Hareket interpolasyonu, ses ve bazı görüntü filtreleri CPU kullanır. Deneysel SDR→PQ/HLG dönüşümü CPU HEVC gerektirir; orijinal akış MKV kopyalama çözünürlüğü veya FPS'yi değiştirmez. HDR10+ dinamik metadata yeniden kodlaması, neural upscale ve fiziksel GPU doğrulaması henüz tamamlanmadı. Bu özellikler yeni EXE'nin CI testleri ve yayın işlemi tamamlanana kadar yayınlanmış sürüm olarak kabul edilmemelidir. Ayrıntılar: [Desktop README](https://github.com/radmela5461/Radiscale-Pro-/blob/desktop/desktop/README.md).

### Android v0.8.0 development
Optional MediaCodec H.264/HEVC encoder path is enabled only after a small real encode/probe test on the device. Software CPU remains the default; unsupported hardware mode explicitly fails rather than silently falling back. The bundled FFmpeg build may omit these encoders, and emulator CI cannot establish physical GPU/codec performance. HLG SDR conversion and original stream MP4 remux are experimental; original stream mode does not resize or change FPS and HDR metadata preservation is unverified. HDR10+ metadata generation and AI/GPU interpolation are not implemented. Pending CI.
