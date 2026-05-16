# PitchSync - Halı Saha Rezervasyon ve Yönetim Sistemi (PRO)

PitchSync, halı saha işletmelerinin rezervasyon süreçlerini, doluluk takibini ve finansal hareketlerini dijitalleştirmek için Python ve Tkinter ile geliştirilmiş dinamik bir otomasyon sistemidir. 

Manuel defter takibinden kaynaklanan çift kayıt (overbooking) hatalarını tamamen ortadan kaldırırken; ilişkisel veritabanı entegrasyonu sayesinde kasa yönetimini, kapora takibini ve saha yönetimini tek bir modern arayüz üzerinden optimize eder.

---

## Öne Çıkan Özellikler

Uygulama, hem son kullanıcılar (müşteriler) hem de işletme yöneticileri (admin) için iki farklı yetkilendirme katmanına sahiptir:

### Kullanıcı Modu
* **Dinamik Saha Seçimi:** Sistemdeki tanımlı sahalar arasından kolayca seçim yapabilme.
* **Tarih Odaklı Takvim:** Günler arasında tek tıkla ileri/geri geçiş yaparak doluluk durumunu kontrol etme.
* **Görsel Durum Butonları:** Saat dilimlerinin müsaitlik durumuna göre dinamik renk değişimi (Yeşil: Müsait, Kırmızı: Dolu, Turuncu: Kalan Borçlu).
* **Güvenli Rezervasyon Kaydı:** Ad-soyad ve telefon doğrulaması ile hızlı kayıt oluşturma.

### Yönetici (Admin) Modu
* **Gelişmiş Saha Yönetimi:** Dinamik olarak yeni sahalar ekleme, mevcut sahaları silme ve saatlik ücretleri güncelleme formu.
* **Detaylı Rezervasyon Takibi:** Dolu saatlere tıklandığında müşteri bilgilerini, notları ve ödeme detaylarını görebilme.
* **Finansal Tahsilat & Borç Kapatma:** Kalan borçları tek tıkla tahsil etme veya rezervasyon iptali.
* **📊 Aylık Kasa Raporu:** İçinde bulunulan aya ait tüm gelir hareketlerini, işlem zamanı ve müşteri detaylarıyla birlikte `Treeview` tablosunda listeleme ve ciro hesaplama.

---

## Kullanılan Teknolojiler

* **Programlama Dili:** Python 3.x
* **Arayüz (GUI):** Tkinter & TTK (Gelişmiş Görsel Bileşenler)
* **Zaman Yönetimi:** `datetime` (Dinamik takvim aritmetiği)
* **Veritabanı:** SQLite / İlişkisel Veritabanı Yönetimi

---

## Kurulum ve Çalıştırma

Projenin yerel bilgisayarınızda çalıştırılabilmesi için aşağıdaki adımları takip edebilirsiniz:

1. **Depoyu Klonlayın:**
   ```bash
   git clone [https://github.com/kullanici-adiniz/PitchSync.git](https://github.com/kuzeyisleyen/PitchSync.git)
   cd PitchSync
2. Uygulamayı Başlatın

python main.py
