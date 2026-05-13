"""
Belge oluşturucu.
Kişiselleştirilmiş deprem hazırlık planlarını PDF ve Markdown formatında üretir.
"""

import logging
import os
from datetime import datetime

from fpdf import FPDF

logger = logging.getLogger(__name__)

GENERATED_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "generated")

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
]

CATEGORY_NAMES_TR = {
    "adult": "Yetişkin",
    "elderly": "Yaşlı",
    "child": "Çocuk",
    "baby": "Bebek",
    "pregnant": "Hamile",
}

DURING_EARTHQUAKE_ITEMS = [
    "Yere çök, sağlam bir masanın altına gir, masa ayağını tut (ÇÖK-KAPAN-TUTUN)",
    "Kapı eşiğine geçme — modern binalarda güvenli değil",
    "Asansör ve merdiven kullanma",
    "Cam, pencere ve ağır mobilyalardan uzak dur",
    "Dışarıdaysan binalardan uzaklaş",
    "Araçtaysan sağa çek, dur, araçta kal",
    "Panik yapma — deprem genellikle 10-30 saniye sürer",
]


def _safe_text(text: str) -> str:
    return text.encode("latin-1", "replace").decode("latin-1")


class _PDF(FPDF):
    def __init__(self):
        super().__init__()
        self._has_unicode_font = False
        for path in FONT_PATHS:
            if os.path.isfile(path):
                try:
                    self.add_font("UniFont", "", path, uni=True)
                    self.add_font("UniFont", "B", path, uni=True)
                    self._has_unicode_font = True
                    break
                except Exception:
                    continue

    def _set_font(self, style: str = "", size: int = 12):
        if self._has_unicode_font:
            self.set_font("UniFont", style, size)
        else:
            self.set_font("Helvetica", style, size)

    def _write_cell(self, w, h, text, **kwargs):
        if not self._has_unicode_font:
            text = _safe_text(text)
        self.cell(w, h, text, **kwargs)

    def _write_multi(self, w, h, text, **kwargs):
        if not self._has_unicode_font:
            text = _safe_text(text)
        self.multi_cell(w, h, text, **kwargs)


class DocumentGenerator:

    def __init__(self):
        os.makedirs(GENERATED_DIR, exist_ok=True)

    def generate_emergency_plan_pdf(self, family_data: dict,
                                    emergency_points: dict,
                                    survival_report: dict) -> str:
        try:
            pdf = _PDF()
            pdf.set_auto_page_break(auto=True, margin=15)

            # --- Sayfa 1: Kapak ---
            pdf.add_page()
            pdf.ln(40)
            pdf.set_text_color(200, 30, 30)
            pdf._set_font("B", 28)
            pdf._write_cell(0, 15, "AILE ACIL DURUM PLANI", align="C", new_x="LMARGIN", new_y="NEXT")
            pdf.ln(10)
            pdf.set_text_color(60, 60, 60)
            pdf._set_font("", 14)
            pdf._write_cell(0, 10, f"Tarih: {datetime.now().strftime('%d.%m.%Y')}", align="C", new_x="LMARGIN", new_y="NEXT")
            pdf.ln(5)
            pdf._set_font("", 11)
            pdf._write_cell(0, 10, "Bu plan AfetHazir AI tarafindan olusturulmustur.", align="C", new_x="LMARGIN", new_y="NEXT")

            # --- Sayfa 2: Aile Bilgileri ---
            pdf.add_page()
            pdf.set_text_color(0, 0, 0)
            self._section_title(pdf, "AILE BILGILERI")

            members = family_data.get("members", [])
            if members:
                pdf._set_font("B", 10)
                col_w = [60, 20, 35, 75]
                headers = ["Isim", "Yas", "Kategori", "Ozel Durum"]
                for i, h in enumerate(headers):
                    pdf._write_cell(col_w[i], 8, h, border=1, new_x="RIGHT", new_y="TOP")
                pdf.ln()
                pdf._set_font("", 10)
                for m in members:
                    cat = CATEGORY_NAMES_TR.get(m.get("category", ""), m.get("category", ""))
                    special = m.get("special_needs", "") or "-"
                    conditions = m.get("health_conditions", [])
                    if conditions:
                        special = ", ".join(conditions) + (f"; {special}" if special != "-" else "")
                    row = [m.get("name", ""), str(m.get("age", "")), cat, special]
                    for i, val in enumerate(row):
                        pdf._write_cell(col_w[i], 8, val[:30], border=1, new_x="RIGHT", new_y="TOP")
                    pdf.ln()

            contacts = family_data.get("emergency_contacts", [])
            if contacts:
                pdf.ln(8)
                self._section_title(pdf, "ACIL ILETISIM KISILERI")
                pdf._set_font("B", 10)
                col_w = [60, 50, 50]
                for i, h in enumerate(["Isim", "Telefon", "Yakinlik"]):
                    pdf._write_cell(col_w[i], 8, h, border=1, new_x="RIGHT", new_y="TOP")
                pdf.ln()
                pdf._set_font("", 10)
                for c in contacts:
                    row = [c.get("name", ""), c.get("phone", ""), c.get("relationship", "") or "-"]
                    for i, val in enumerate(row):
                        pdf._write_cell(col_w[i], 8, val, border=1, new_x="RIGHT", new_y="TOP")
                    pdf.ln()

            # --- Sayfa 3: Yakin Yerler ---
            pdf.add_page()
            self._section_title(pdf, "EN YAKIN ACIL DURUM NOKTALARI")

            section_map = {
                "hospitals": "Hastaneler",
                "pharmacies": "Eczaneler",
                "fire_stations": "Itfaiye Istasyonlari",
            }
            for key, title in section_map.items():
                places = emergency_points.get(key, [])
                pdf._set_font("B", 11)
                pdf._write_cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
                pdf._set_font("", 10)
                if not places:
                    pdf._write_cell(0, 7, "  Yakinlarda bulunamadi.", new_x="LMARGIN", new_y="NEXT")
                else:
                    for i, p in enumerate(places[:5], 1):
                        km = p["distance_m"] / 1000
                        line = f"  {i}. {p['name']} - {km:.1f} km ({p['walking_time']})"
                        pdf._write_cell(0, 7, line, new_x="LMARGIN", new_y="NEXT")
                pdf.ln(3)

            # --- Sayfa 4: Deprem Aninda ---
            pdf.add_page()
            self._section_title(pdf, "DEPREM ANINDA YAPILACAKLAR")
            pdf._set_font("", 10)
            for i, item in enumerate(DURING_EARTHQUAKE_ITEMS, 1):
                pdf._write_multi(0, 7, f"{i}. {item}")
                pdf.ln(1)

            # --- Sayfa 5: Minimum Ihtiyac ---
            pdf.add_page()
            self._section_title(pdf, "MINIMUM IHTIYAC LISTESI (7 GUN)")

            water = survival_report.get("water", {})
            if water:
                pdf._set_font("B", 11)
                pdf._write_cell(0, 8, "Su Ihtiyaci", new_x="LMARGIN", new_y="NEXT")
                pdf._set_font("", 10)
                pdf._write_cell(0, 7, f"  Toplam: {water.get('total_liters', '?')} litre ({water.get('container_5l', '?')} adet 5L bidon)", new_x="LMARGIN", new_y="NEXT")
                for p in water.get("per_person", []):
                    pdf._write_cell(0, 7, f"  - {p['name']}: {p['total_liters']}L", new_x="LMARGIN", new_y="NEXT")
                pdf.ln(3)

            calories = survival_report.get("calories", {})
            food_pack = survival_report.get("food_pack", {})
            if calories:
                pdf._set_font("B", 11)
                pdf._write_cell(0, 8, "Gida Ihtiyaci", new_x="LMARGIN", new_y="NEXT")
                pdf._set_font("", 10)
                pdf._write_cell(0, 7, f"  Toplam: {calories.get('total_kcal', '?')} kcal", new_x="LMARGIN", new_y="NEXT")
                for item in food_pack.get("items", []):
                    pdf._write_cell(0, 7, f"  - {item['name_tr']}: {item['weight_g']}g ({item['calories']} kcal)", new_x="LMARGIN", new_y="NEXT")
                pdf.ln(3)

            medical = survival_report.get("medical", {})
            if medical:
                pdf._set_font("B", 11)
                pdf._write_cell(0, 8, "Tibbi Malzeme", new_x="LMARGIN", new_y="NEXT")
                pdf._set_font("", 10)
                for item in medical.get("base_kit", []):
                    critical = " [KRITIK]" if item.get("critical") else ""
                    pdf._write_cell(0, 7, f"  - {item['item']}: {item['quantity']} {item['unit']}{critical}", new_x="LMARGIN", new_y="NEXT")

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"emergency_plan_{timestamp}.pdf"
            filepath = os.path.join(GENERATED_DIR, filename)
            pdf.output(filepath)
            logger.info("Acil durum plani olusturuldu: %s", filepath)
            return filepath

        except Exception as e:
            logger.error("PDF olusturulurken hata: %s", e)
            raise

    def generate_checklist_pdf(self, bag_items: list, family_summary: dict) -> str:
        try:
            pdf = _PDF()
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.add_page()

            pdf.set_text_color(200, 30, 30)
            pdf._set_font("B", 20)
            pdf._write_cell(0, 12, "DEPREM CANTASI KONTROL LISTESI", align="C", new_x="LMARGIN", new_y="NEXT")
            pdf.ln(5)

            pdf.set_text_color(60, 60, 60)
            pdf._set_font("", 10)
            total = family_summary.get("total_members", 0)
            pdf._write_cell(0, 7, f"Aile: {total} kisi | Tarih: {datetime.now().strftime('%d.%m.%Y')}", align="C", new_x="LMARGIN", new_y="NEXT")
            pdf.ln(5)

            pdf.set_text_color(0, 0, 0)
            categories = {}
            for item in bag_items:
                cat = item.get("category", "diger")
                categories.setdefault(cat, []).append(item)

            cat_names = {
                "water": "Su", "food": "Gida", "medical": "Tibbi",
                "warmth": "Isinma", "communication": "Iletisim", "hygiene": "Hijyen",
            }

            for cat, items in categories.items():
                pdf._set_font("B", 11)
                pdf._write_cell(0, 8, cat_names.get(cat, cat).upper(), new_x="LMARGIN", new_y="NEXT")
                pdf._set_font("", 10)
                for item in items:
                    check = "[X]" if item.get("is_available") else "[ ]"
                    qty = item.get("quantity", "")
                    unit = item.get("unit", "")
                    expiry = item.get("expiry_date", "")
                    expiry_str = f" (SKT: {expiry})" if expiry else ""
                    line = f"  {check} {item.get('item_name', '')} - {qty} {unit}{expiry_str}"
                    pdf._write_cell(0, 7, line, new_x="LMARGIN", new_y="NEXT")
                pdf.ln(2)

            pdf.ln(5)
            pdf._set_font("", 9)
            pdf._write_cell(0, 7, f"Son kontrol tarihi: {datetime.now().strftime('%d.%m.%Y %H:%M')}", new_x="LMARGIN", new_y="NEXT")

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"checklist_{timestamp}.pdf"
            filepath = os.path.join(GENERATED_DIR, filename)
            pdf.output(filepath)
            logger.info("Kontrol listesi olusturuldu: %s", filepath)
            return filepath

        except Exception as e:
            logger.error("Checklist PDF olusturulurken hata: %s", e)
            raise

    def generate_markdown_report(self, report_data: dict) -> str:
        lines = []
        lines.append("# Aile Acil Durum Plani")
        lines.append(f"*Tarih: {datetime.now().strftime('%d.%m.%Y')}*\n")

        family = report_data.get("family_data", {})
        members = family.get("members", [])
        if members:
            lines.append("## Aile Uyeleri")
            lines.append("| Isim | Yas | Kategori | Ozel Durum |")
            lines.append("|------|-----|----------|------------|")
            for m in members:
                cat = CATEGORY_NAMES_TR.get(m.get("category", ""), m.get("category", ""))
                special = m.get("special_needs", "") or "-"
                lines.append(f"| {m.get('name', '')} | {m.get('age', '')} | {cat} | {special} |")
            lines.append("")

        survival = report_data.get("survival_report", {})
        water = survival.get("water", {})
        if water:
            lines.append("## Su Ihtiyaci")
            lines.append(f"**Toplam: {water.get('total_liters', '?')} litre** ({water.get('container_5l', '?')} adet 5L bidon)\n")
            for p in water.get("per_person", []):
                lines.append(f"- {p['name']}: {p['total_liters']}L ({p['daily_liters']}L/gun)")
            lines.append("")

        calories = survival.get("calories", {})
        if calories:
            lines.append("## Gida Ihtiyaci")
            lines.append(f"**Toplam: {calories.get('total_kcal', '?')} kcal**\n")
            for item in survival.get("food_pack", {}).get("items", []):
                lines.append(f"- {item['name_tr']}: {item['weight_g']}g ({item['calories']} kcal)")
            lines.append("")

        medical = survival.get("medical", {})
        if medical:
            lines.append("## Tibbi Malzeme")
            for item in medical.get("base_kit", []):
                critical = " **[KRITIK]**" if item.get("critical") else ""
                lines.append(f"- {item['item']}: {item['quantity']} {item['unit']}{critical}")
            lines.append("")

        ep = report_data.get("emergency_points", {})
        if ep:
            lines.append("## En Yakin Acil Durum Noktalari")
            section_map = {"hospitals": "Hastaneler", "pharmacies": "Eczaneler", "fire_stations": "Itfaiye"}
            for key, title in section_map.items():
                places = ep.get(key, [])
                lines.append(f"### {title}")
                if not places:
                    lines.append("Yakinlarda bulunamadi.\n")
                else:
                    for i, p in enumerate(places[:5], 1):
                        km = p["distance_m"] / 1000
                        lines.append(f"{i}. **{p['name']}** - {km:.1f} km ({p['walking_time']})")
                    lines.append("")

        lines.append("---")
        lines.append("*Bu rapor AfetHazir AI tarafindan olusturulmustur.*")

        return "\n".join(lines)

    def _section_title(self, pdf: _PDF, title: str):
        pdf.set_text_color(200, 30, 30)
        pdf._set_font("B", 14)
        pdf._write_cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(200, 30, 30)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)
        pdf.set_text_color(0, 0, 0)
