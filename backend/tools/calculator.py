"""
Hayatta kalma ihtiyaç hesaplayıcı.
Afet durumunda aile için minimum hayatta kalma ihtiyaçlarını hesaplar.
TÜM HESAPLAMALAR: 7 gün, en kötü senaryo, yardım gelmiyor varsayımı.
"""

import math
import logging

logger = logging.getLogger(__name__)


class SurvivalCalculator:

    DAYS = 7

    WATER_MULTIPLIERS = {
        "adult": 1.0,
        "elderly": 1.2,
        "child": 0.7,
        "baby": 0.5,
        "pregnant": 1.3,
    }
    BASE_WATER_LITERS = 1.0

    CALORIE_MULTIPLIERS = {
        "adult": 1.0,
        "elderly": 0.83,
        "child": 0.67,
        "baby": 0.0,
        "pregnant": 1.25,
    }
    BASE_CALORIES = 1200

    BABY_DAILY_FORMULA_ML = 500
    BABY_DAILY_DIAPERS = 4

    FOOD_DATABASE = {
        "peanut_butter": {"cal_per_100g": 600, "name_tr": "Fıstık ezmesi", "shelf_life_months": 12},
        "dates": {"cal_per_100g": 280, "name_tr": "Hurma", "shelf_life_months": 18},
        "crackers": {"cal_per_100g": 450, "name_tr": "Kraker", "shelf_life_months": 12},
        "chocolate": {"cal_per_100g": 550, "name_tr": "Çikolata", "shelf_life_months": 6},
        "canned_tuna": {"cal_per_100g": 200, "name_tr": "Konserve ton", "shelf_life_months": 36},
        "energy_bar": {"cal_per_100g": 400, "name_tr": "Enerji barı", "shelf_life_months": 12},
        "dry_fruits": {"cal_per_100g": 350, "name_tr": "Kuru meyve", "shelf_life_months": 12},
        "halva": {"cal_per_100g": 500, "name_tr": "Helva", "shelf_life_months": 6},
    }

    MEDICAL_BASE_KIT = [
        {"item": "Turnike/sıkma bandı", "quantity": 2, "unit": "adet", "critical": True},
        {"item": "Gazlı bez", "quantity": 10, "unit": "adet", "critical": True},
        {"item": "Yara bandı", "quantity": 20, "unit": "adet", "critical": False},
        {"item": "Antiseptik solüsyon", "quantity": 500, "unit": "ml", "critical": True},
        {"item": "Ağrı kesici (parasetamol)", "quantity": 30, "unit": "tablet", "critical": True},
        {"item": "Tek kullanımlık eldiven", "quantity": 10, "unit": "çift", "critical": False},
        {"item": "Düdük", "quantity": 1, "unit": "adet/kişi", "critical": True},
    ]

    def calculate_water(self, family_members: list[dict]) -> dict:
        per_person = []
        total = 0.0
        for m in family_members:
            cat = m["category"]
            daily = self.BASE_WATER_LITERS * self.WATER_MULTIPLIERS.get(cat, 1.0)
            person_total = daily * self.DAYS
            if cat == "baby":
                person_total += self.BABY_DAILY_FORMULA_ML / 1000 * self.DAYS
            person_total = math.ceil(person_total * 10) / 10
            per_person.append({
                "name": m["name"],
                "daily_liters": round(daily, 2),
                "total_liters": person_total,
                "category": cat,
            })
            total += person_total
        total = math.ceil(total * 10) / 10
        return {
            "per_person": per_person,
            "total_liters": total,
            "container_5l": math.ceil(total / 5),
            "note": "Bu mutlak minimum değerlerdir. Fiziksel aktivite yapılamaz.",
        }

    def calculate_calories(self, family_members: list[dict]) -> dict:
        per_person = []
        total = 0.0
        has_baby = False
        for m in family_members:
            cat = m["category"]
            if cat == "baby":
                has_baby = True
                daily_kcal = 350.0
                person_total = daily_kcal * self.DAYS
            else:
                daily_kcal = self.BASE_CALORIES * self.CALORIE_MULTIPLIERS.get(cat, 1.0)
                person_total = daily_kcal * self.DAYS
            per_person.append({
                "name": m["name"],
                "daily_kcal": round(daily_kcal, 1),
                "total_kcal": round(person_total, 1),
                "category": cat,
            })
            total += person_total

        baby_formula = None
        if has_baby:
            total_ml = self.BABY_DAILY_FORMULA_ML * self.DAYS
            baby_formula = {
                "total_ml": total_ml,
                "powder_grams": math.ceil(total_ml * 0.13),
            }

        return {
            "per_person": per_person,
            "total_kcal": round(total, 1),
            "baby_formula_needed": baby_formula,
        }

    def calculate_optimal_food_pack(self, total_kcal: float, max_weight_kg: float = 10) -> dict:
        sorted_foods = sorted(
            self.FOOD_DATABASE.items(),
            key=lambda x: x[1]["cal_per_100g"],
            reverse=True,
        )

        max_weight_g = max_weight_kg * 1000
        max_per_item_g = max_weight_g * 0.4
        items = []
        used_weight = 0.0
        used_kcal = 0.0

        for _, food in sorted_foods:
            if used_weight >= max_weight_g or used_kcal >= total_kcal:
                break
            remaining_weight = max_weight_g - used_weight
            remaining_kcal = total_kcal - used_kcal
            weight_for_kcal = (remaining_kcal / food["cal_per_100g"]) * 100
            weight = min(max_per_item_g, remaining_weight, weight_for_kcal)
            weight = max(0, weight)
            if weight < 50:
                continue
            weight_int = math.ceil(weight)
            kcal = round(weight_int * food["cal_per_100g"] / 100)
            items.append({
                "name_tr": food["name_tr"],
                "weight_g": weight_int,
                "calories": kcal,
            })
            used_weight += weight_int
            used_kcal += kcal

        return {
            "items": items,
            "total_weight_kg": round(used_weight / 1000, 2),
            "total_kcal": round(used_kcal),
            "meets_requirement": used_kcal >= total_kcal,
        }

    def calculate_medical_supplies(self, family_members: list[dict]) -> dict:
        count = len(family_members)
        base_kit = []
        for item in self.MEDICAL_BASE_KIT:
            entry = dict(item)
            if entry["item"] == "Düdük":
                entry["quantity"] = count
            base_kit.append(entry)

        per_person_extras = [
            {"item": "Gazlı bez", "quantity": 5 * count, "unit": "adet"},
            {"item": "Yara bandı", "quantity": 10 * count, "unit": "adet"},
            {"item": "Ağrı kesici (parasetamol)", "quantity": 10 * count, "unit": "tablet"},
        ]

        special_notes = []
        for m in family_members:
            conditions = m.get("health_conditions", [])
            if conditions:
                special_notes.append(
                    f"{m['name']}: Kronik rahatsızlık mevcut ({', '.join(conditions)}). "
                    "10 günlük ilaç stoku gerekli."
                )
            if m["category"] == "baby":
                special_notes.append(f"{m['name']}: Bebek için ateş düşürücü şurup, burun aspiratörü, pişik kremi ekleyin.")

        return {
            "base_kit": base_kit,
            "per_person_extras": per_person_extras,
            "special_notes": special_notes,
        }

    def calculate_warmth_supplies(self, family_members: list[dict]) -> dict:
        blanket_count = 0
        for m in family_members:
            blanket_count += 1
            if m["category"] in ("elderly", "baby"):
                blanket_count += 1

        items = [
            {"item": "Uzay battaniye", "quantity": blanket_count, "unit": "adet", "weight_g": 50 * blanket_count},
            {"item": "Branda (3x4m)", "quantity": 1, "unit": "adet", "weight_g": 500},
            {"item": "Büyük çöp poşeti", "quantity": 5, "unit": "adet", "weight_g": 100},
        ]
        total_weight = sum(i["weight_g"] for i in items)
        return {
            "items": items,
            "total_weight_estimate_kg": round(total_weight / 1000, 2),
        }

    def calculate_hygiene_supplies(self, family_members: list[dict]) -> dict:
        count = len(family_members)
        has_baby = any(m["category"] == "baby" for m in family_members)

        items = [
            {"item": "Islak mendil", "quantity": 21 * count, "unit": "adet", "note": "Hayatta kalma modu: günde 3"},
            {"item": "El dezenfektanı", "quantity": 100, "unit": "ml"},
            {"item": "Çamaşır suyu", "quantity": 250, "unit": "ml"},
            {"item": "Çöp poşeti", "quantity": 30, "unit": "adet"},
            {"item": "Tuvalet kağıdı", "quantity": 4, "unit": "rulo"},
        ]
        if has_baby:
            items.append({"item": "Bebek bezi", "quantity": self.BABY_DAILY_DIAPERS * self.DAYS, "unit": "adet"})
            items.append({"item": "Bebek ıslak mendili", "quantity": 50, "unit": "adet"})

        return {"items": items}

    def calculate_communication_supplies(self, family_members: list[dict]) -> dict:
        count = len(family_members)
        minimum = [
            {"item": "Düdük", "quantity": count, "unit": "adet", "note": "Pil gerektirmez, enkaz altında hayat kurtarır"},
        ]
        recommended = [
            {"item": "El feneri", "quantity": 2, "unit": "adet"},
            {"item": "Yedek pil seti", "quantity": 6, "unit": "set"},
            {"item": "Powerbank 20000mAh", "quantity": 1, "unit": "adet", "note": "İdeal ama zorunlu değil"},
        ]
        return {"minimum": minimum, "recommended": recommended}

    def calculate_full_report(self, family_members: list[dict]) -> dict:
        water = self.calculate_water(family_members)
        calories = self.calculate_calories(family_members)
        food_pack = self.calculate_optimal_food_pack(calories["total_kcal"])
        medical = self.calculate_medical_supplies(family_members)
        warmth = self.calculate_warmth_supplies(family_members)
        hygiene = self.calculate_hygiene_supplies(family_members)
        communication = self.calculate_communication_supplies(family_members)

        categories = {}
        for m in family_members:
            cat = m["category"]
            categories[cat] = categories.get(cat, 0) + 1

        return {
            "water": water,
            "calories": calories,
            "food_pack": food_pack,
            "medical": medical,
            "warmth": warmth,
            "hygiene": hygiene,
            "communication": communication,
            "budget_estimates": {
                "minimum_tl": "500-1000",
                "recommended_tl": "1500-3000",
                "full_tl": "4000-8000",
                "note": "Minimum: su + gıda + düdük. Önerilen: + ilk yardım + fener. Tam: + branda + uyku tulumu + powerbank.",
            },
            "priority_order": [
                "1. Su",
                "2. Gıda",
                "3. Düdük",
                "4. Turnike / İlk yardım",
                "5. Uzay battaniye",
                "6. Fener",
                "7. Hijyen",
                "8. İletişim",
            ],
            "family_summary": {
                "total": len(family_members),
                "categories": categories,
            },
        }

    def format_report_text(self, report: dict) -> str:
        lines = []
        lines.append("═══ AFET HAYATTA KALMA RAPORU (7 GÜN) ═══")
        lines.append(f"Aile: {report['family_summary']['total']} kişi")
        cats = report["family_summary"]["categories"]
        cat_names = {"adult": "Yetişkin", "elderly": "Yaşlı", "child": "Çocuk", "baby": "Bebek", "pregnant": "Hamile"}
        cat_parts = [f"{cat_names.get(k, k)}: {v}" for k, v in cats.items()]
        lines.append(f"({', '.join(cat_parts)})")
        lines.append("")

        lines.append("── 1. SU ──")
        w = report["water"]
        for p in w["per_person"]:
            lines.append(f"  {p['name']}: günlük {p['daily_liters']}L → 7 gün {p['total_liters']}L")
        lines.append(f"  TOPLAM: {w['total_liters']} litre ({w['container_5l']} adet 5L bidon)")
        lines.append(f"  ⚠ {w['note']}")
        lines.append("")

        lines.append("── 2. GIDA / KALORİ ──")
        c = report["calories"]
        for p in c["per_person"]:
            lines.append(f"  {p['name']}: günlük {p['daily_kcal']} kcal → 7 gün {p['total_kcal']} kcal")
        lines.append(f"  TOPLAM: {c['total_kcal']} kcal")
        if c["baby_formula_needed"]:
            bf = c["baby_formula_needed"]
            lines.append(f"  Bebek maması: {bf['total_ml']}ml sıvı, {bf['powder_grams']}g toz mama")
        lines.append("")

        lines.append("── 3. ÖNERİLEN GIDA PAKETİ ──")
        fp = report["food_pack"]
        for item in fp["items"]:
            lines.append(f"  {item['name_tr']}: {item['weight_g']}g ({item['calories']} kcal)")
        lines.append(f"  Toplam: {fp['total_weight_kg']}kg, {fp['total_kcal']} kcal")
        status = "Yeterli" if fp["meets_requirement"] else "YETERSİZ - ek gıda gerekli"
        lines.append(f"  Durum: {status}")
        lines.append("")

        lines.append("── 4. TIBBİ MALZEME ──")
        med = report["medical"]
        for item in med["base_kit"]:
            critical = " [KRİTİK]" if item.get("critical") else ""
            lines.append(f"  {item['item']}: {item['quantity']} {item['unit']}{critical}")
        if med["per_person_extras"]:
            lines.append("  Kişi başı ek:")
            for item in med["per_person_extras"]:
                lines.append(f"    {item['item']}: {item['quantity']} {item['unit']}")
        for note in med["special_notes"]:
            lines.append(f"  ⚠ {note}")
        lines.append("")

        lines.append("── 5. ISINMA ──")
        wr = report["warmth"]
        for item in wr["items"]:
            lines.append(f"  {item['item']}: {item['quantity']} {item['unit']}")
        lines.append(f"  Tahmini ağırlık: {wr['total_weight_estimate_kg']}kg")
        lines.append("")

        lines.append("── 6. HİJYEN ──")
        for item in report["hygiene"]["items"]:
            note = f" ({item['note']})" if "note" in item else ""
            lines.append(f"  {item['item']}: {item['quantity']} {item['unit']}{note}")
        lines.append("")

        lines.append("── 7. İLETİŞİM ──")
        comm = report["communication"]
        lines.append("  Minimum:")
        for item in comm["minimum"]:
            note = f" - {item['note']}" if "note" in item else ""
            lines.append(f"    {item['item']}: {item['quantity']} {item['unit']}{note}")
        lines.append("  Önerilen:")
        for item in comm["recommended"]:
            note = f" - {item['note']}" if "note" in item else ""
            lines.append(f"    {item['item']}: {item['quantity']} {item['unit']}{note}")
        lines.append("")

        lines.append("── BÜTÇE TAHMİNİ ──")
        b = report["budget_estimates"]
        lines.append(f"  Minimum: {b['minimum_tl']} TL")
        lines.append(f"  Önerilen: {b['recommended_tl']} TL")
        lines.append(f"  Tam donanım: {b['full_tl']} TL")
        lines.append("")

        lines.append("── ÖNCELİK SIRASI ──")
        for p in report["priority_order"]:
            lines.append(f"  {p}")

        return "\n".join(lines)
