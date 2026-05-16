from tkinter import *
from tkinter import messagebox
from tkinter import ttk
import datetime
from database_manager import DatabaseManager


class HaliSahaOtomasyon:
    def __init__(self, pen):
        self.pen = pen
        self.pen.title("Halı Saha Rezervasyon Sistemi (PRO)")
        self.pen.geometry("820x820")

        self.isAdmin = False
        self.db = DatabaseManager()

        self.seciliTarih = datetime.datetime.now()

        self.sahalar = []  # [(id, name, type, hourly_price), ...]
        self.seciliSahaId = None
        self.sahaAdi = ""
        self.sahaUcreti = 0

        self.arayuzOlustur()

    def arayuzOlustur(self):
        ustPanel = Frame(self.pen, bg="#ecf0f1", pady=10)
        ustPanel.pack(fill="x")

        self.btnOnceki = Button(ustPanel, text="< Önceki Gün", command=lambda: self.tarihDegistir(-1))
        self.btnOnceki.pack(side=LEFT, padx=10)

        self.baslikLabel = Label(ustPanel, text="", font=("Arial", 14, "bold"), bg="#ecf0f1")
        self.baslikLabel.pack(side=LEFT, padx=10)

        self.btnSonraki = Button(ustPanel, text="Sonraki Gün >", command=lambda: self.tarihDegistir(1))
        self.btnSonraki.pack(side=LEFT, padx=10)

        # Saha seçimi
        sahaPanel = Frame(ustPanel, bg="#ecf0f1")
        sahaPanel.pack(side=LEFT, padx=10)

        Label(sahaPanel, text="Saha Seç:", bg="#ecf0f1", font=("Arial", 10, "bold")).pack(side=LEFT, padx=(0, 6))
        self.sahaCombo = ttk.Combobox(sahaPanel, state="readonly", width=28)
        self.sahaCombo.pack(side=LEFT)
        self.sahaCombo.bind("<<ComboboxSelected>>", lambda e: self.sahaSecildi())

        # Admin butonları
        self.btnGiris = Button(ustPanel, text="Yönetici Girişi", bg="orange", fg="black",
                               command=self.girisPenceresiAc)
        self.btnGiris.pack(side=RIGHT, padx=10)

        self.btnAyarlar = Button(ustPanel, text="⚙️ SAHA YÖNETİMİ", bg="#7f8c8d", fg="white",
                                 font=("Arial", 10, "bold"), command=self.ayarlarPenceresiAc)

        self.btnKasa = Button(ustPanel, text="📊 KASA RAPORU", bg="#27ae60", fg="white",
                              font=("Arial", 10, "bold"), command=self.kasaPenceresiAc)

        self.listeFrame = Frame(self.pen)
        self.listeFrame.pack(pady=10)

        self.sahalariYukle()
        self.baslikGuncelle()
        self.butonKontrol()
        self.butonlariYukle()

    # ---------------- SAHA ----------------
    def sahalariYukle(self):
        self.sahalar = self.db.sahalari_getir()
        values = [f"{s[1]} (#{s[0]})" for s in self.sahalar]
        self.sahaCombo["values"] = values

        if self.seciliSahaId is None and values:
            self.sahaCombo.current(0)
            self.seciliSahaId = self.sahalar[0][0]
            self.sahaAdi = self.sahalar[0][1]
            self.sahaUcreti = self.sahalar[0][3]

    def sahaSecildi(self):
        sec = self.sahaCombo.get().strip()
        if not sec:
            return
        try:
            saha_id = int(sec.split("#")[-1].replace(")", "").strip())
        except:
            return

        saha = self.db.saha_getir(saha_id)
        if saha:
            self.seciliSahaId = saha[0]
            self.sahaAdi = saha[1]
            self.sahaUcreti = saha[3]
            self.baslikGuncelle()
            self.butonlariYukle()

    # ---------------- TARİH ----------------
    def tarihDegistir(self, gunSayisi):
        self.seciliTarih = self.seciliTarih + datetime.timedelta(days=gunSayisi)
        self.baslikGuncelle()
        self.butonKontrol()
        self.butonlariYukle()

    def butonKontrol(self):
        bugun = datetime.datetime.now().date()
        secili = self.seciliTarih.date()
        if secili <= bugun:
            self.btnOnceki.config(state="disabled")
        else:
            self.btnOnceki.config(state="normal")

    def baslikGuncelle(self):
        tarihYazisi = self.seciliTarih.strftime("%d.%m.%Y")
        saha = self.sahaAdi if self.sahaAdi else "Saha seçiniz"
        self.baslikLabel.config(text=f"{saha}\n{tarihYazisi}")

    # ---------------- SAAT BUTONLARI ----------------
    def butonlariYukle(self):
        for widget in self.listeFrame.winfo_children():
            widget.destroy()

        if self.isAdmin:
            self.btnKasa.pack(side=RIGHT, padx=5)
            self.btnAyarlar.pack(side=RIGHT, padx=5)
        else:
            self.btnKasa.pack_forget()
            self.btnAyarlar.pack_forget()

        if self.seciliSahaId is None:
            Label(self.listeFrame, text="Lütfen önce saha seçiniz.", fg="red",
                  font=("Arial", 12, "bold")).pack(pady=20)
            return

        # 16:00 - 00:00
        saatler = ["16:00-17:00", "17:00-18:00", "18:00-19:00",
                   "19:00-20:00", "20:00-21:00", "21:00-22:00",
                   "22:00-23:00", "23:00-00:00"]

        sorguTarihi = self.seciliTarih.strftime("%d.%m.%Y")
        doluBilgiler = self.db.doluSaatleriGetir(self.seciliSahaId, sorguTarihi)

        for satirNo, saat in enumerate(saatler):
            renk = "#2ecc71"
            yazi = f"{saat} - MÜSAİT"
            durum = "normal"
            komut = lambda s=saat: self.rezervasyonYap(s)

            if saat in doluBilgiler:
                bilgi = doluBilgiler[saat]
                kalanBorc = bilgi['toplam'] - bilgi['odenen']

                if self.isAdmin:
                    komut = lambda s=saat: self.detayGoster(s)
                    if kalanBorc > 0:
                        renk = "#f39c12"
                        yazi = f"{saat}\n(KALAN: {kalanBorc} TL)"
                    else:
                        renk = "#e74c3c"
                        yazi = f"{saat}\n(TAMAMLANDI)"
                else:
                    renk = "#e74c3c"
                    yazi = f"{saat} (DOLU)"
                    durum = "disabled"
                    komut = None

            btn = Button(self.listeFrame, text=yazi, bg=renk, fg="white",
                         width=45, height=2, state=durum, font=("Arial", 10, "bold"),
                         command=komut)
            btn.grid(row=satirNo, column=0, pady=6)

    # ---------------- REZERVASYON ----------------
    def rezervasyonYap(self, secilenSaat):
        kayitTarihiStr = self.seciliTarih.strftime("%d.%m.%Y")
        kayitPenceresi = Toplevel(self.pen)
        kayitPenceresi.title(f"Rezervasyon: {secilenSaat}")
        kayitPenceresi.geometry("320x520")

        Label(kayitPenceresi, text=f"Saha: {self.sahaAdi}", fg="#2c3e50",
              font=("Arial", 10, "bold")).pack(pady=(10, 2))
        Label(kayitPenceresi, text=f"Tarih: {kayitTarihiStr}", fg="red").pack(pady=5)

        Label(kayitPenceresi, text="Ad Soyad (*):", font=("Arial", 10, "bold")).pack(pady=2)
        entryAd = Entry(kayitPenceresi)
        entryAd.pack(pady=2)

        Label(kayitPenceresi, text="Telefon (*):", font=("Arial", 10, "bold")).pack(pady=2)
        entryTel = Entry(kayitPenceresi)
        entryTel.pack(pady=2)

        Label(kayitPenceresi, text="Toplam Ücret (TL):", font=("Arial", 10, "bold")).pack(pady=2)
        entryUcret = Entry(kayitPenceresi)
        entryUcret.insert(0, str(self.sahaUcreti))
        entryUcret.config(state="readonly")
        entryUcret.pack(pady=2)

        Label(kayitPenceresi, text="Alınan Kapora (TL):", font=("Arial", 10, "bold")).pack(pady=2)
        entryKapora = Entry(kayitPenceresi)
        entryKapora.insert(0, "0")
        entryKapora.pack(pady=2)

        Label(kayitPenceresi, text="Notlar:", font=("Arial", 10, "bold")).pack(pady=2)
        entryNot = Entry(kayitPenceresi)
        entryNot.pack(pady=2)

        def kaydet():
            ad = entryAd.get().strip()
            tel = entryTel.get().strip()
            notlar = entryNot.get().strip()

            try:
                ucretInt = int(entryUcret.get().strip())
                kaporaInt = int(entryKapora.get().strip())
            except ValueError:
                messagebox.showwarning("Hata", "Ücret/Kapora sayı olmalıdır!")
                return

            if len(ad) < 3:
                messagebox.showwarning("Hata", "Geçerli isim giriniz.")
                return
            if len(tel) < 10:
                messagebox.showwarning("Hata", "Geçerli telefon giriniz.")
                return

            try:
                self.db.rezervasyonEkle(self.seciliSahaId, ad, tel, kayitTarihiStr, secilenSaat, notlar, ucretInt, kaporaInt)
                messagebox.showinfo("Başarılı", "Rezervasyon Oluşturuldu!")
                kayitPenceresi.destroy()
                self.butonlariYukle()
            except ValueError as e:
                messagebox.showerror("Hata", str(e))

        Button(kayitPenceresi, text="KAYDET & ÖDEME AL", bg="#27ae60", fg="white",
               width=25, height=2, command=kaydet).pack(pady=20)

    def detayGoster(self, secilenSaat):
        sorguTarihi = self.seciliTarih.strftime("%d.%m.%Y")
        bilgiler = self.db.rezervasyonDetayGetir(self.seciliSahaId, sorguTarihi, secilenSaat)

        if not bilgiler:
            messagebox.showerror("Hata", "Bilgiler alınamadı!")
            return

        ad, tel, notlar, toplam, odenen = bilgiler
        kalanBorc = toplam - odenen

        detayPen = Toplevel(self.pen)
        detayPen.title(f"Detaylar: {secilenSaat}")
        detayPen.geometry("360x470")

        Label(detayPen, text=f"Saha: {self.sahaAdi}", font=("Arial", 10, "bold")).pack(pady=(10, 2))
        Label(detayPen, text=f"Tarih: {sorguTarihi}", fg="red").pack(pady=(0, 10))

        Label(detayPen, text="Müşteri Adı:", font=("Arial", 10, "bold")).pack(pady=2)
        Label(detayPen, text=ad, fg="#2c3e50", font=("Arial", 11)).pack()

        Label(detayPen, text="Telefon:", font=("Arial", 10, "bold")).pack(pady=2)
        Label(detayPen, text=tel, fg="#2c3e50", font=("Arial", 11)).pack()

        Label(detayPen, text="Notlar:", font=("Arial", 10, "bold")).pack(pady=2)
        Label(detayPen, text=notlar if notlar else "-", fg="#2c3e50", wraplength=280).pack()

        Label(detayPen, text="-------------------------").pack(pady=5)
        Label(detayPen, text=f"Toplam Ücret: {toplam} TL", font=("Arial", 10)).pack()
        Label(detayPen, text=f"Ödenen: {odenen} TL", font=("Arial", 10)).pack()

        if kalanBorc > 0:
            Label(detayPen, text=f"KALAN BORÇ: {kalanBorc} TL", fg="red", font=("Arial", 12, "bold")).pack(pady=5)
        else:
            Label(detayPen, text="ÖDEME TAMAMLANDI", fg="green", font=("Arial", 10, "bold")).pack(pady=5)

        def tahsilatYap():
            if kalanBorc <= 0:
                return
            if messagebox.askyesno("Onay", f"Kalan {kalanBorc} TL tahsil edilsin mi?"):
                self.db.borcuKapat(self.seciliSahaId, sorguTarihi, secilenSaat)
                messagebox.showinfo("Başarılı", "Borç kapatıldı.")
                detayPen.destroy()
                self.butonlariYukle()

        def iptalEt():
            if messagebox.askyesno("Onay", f"{secilenSaat} rezervasyonu silinsin mi?"):
                self.db.rezervasyonIptal(self.seciliSahaId, sorguTarihi, secilenSaat)
                messagebox.showinfo("Bilgi", "Silindi.")
                detayPen.destroy()
                self.butonlariYukle()

        if kalanBorc > 0:
            Button(detayPen, text=f"KALAN {kalanBorc} TL TAHSİL ET", bg="#3498db", fg="white",
                   font=("Arial", 10, "bold"), width=25, command=tahsilatYap).pack(pady=10)

        Button(detayPen, text="REZERVASYONU SİL", bg="#e74c3c", fg="white",
               font=("Arial", 10), width=25, command=iptalEt).pack(side=BOTTOM, pady=20)

    # ---------------- KASA ----------------
    def kasaPenceresiAc(self):
        kasaPen = Toplevel(self.pen)
        kasaPen.title("Aylık İşlem Dökümü")
        kasaPen.geometry("720x520")

        simdi = datetime.datetime.now()
        ay = simdi.strftime("%m")
        yil = simdi.strftime("%Y")
        ayIsmi = simdi.strftime("%B")

        Label(kasaPen, text=f"{ayIsmi} {yil} - KASA HAREKETLERİ",
              font=("Arial", 14, "bold"), fg="#2c3e50").pack(pady=10)

        raporListesi = self.db.kasaRaporuGetir(ay, yil, field_id=None)
        genelToplam = sum(kayit[4] for kayit in raporListesi)  # paid_amount index=4

        frameToplam = Frame(kasaPen, bg="#27ae60", pady=10)
        frameToplam.pack(fill="x", padx=10)
        Label(frameToplam, text="BU AY KASAYA GİREN TOPLAM", fg="white", bg="#27ae60", font=("Arial", 10)).pack()
        Label(frameToplam, text=f"{genelToplam} TL", fg="white", bg="#27ae60", font=("Arial", 18, "bold")).pack()

        columns = ('islem_tarihi', 'mac_tarihi', 'saha', 'musteri', 'tutar')
        tree = ttk.Treeview(kasaPen, columns=columns, show='headings', height=15)

        tree.heading('islem_tarihi', text='İşlem Zamanı')
        tree.heading('mac_tarihi', text='Maç Günü')
        tree.heading('saha', text='Saha')
        tree.heading('musteri', text='Müşteri')
        tree.heading('tutar', text='Tutar')

        tree.column("islem_tarihi", anchor=CENTER, width=130)
        tree.column("mac_tarihi", anchor=CENTER, width=90)
        tree.column("saha", anchor=W, width=170)
        tree.column("musteri", anchor=W, width=170)
        tree.column("tutar", anchor=CENTER, width=90)

        tree.pack(pady=10, padx=10, fill="both", expand=True)

        for veri in raporListesi:
            islemZamani = str(veri[0])[:16]
            macTarihi = veri[1]
            sahaAdi = veri[2]
            musteri = veri[3]
            tutar = f"{veri[4]} TL"
            tree.insert('', END, values=(islemZamani, macTarihi, sahaAdi, musteri, tutar))

    # ---------------- SAHA YÖNETİMİ (ADMIN) ----------------
    def ayarlarPenceresiAc(self):
        if not self.isAdmin:
            messagebox.showwarning("Yetki", "Bu ekran sadece admin içindir.")
            return

        ayarPen = Toplevel(self.pen)
        ayarPen.title("Saha Yönetimi")
        ayarPen.geometry("650x520")

        Label(ayarPen, text="SAHA YÖNETİMİ", font=("Arial", 14, "bold"), fg="#2c3e50").pack(pady=10)

        columns = ("id", "name", "type", "price")
        tree = ttk.Treeview(ayarPen, columns=columns, show="headings", height=12)
        tree.heading("id", text="ID")
        tree.heading("name", text="Saha Adı")
        tree.heading("type", text="Tür")
        tree.heading("price", text="Saatlik Ücret")

        tree.column("id", width=60, anchor=CENTER)
        tree.column("name", width=230, anchor=W)
        tree.column("type", width=140, anchor=W)
        tree.column("price", width=120, anchor=CENTER)
        tree.pack(padx=12, pady=10, fill="x")

        def refresh_tree():
            for i in tree.get_children():
                tree.delete(i)
            rows = self.db.sahalari_getir()
            for r in rows:
                tree.insert("", END, values=(r[0], r[1], r[2] if r[2] else "-", r[3]))

        refresh_tree()

        form = Frame(ayarPen)
        form.pack(fill="x", padx=12, pady=8)

        Label(form, text="Ad:").grid(row=0, column=0, sticky="e", padx=6, pady=6)
        e_ad = Entry(form, width=28)
        e_ad.grid(row=0, column=1, padx=6, pady=6)

        Label(form, text="Tür:").grid(row=0, column=2, sticky="e", padx=6, pady=6)
        e_tur = Entry(form, width=18)
        e_tur.grid(row=0, column=3, padx=6, pady=6)

        Label(form, text="Ücret:").grid(row=1, column=0, sticky="e", padx=6, pady=6)
        e_ucret = Entry(form, width=28)
        e_ucret.grid(row=1, column=1, padx=6, pady=6)

        def secili_doldur():
            item = tree.focus()
            if not item:
                return
            vals = tree.item(item, "values")
            if not vals:
                return
            e_ad.delete(0, END)
            e_tur.delete(0, END)
            e_ucret.delete(0, END)
            e_ad.insert(0, vals[1])
            e_tur.insert(0, vals[2] if vals[2] != "-" else "")
            e_ucret.insert(0, vals[3])

        def saha_ekle():
            ad = e_ad.get().strip()
            tur = e_tur.get().strip()
            ucret = e_ucret.get().strip()
            if not ad or not ucret:
                messagebox.showwarning("Hata", "Ad ve ücret zorunlu.")
                return
            try:
                ucretInt = int(ucret)
            except:
                messagebox.showwarning("Hata", "Ücret sayı olmalı.")
                return

            self.db.saha_ekle(ad, tur, ucretInt)
            refresh_tree()
            self.sahalariYukle()
            self.sahaSecildi()

        def saha_guncelle():
            item = tree.focus()
            if not item:
                messagebox.showwarning("Hata", "Listeden saha seç.")
                return
            saha_id = int(tree.item(item, "values")[0])

            ad = e_ad.get().strip()
            tur = e_tur.get().strip()
            ucret = e_ucret.get().strip()
            if not ad or not ucret:
                messagebox.showwarning("Hata", "Ad ve ücret zorunlu.")
                return
            try:
                ucretInt = int(ucret)
            except:
                messagebox.showwarning("Hata", "Ücret sayı olmalı.")
                return

            self.db.sahaGuncelle(saha_id, ad, ucretInt, tur)
            refresh_tree()
            self.sahalariYukle()
            self.sahaSecildi()

        def saha_sil():
            item = tree.focus()
            if not item:
                messagebox.showwarning("Hata", "Listeden saha seç.")
                return
            saha_id = int(tree.item(item, "values")[0])
            if messagebox.askyesno("Onay", "Sahayı silmek istiyor musun? (Rezervasyonlar da silinir)"):
                self.db.saha_sil(saha_id)
                refresh_tree()
                self.sahalariYukle()
                self.sahaSecildi()

        btns = Frame(ayarPen)
        btns.pack(pady=8)

        Button(btns, text="Seçiliyi Forma Doldur", width=22, command=secili_doldur).grid(row=0, column=0, padx=6, pady=6)
        Button(btns, text="Yeni Saha Ekle", bg="#27ae60", fg="white", width=18, command=saha_ekle).grid(row=0, column=1, padx=6, pady=6)
        Button(btns, text="Seçiliyi Güncelle", bg="#3498db", fg="white", width=18, command=saha_guncelle).grid(row=0, column=2, padx=6, pady=6)
        Button(btns, text="Seçiliyi Sil", bg="#e74c3c", fg="white", width=14, command=saha_sil).grid(row=0, column=3, padx=6, pady=6)

    # ---------------- ADMIN LOGIN ----------------
    def girisPenceresiAc(self):
        if self.isAdmin:
            self.isAdmin = False
            self.btnGiris.config(text="Yönetici Girişi", bg="orange", fg="black")
            messagebox.showinfo("Çıkış", "Yönetici modundan çıkıldı.")
            self.butonlariYukle()
            return

        girisPen = Toplevel(self.pen)
        girisPen.title("Admin Girişi")
        girisPen.geometry("260x210")

        Label(girisPen, text="Kullanıcı Adı:").pack(pady=5)
        kadiEntry = Entry(girisPen)
        kadiEntry.pack(pady=5)

        Label(girisPen, text="Şifre:").pack(pady=5)
        sifreEntry = Entry(girisPen, show="*")
        sifreEntry.pack(pady=5)

        def kontrolEt():
            kullanici = self.db.girisKontrol(kadiEntry.get().strip(), sifreEntry.get().strip())
            # users: (id, username, password, role, full_name) => role index=3
            if kullanici and kullanici[3] == "admin":
                self.isAdmin = True
                self.btnGiris.config(text="ÇIKIŞ YAP (Admin)", bg="red", fg="white")
                messagebox.showinfo("Başarılı", "Yönetici girişi yapıldı!")
                girisPen.destroy()
                self.butonlariYukle()
            else:
                messagebox.showerror("Hata", "Hatalı kullanıcı adı veya şifre!")

        Button(girisPen, text="GİRİŞ YAP", bg="#2c3e50", fg="white", width=15, command=kontrolEt).pack(pady=20)


if __name__ == "__main__":
    pen = Tk()
    uygulama = HaliSahaOtomasyon(pen)
    pen.mainloop()
