import sqlite3


class DatabaseManager:
    def __init__(self, db_name="halisaha.db"):
        self.db_name = db_name
        self.baglanti_kur()
        self.tablolari_olustur()

    def baglanti_kur(self):
        self.conn = sqlite3.connect(self.db_name)
        self.cursor = self.conn.cursor()
        self.cursor.execute("PRAGMA foreign_keys = ON;")

    def tablolari_olustur(self):
        # SAHALAR
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS fields (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT,
                hourly_price INTEGER DEFAULT 0
            )
        """)

        # KULLANICILAR
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'staff',
                full_name TEXT
            )
        """)

        # REZERVASYONLAR
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                field_id INTEGER NOT NULL,
                customer_name TEXT NOT NULL,
                customer_phone TEXT,
                res_date TEXT NOT NULL,     -- örn: 17.12.2025
                time_slot TEXT NOT NULL,    -- örn: 16:00-17:00
                status TEXT DEFAULT 'active',
                note TEXT,
                total_price INTEGER DEFAULT 0,
                paid_amount INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(field_id) REFERENCES fields(id) ON DELETE CASCADE
            )
        """)

        # Aynı saha+tarih+saat tekrar eklenmesin
        self.cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_res_unique
            ON reservations(field_id, res_date, time_slot)
        """)

        self.conn.commit()

        # Default saha yoksa ekle
        self.cursor.execute("SELECT COUNT(*) FROM fields")
        if self.cursor.fetchone()[0] == 0:
            self.saha_ekle("Merkez Halı Saha", "Kapalı", 1200)

        # --- ADMINİ GARANTİLE (DB silmeden) ---
        # admin varsa şifreyi 1234 yapar, yoksa admin oluşturur
        self.cursor.execute("SELECT 1 FROM users WHERE username='admin'")
        if self.cursor.fetchone():
            self.cursor.execute(
                "UPDATE users SET password=?, role=? WHERE username=?",
                ("1234", "admin", "admin")
            )
        else:
            self.kullaniciEkle("admin", "1234", "admin")

        self.conn.commit()

    # ---------------- SAHALAR ----------------
    def sahalari_getir(self):
        self.cursor.execute("SELECT * FROM fields ORDER BY id ASC")
        return self.cursor.fetchall()

    def saha_getir(self, saha_id):
        self.cursor.execute("SELECT * FROM fields WHERE id=?", (saha_id,))
        return self.cursor.fetchone()

    def saha_ekle(self, name, type_, price):
        self.cursor.execute(
            "INSERT INTO fields (name, type, hourly_price) VALUES (?, ?, ?)",
            (name, type_, price)
        )
        self.conn.commit()

    def saha_sil(self, saha_id):
        self.cursor.execute("DELETE FROM fields WHERE id=?", (saha_id,))
        self.conn.commit()

    def sahaGuncelle(self, sahaId, yeniIsim, yeniFiyat, yeniTur=None):
        self.cursor.execute(
            "UPDATE fields SET name=?, hourly_price=?, type=? WHERE id=?",
            (yeniIsim, yeniFiyat, yeniTur, sahaId)
        )
        self.conn.commit()

    # ---------------- REZERVASYON ----------------
    def doluSaatleriGetir(self, saha_id, tarih):
        """
        Çıktı:
        { '16:00-17:00': {'odenen': 400, 'toplam': 1200}, ... }
        """
        self.cursor.execute("""
            SELECT time_slot, paid_amount, total_price
            FROM reservations
            WHERE field_id=? AND res_date=? AND status='active'
        """, (saha_id, tarih))

        dolu = {}
        for slot, paid, total in self.cursor.fetchall():
            dolu[slot] = {"odenen": paid, "toplam": total}
        return dolu

    def rezervasyonEkle(self, sahaId, ad, tel, tarih, saat, notlar, ucret, kapora):
        # DOLU mu kontrol
        self.cursor.execute("""
            SELECT 1 FROM reservations
            WHERE field_id=? AND res_date=? AND time_slot=? AND status='active'
        """, (sahaId, tarih, saat))
        if self.cursor.fetchone():
            raise ValueError("Bu saat dolu! Lütfen başka saat seçiniz.")

        self.cursor.execute("""
            INSERT INTO reservations
            (field_id, customer_name, customer_phone, res_date, time_slot, note, status, total_price, paid_amount)
            VALUES (?, ?, ?, ?, ?, ?, 'active', ?, ?)
        """, (sahaId, ad, tel, tarih, saat, notlar, ucret, kapora))
        self.conn.commit()

    def rezervasyonIptal(self, sahaId, tarih, saat):
        self.cursor.execute(
            "DELETE FROM reservations WHERE field_id=? AND res_date=? AND time_slot=?",
            (sahaId, tarih, saat)
        )
        self.conn.commit()

    def rezervasyonDetayGetir(self, sahaId, tarih, saat):
        self.cursor.execute("""
            SELECT customer_name, customer_phone, note, total_price, paid_amount
            FROM reservations
            WHERE field_id=? AND res_date=? AND time_slot=? AND status='active'
        """, (sahaId, tarih, saat))
        return self.cursor.fetchone()

    def borcuKapat(self, sahaId, tarih, saat):
        self.cursor.execute("""
            UPDATE reservations
            SET paid_amount = total_price
            WHERE field_id=? AND res_date=? AND time_slot=?
        """, (sahaId, tarih, saat))
        self.conn.commit()

    # ---------------- KASA ----------------
    def kasaRaporuGetir(self, ay, yil, field_id=None):
        """
        Çıktı: [(created_at, res_date, saha_adi, musteri, paid_amount), ...]
        """
        aranaTarih = f"{yil}-{ay}"

        base = """
            SELECT r.created_at, r.res_date, f.name, r.customer_name, r.paid_amount
            FROM reservations r
            JOIN fields f ON f.id = r.field_id
            WHERE strftime('%Y-%m', r.created_at) = ?
              AND r.status = 'active'
        """
        params = [aranaTarih]

        if field_id is not None:
            base += " AND r.field_id=?"
            params.append(field_id)

        base += " ORDER BY r.created_at DESC"
        self.cursor.execute(base, params)
        return self.cursor.fetchall()

    # ---------------- LOGIN ----------------
    def girisKontrol(self, kadi, sifre):
        self.cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (kadi, sifre)
        )
        return self.cursor.fetchone()

    def kullaniciEkle(self, kadi, sifre, rol="admin"):
        try:
            self.cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (kadi, sifre, rol)
            )
            self.conn.commit()
        except sqlite3.IntegrityError:
            pass
