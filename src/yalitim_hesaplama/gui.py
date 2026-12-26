"""Optimum Yalıtım Kalınlığı Hesaplama — Modern Tkinter/ttk Masaüstü Arayüzü."""

from __future__ import annotations

import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .materials import DEFAULT_SCENARIO, INSULATION_MATERIALS
from .models import OptimizationResult, PipeParameters
from .thermal import optimize_double_layer, optimize_single_layer


class CostCurveCanvas(tk.Canvas):
    """Bağımlılıksız, vektörel kalınlık-maliyet eğrisi grafiği."""

    def __init__(self, master: tk.Widget, **kwargs: object) -> None:
        super().__init__(master, bg="#ffffff", highlightthickness=1, highlightbackground="#d9e2ec", **kwargs)
        self._last_result: OptimizationResult | None = None
        self.bind("<Configure>", self._on_resize)
        self.draw_placeholder()

    def _on_resize(self, _event: tk.Event) -> None:
        if self._last_result is not None:
            self.plot(self._last_result)
        else:
            self.draw_placeholder()

    def draw_placeholder(self) -> None:
        self._last_result = None
        self.delete("all")
        w = max(self.winfo_width(), 420)
        h = max(self.winfo_height(), 240)
        self.create_text(
            w / 2,
            h / 2,
            text="Hesaplama sonrası kalınlık–maliyet eğrisi burada görüntülenecektir.",
            fill="#627d98",
            font=("Segoe UI", 10),
        )

    def plot(self, result: OptimizationResult) -> None:
        self._last_result = result
        self.delete("all")

        points = result.cost_curve
        if len(points) < 2:
            self.draw_placeholder()
            return

        w = max(self.winfo_width(), 460)
        h = max(self.winfo_height(), 250)

        pad_left = 72
        pad_right = 24
        pad_top = 42
        pad_bottom = 44
        plot_w = max(w - pad_left - pad_right, 100)
        plot_h = max(h - pad_top - pad_bottom, 80)

        opt_mm = result.total_thickness_m * 1000.0
        max_x_mm = max(points[-1].thickness_mm, 1.0)
        # Görsel netlik için x eksenini optimumun en az 2.5 katına veya en fazla tüm aralığa odakla
        view_max_mm = min(max_x_mm, max(opt_mm * 2.8, 120.0))
        visible = [p for p in points if p.thickness_mm <= view_max_mm]
        if len(visible) < 2:
            visible = points
            view_max_mm = max_x_mm

        # Y ekseninde 0 mm'deki çok yüksek çıplak boru maliyetini kırpmak için üst sınır belirle
        sorted_totals = sorted(p.total_cost for p in visible)
        p95 = sorted_totals[min(len(sorted_totals) - 1, int(len(sorted_totals) * 0.92))]
        max_y = max(p95 * 1.15, result.total_cost * 2.2, 1.0)

        def to_xy(x_mm: float, y_val: float) -> tuple[float, float]:
            px = pad_left + (x_mm / view_max_mm) * plot_w
            clamped_y = min(max(y_val, 0.0), max_y)
            py = pad_top + plot_h - (clamped_y / max_y) * plot_h
            return px, py

        # Başlık
        self.create_text(
            pad_left,
            14,
            anchor="w",
            text=f"Maliyet – Kalınlık Analizi ({result.project_lifetime_years:g} Yıllık Ömür)",
            fill="#102a43",
            font=("Segoe UI", 10, "bold"),
        )

        # Yatay ızgara çizgileri ve Y etiketleri
        y_ticks = 4
        for i in range(y_ticks + 1):
            frac = i / y_ticks
            y_val = max_y * frac
            py = pad_top + plot_h - frac * plot_h
            self.create_line(pad_left, py, pad_left + plot_w, py, fill="#edf2f7")
            label = f"{y_val:,.0f}".replace(",", ".")
            self.create_text(pad_left - 8, py, anchor="e", text=label, fill="#486581", font=("Segoe UI", 8))

        # Dikey ızgara ve X etiketleri (cm)
        x_ticks = 5
        for i in range(x_ticks + 1):
            frac = i / x_ticks
            x_mm = view_max_mm * frac
            px = pad_left + frac * plot_w
            self.create_line(px, pad_top, px, pad_top + plot_h, fill="#f4f7fa")
            self.create_text(
                px,
                pad_top + plot_h + 14,
                text=f"{x_mm / 10.0:.1f}",
                fill="#486581",
                font=("Segoe UI", 8),
            )

        # Eksen çizgileri
        self.create_line(pad_left, pad_top, pad_left, pad_top + plot_h, fill="#9fb3c8", width=1.5)
        self.create_line(pad_left, pad_top + plot_h, pad_left + plot_w, pad_top + plot_h, fill="#9fb3c8", width=1.5)

        self.create_text(
            pad_left + plot_w / 2,
            pad_top + plot_h + 30,
            text="Toplam Yalıtım Kalınlığı (cm)",
            fill="#334e68",
            font=("Segoe UI", 8, "bold"),
        )
        self.create_text(
            14,
            pad_top + plot_h / 2,
            text="TL",
            fill="#334e68",
            font=("Segoe UI", 8, "bold"),
        )

        # Eğrileri çiz
        def draw_series(values: list[tuple[float, float]], color: str, width: float, dash: tuple[int, ...] | None = None) -> None:
            coords: list[float] = []
            for x_mm, y_val in values:
                px, py = to_xy(x_mm, y_val)
                coords.extend((px, py))
            if len(coords) >= 4:
                kwargs = {"fill": color, "width": width, "smooth": False}
                if dash:
                    kwargs["dash"] = dash
                self.create_line(*coords, **kwargs)

        draw_series([(p.thickness_mm, p.energy_cost) for p in visible], "#e67e22", 1.8, dash=(4, 2))
        draw_series([(p.thickness_mm, p.investment_cost) for p in visible], "#2ecc71", 1.8, dash=(4, 2))
        draw_series([(p.thickness_mm, p.total_cost) for p in visible], "#1f6feb", 2.6)

        # Optimum noktayı işaretle
        opt_px, opt_py = to_xy(opt_mm, result.total_cost)
        self.create_line(opt_px, pad_top, opt_px, pad_top + plot_h, fill="#d64545", dash=(3, 3), width=1.2)
        self.create_oval(opt_px - 5, opt_py - 5, opt_px + 5, opt_py + 5, fill="#d64545", outline="#ffffff", width=1.5)
        label_anchor = "w" if opt_px < pad_left + plot_w * 0.65 else "e"
        label_dx = 8 if label_anchor == "w" else -8
        self.create_text(
            opt_px + label_dx,
            max(opt_py - 12, pad_top + 10),
            anchor=label_anchor,
            text=f"Optimum: {opt_mm / 10.0:.1f} cm",
            fill="#c0392b",
            font=("Segoe UI", 8, "bold"),
        )

        # Lejant (sağ üstte, çakışmasız)
        legend_items = [
            ("Toplam", "#1f6feb"),
            ("Enerji", "#e67e22"),
            ("Yatırım", "#2ecc71"),
        ]
        lx = pad_left + plot_w - 6
        for text, color in reversed(legend_items):
            tid = self.create_text(lx, 14, anchor="e", text=text, fill="#334e68", font=("Segoe UI", 8, "bold"))
            bbox = self.bbox(tid)
            text_left = bbox[0] if bbox else lx - 48
            self.create_line(text_left - 18, 14, text_left - 4, 14, fill=color, width=2.5)
            lx = text_left - 30


class YalitimProgrami:
    """Ana masaüstü uygulaması."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Optimum Yalıtım Kalınlığı Hesaplama Programı v2.0")
        self.root.geometry("1240x835")
        self.root.minsize(1080, 760)
        self.root.configure(bg="#f4f7fb")

        self.girdiler: dict[str, ttk.Entry] = {}
        self.ikinci_katman_kullan = tk.BooleanVar(value=False)
        self.son_sonuc: OptimizationResult | None = None

        self._stil_ayarla()
        self._arayuz_olustur()

    def _stil_ayarla(self) -> None:
        style = ttk.Style(self.root)
        for theme in ("vista", "clam", "default"):
            if theme in style.theme_names():
                style.theme_use(theme)
                break

        style.configure("TFrame", background="#f4f7fb")
        style.configure("Card.TLabelframe", background="#ffffff", padding=12)
        style.configure(
            "Card.TLabelframe.Label",
            background="#ffffff",
            foreground="#102a43",
            font=("Segoe UI", 10, "bold"),
        )
        style.configure("Field.TLabel", background="#ffffff", foreground="#334e68", font=("Segoe UI", 9))
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=(14, 7))
        style.configure("Secondary.TButton", font=("Segoe UI", 9), padding=(12, 7))
        style.configure("Card.TCheckbutton", background="#ffffff", foreground="#102a43", font=("Segoe UI", 9, "bold"))

    def _giris_ekle(self, ebeveyn: ttk.Widget, metin: str, anahtar: str, satir: int) -> None:
        etiket = ttk.Label(ebeveyn, text=metin, style="Field.TLabel")
        etiket.grid(row=satir, column=0, sticky="w", padx=(2, 10), pady=2)

        kutu = ttk.Entry(ebeveyn, width=18, font=("Segoe UI", 9))
        kutu.grid(row=satir, column=1, sticky="ew", padx=2, pady=2)
        self.girdiler[anahtar] = kutu

    def _arayuz_olustur(self) -> None:
        # Üst başlık barı
        ust_bar = tk.Frame(self.root, bg="#102a43", padx=20, pady=12)
        ust_bar.pack(fill="x")

        tk.Label(
            ust_bar,
            text="Optimum Yalıtım Kalınlığı Hesaplama Programı",
            font=("Segoe UI", 15, "bold"),
            bg="#102a43",
            fg="#ffffff",
        ).pack(anchor="w")

        tk.Label(
            ust_bar,
            text="Silindirik boru sistemleri için tek ve çift katmanlı ısıl ve ekonomik yalıtım optimizasyonu",
            font=("Segoe UI", 9),
            bg="#102a43",
            fg="#bcccdc",
        ).pack(anchor="w", pady=(2, 0))

        # Ana gövde
        ana = ttk.Frame(self.root, padding=14)
        ana.pack(fill="both", expand=True)
        ana.columnconfigure(0, weight=0)
        ana.columnconfigure(1, weight=1)
        ana.rowconfigure(0, weight=1)

        # Sol sütun: Girdi formları
        sol_panel = ttk.Frame(ana)
        sol_panel.grid(row=0, column=0, sticky="ns", padx=(0, 14))

        boru_kart = ttk.LabelFrame(sol_panel, text="Boru ve Çevre Parametreleri", style="Card.TLabelframe")
        boru_kart.pack(fill="x", pady=(0, 10))
        boru_kart.columnconfigure(1, weight=1)

        self._giris_ekle(boru_kart, "Boru iç çapı (mm):", "boru_ic_cap", 0)
        self._giris_ekle(boru_kart, "Boru dış çapı (mm):", "boru_dis_cap", 1)
        self._giris_ekle(boru_kart, "Boru uzunluğu (m):", "boru_uzunlugu", 2)
        self._giris_ekle(boru_kart, "İç akışkan sıcaklığı (°C):", "ic_sicaklik", 3)
        self._giris_ekle(boru_kart, "Dış ortam sıcaklığı (°C):", "dis_sicaklik", 4)
        self._giris_ekle(boru_kart, "İç taşınım katsayısı hᵢ (W/m²K):", "ic_tasinim_katsayisi", 5)
        self._giris_ekle(boru_kart, "Dış taşınım katsayısı hₒ (W/m²K):", "dis_tasinim_katsayisi", 6)
        self._giris_ekle(boru_kart, "Boru ısı iletkenliği k (W/mK):", "boru_isi_iletkenligi", 7)

        yalitim_kart = ttk.LabelFrame(sol_panel, text="Yalıtım ve Ekonomi Parametreleri", style="Card.TLabelframe")
        yalitim_kart.pack(fill="x")
        yalitim_kart.columnconfigure(1, weight=1)

        ttk.Label(yalitim_kart, text="1. katman hazır malzeme:", style="Field.TLabel").grid(
            row=0, column=0, sticky="w", padx=(2, 10), pady=4
        )
        self.malzeme1_combo = ttk.Combobox(
            yalitim_kart,
            values=[m.name for m in INSULATION_MATERIALS],
            state="readonly",
            width=22,
        )
        self.malzeme1_combo.current(0)
        self.malzeme1_combo.grid(row=0, column=1, sticky="ew", padx=2, pady=4)
        self.malzeme1_combo.bind("<<ComboboxSelected>>", lambda _e: self._malzeme_uygula(1))

        self._giris_ekle(yalitim_kart, "1. katman ısı iletkenliği (W/mK):", "birinci_katman_isi_iletkenligi", 1)
        self._giris_ekle(yalitim_kart, "1. katman birim maliyeti (TL/m³):", "birinci_katman_maliyeti", 2)

        ikinci_kutu = ttk.Checkbutton(
            yalitim_kart,
            text="Opsiyonel 2. yalıtım katmanı kullan",
            variable=self.ikinci_katman_kullan,
            command=self.ikinci_katman_durumu_guncelle,
            style="Card.TCheckbutton",
        )
        ikinci_kutu.grid(row=3, column=0, columnspan=2, sticky="w", pady=(8, 4))

        ttk.Label(yalitim_kart, text="2. katman hazır malzeme:", style="Field.TLabel").grid(
            row=4, column=0, sticky="w", padx=(2, 10), pady=4
        )
        self.malzeme2_combo = ttk.Combobox(
            yalitim_kart,
            values=[m.name for m in INSULATION_MATERIALS],
            state="readonly",
            width=22,
        )
        self.malzeme2_combo.current(0)
        self.malzeme2_combo.grid(row=4, column=1, sticky="ew", padx=2, pady=4)
        self.malzeme2_combo.bind("<<ComboboxSelected>>", lambda _e: self._malzeme_uygula(2))

        self._giris_ekle(yalitim_kart, "2. katman ısı iletkenliği (W/mK):", "ikinci_katman_isi_iletkenligi", 5)
        self._giris_ekle(yalitim_kart, "2. katman birim maliyeti (TL/m³):", "ikinci_katman_maliyeti", 6)
        self._giris_ekle(yalitim_kart, "Enerji birim fiyatı (TL/kWh):", "enerji_fiyati", 7)
        self._giris_ekle(yalitim_kart, "Yıllık çalışma süresi (saat/yıl):", "yillik_calisma_suresi", 8)
        self._giris_ekle(yalitim_kart, "Proje / yalıtım ömrü (yıl):", "proje_omru", 9)

        # Aksiyon butonları
        buton_bar = ttk.Frame(sol_panel)
        buton_bar.pack(fill="x", pady=(12, 0))

        ttk.Button(buton_bar, text="HESAPLA", style="Primary.TButton", command=self.hesapla).pack(
            side="left", expand=True, fill="x", padx=(0, 6)
        )
        ttk.Button(buton_bar, text="Örnek Senaryo", style="Secondary.TButton", command=self.ornek_doldur).pack(
            side="left", padx=(0, 6)
        )
        ttk.Button(buton_bar, text="CSV Dışa Aktar", style="Secondary.TButton", command=self.csv_disa_aktar).pack(
            side="left", padx=(0, 6)
        )
        ttk.Button(buton_bar, text="Temizle", style="Secondary.TButton", command=self.temizle).pack(side="left")

        # Sağ sütun: Sonuçlar + Grafik
        sag_panel = ttk.Frame(ana)
        sag_panel.grid(row=0, column=1, sticky="nsew")
        sag_panel.rowconfigure(0, weight=1)
        sag_panel.rowconfigure(1, weight=1)
        sag_panel.columnconfigure(0, weight=1)

        sonuc_kart = ttk.LabelFrame(sag_panel, text="Optimizasyon Sonuçları", style="Card.TLabelframe")
        sonuc_kart.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        sonuc_kart.rowconfigure(0, weight=1)
        sonuc_kart.columnconfigure(0, weight=1)

        self.sonuc_alani = tk.Text(
            sonuc_kart,
            font=("Consolas", 10),
            bg="#f8fafc",
            fg="#102a43",
            relief="flat",
            padx=12,
            pady=10,
            wrap="word",
        )
        self.sonuc_alani.grid(row=0, column=0, sticky="nsew")

        grafik_kart = ttk.LabelFrame(sag_panel, text="Kalınlık – Maliyet Eğrisi", style="Card.TLabelframe")
        grafik_kart.grid(row=1, column=0, sticky="nsew")
        grafik_kart.rowconfigure(0, weight=1)
        grafik_kart.columnconfigure(0, weight=1)

        self.grafik = CostCurveCanvas(grafik_kart, height=260)
        self.grafik.grid(row=0, column=0, sticky="nsew")

        self.ikinci_katman_durumu_guncelle()

    def _malzeme_uygula(self, katman: int) -> None:
        combo = self.malzeme1_combo if katman == 1 else self.malzeme2_combo
        idx = combo.current()
        if idx <= 0:
            return
        mat = INSULATION_MATERIALS[idx]
        k_key = "birinci_katman_isi_iletkenligi" if katman == 1 else "ikinci_katman_isi_iletkenligi"
        c_key = "birinci_katman_maliyeti" if katman == 1 else "ikinci_katman_maliyeti"

        for key, val in ((k_key, f"{mat.conductivity_w_mk:.3f}"), (c_key, f"{mat.typical_cost_tl_per_m3:.0f}")):
            entry = self.girdiler[key]
            entry.delete(0, tk.END)
            entry.insert(0, val)

    def ikinci_katman_durumu_guncelle(self) -> None:
        aktif = self.ikinci_katman_kullan.get()
        durum = "normal" if aktif else "disabled"
        self.girdiler["ikinci_katman_isi_iletkenligi"].config(state=durum)
        self.girdiler["ikinci_katman_maliyeti"].config(state=durum)
        self.malzeme2_combo.config(state="readonly" if aktif else "disabled")

    def sayi_al(self, anahtar: str, alan_adi: str) -> float:
        ham = self.girdiler[anahtar].get().strip().replace(",", ".")
        if ham == "":
            raise ValueError(f"{alan_adi} boş bırakılamaz.")
        try:
            return float(ham)
        except ValueError as exc:
            raise ValueError(f"{alan_adi} için geçerli bir sayı giriniz.") from exc

    def ornek_doldur(self) -> None:
        self.temizle()
        for anahtar, deger in DEFAULT_SCENARIO.items():
            if anahtar in self.girdiler:
                kutu = self.girdiler[anahtar]
                onceki_durum = str(kutu.cget("state"))
                kutu.config(state="normal")
                kutu.delete(0, tk.END)
                kutu.insert(0, deger)
                kutu.config(state=onceki_durum)
        self.malzeme1_combo.current(1)

    def temizle(self) -> None:
        for kutu in self.girdiler.values():
            kutu.config(state="normal")
            kutu.delete(0, tk.END)

        self.malzeme1_combo.current(0)
        self.malzeme2_combo.current(0)
        self.ikinci_katman_kullan.set(False)
        self.ikinci_katman_durumu_guncelle()
        self.sonuc_alani.delete("1.0", tk.END)
        self.grafik.draw_placeholder()
        self.son_sonuc = None

    def hesapla(self) -> None:
        try:
            ikinci_aktif = self.ikinci_katman_kullan.get()
            params = PipeParameters(
                inner_diameter_mm=self.sayi_al("boru_ic_cap", "Boru iç çapı"),
                outer_diameter_mm=self.sayi_al("boru_dis_cap", "Boru dış çapı"),
                pipe_length_m=self.sayi_al("boru_uzunlugu", "Boru uzunluğu"),
                inner_temp_c=self.sayi_al("ic_sicaklik", "İç akışkan sıcaklığı"),
                outer_temp_c=self.sayi_al("dis_sicaklik", "Dış ortam sıcaklığı"),
                inner_convection_w_m2k=self.sayi_al("ic_tasinim_katsayisi", "İç taşınım katsayısı"),
                outer_convection_w_m2k=self.sayi_al("dis_tasinim_katsayisi", "Dış taşınım katsayısı"),
                pipe_conductivity_w_mk=self.sayi_al("boru_isi_iletkenligi", "Boru ısı iletkenliği"),
                layer1_conductivity_w_mk=self.sayi_al("birinci_katman_isi_iletkenligi", "1. katman ısı iletkenliği"),
                layer1_unit_cost_per_m3=self.sayi_al("birinci_katman_maliyeti", "1. katman birim maliyeti"),
                energy_unit_price_per_kwh=self.sayi_al("enerji_fiyati", "Enerji birim fiyatı"),
                annual_operating_hours=self.sayi_al("yillik_calisma_suresi", "Yıllık çalışma süresi"),
                project_lifetime_years=self.sayi_al("proje_omru", "Proje ömrü"),
                layer2_conductivity_w_mk=(
                    self.sayi_al("ikinci_katman_isi_iletkenligi", "2. katman ısı iletkenliği")
                    if ikinci_aktif
                    else None
                ),
                layer2_unit_cost_per_m3=(
                    self.sayi_al("ikinci_katman_maliyeti", "2. katman birim maliyeti")
                    if ikinci_aktif
                    else None
                ),
            )

            sonuc = optimize_double_layer(params) if ikinci_aktif else optimize_single_layer(params)
            self.son_sonuc = sonuc
            self._sonuclari_yazdir(sonuc, ikinci_aktif, params.inner_temp_c < params.outer_temp_c)
            self.grafik.plot(sonuc)

        except Exception as hata:
            messagebox.showerror("Girdi / Hesaplama Hatası", str(hata))

    def _sonuclari_yazdir(self, sonuc: OptimizationResult, cift_katman: bool, soguk_hat: bool) -> None:
        self.sonuc_alani.delete("1.0", tk.END)
        mod_baslik = "İKİ KATMANLI OPTİMİZASYON SONUÇLARI" if cift_katman else "TEK KATMANLI OPTİMİZASYON SONUÇLARI"
        isi_etiketi = "Isı kazancı (soğuk hat)" if soguk_hat else "Isı kaybı (sıcak hat)"

        geri_odeme = (
            f"{sonuc.payback_years:.2f} yıl ({sonuc.payback_years * 12:.1f} ay)"
            if sonuc.payback_years is not None
            else "Tasarruf yok"
        )

        satirlar = [
            f"=== {mod_baslik} ===",
            "",
            f"Optimum 1. katman kalınlığı  : {sonuc.layer1_thickness_m * 100:.2f} cm ({sonuc.layer1_thickness_m * 1000:.0f} mm)",
        ]
        if cift_katman:
            satirlar.append(
                f"Optimum 2. katman kalınlığı  : {sonuc.layer2_thickness_m * 100:.2f} cm ({sonuc.layer2_thickness_m * 1000:.0f} mm)"
            )
            satirlar.append(
                f"Toplam yalıtım kalınlığı     : {sonuc.total_thickness_m * 100:.2f} cm ({sonuc.total_thickness_m * 1000:.0f} mm)"
            )

        satirlar.extend(
            [
                f"Kritik yalıtım yarıçapı      : {sonuc.critical_radius_m * 1000:.2f} mm",
                "",
                f"{isi_etiketi:<29}: {sonuc.heat_transfer_w:,.2f} W  (Yalıtımsız: {sonuc.bare_heat_transfer_w:,.2f} W)",
                f"Yıllık enerji maliyeti       : {sonuc.annual_energy_cost:,.2f} TL/yıl",
                f"Yalıtımsız enerji maliyeti   : {sonuc.bare_annual_energy_cost:,.2f} TL/yıl",
                f"Yıllık enerji tasarrufu      : {sonuc.annual_savings:,.2f} TL/yıl (%{sonuc.savings_percent:.1f})",
                "",
                f"Ömür boyu enerji ({sonuc.project_lifetime_years:g} yıl)     : {sonuc.lifetime_energy_cost:,.2f} TL",
                f"Yalıtım yatırım maliyeti     : {sonuc.investment_cost:,.2f} TL",
                f"Toplam ömür boyu maliyet     : {sonuc.total_cost:,.2f} TL",
                f"Basit geri ödeme süresi      : {geri_odeme}",
            ]
        )

        self.sonuc_alani.insert(tk.END, "\n".join(satirlar))

    def csv_disa_aktar(self) -> None:
        if self.son_sonuc is None or not self.son_sonuc.cost_curve:
            messagebox.showinfo("Bilgi", "Dışa aktarmak için önce bir hesaplama yapınız.")
            return

        dosya_yolu = filedialog.asksaveasfilename(
            title="Maliyet Eğrisini CSV Olarak Kaydet",
            defaultextension=".csv",
            filetypes=[("CSV Dosyaları", "*.csv")],
            initialfile="yalitim_maliyet_egrisi.csv",
        )
        if not dosya_yolu:
            return

        with open(dosya_yolu, "w", newline="", encoding="utf-8") as f:
            yazici = csv.writer(f)
            yazici.writerow(["kalinlik_mm", "omur_boyu_enerji_maliyeti_tl", "yatirim_maliyeti_tl", "toplam_maliyet_tl"])
            for p in self.son_sonuc.cost_curve:
                yazici.writerow([f"{p.thickness_mm:.1f}", f"{p.energy_cost:.2f}", f"{p.investment_cost:.2f}", f"{p.total_cost:.2f}"])

        messagebox.showinfo("Başarılı", f"Maliyet eğrisi kaydedildi:\n{dosya_yolu}")


def run_app() -> None:
    """Uygulamayı başlatır."""
    pencere = tk.Tk()
    YalitimProgrami(pencere)
    pencere.mainloop()
