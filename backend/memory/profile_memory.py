"""
Aile profil belleği.
Aile üyeleri ve acil durum kişilerini yönetir.
"""

import json
import logging
from .database import get_connection

logger = logging.getLogger(__name__)


class FamilyProfileMemory:

    def add_member(self, name: str, age: int, category: str,
                   health_conditions: list = None, special_needs: str = "") -> dict:
        if health_conditions is None:
            health_conditions = []
        try:
            conn = get_connection()
            cursor = conn.execute(
                "INSERT INTO family_profiles (name, age, category, health_conditions, special_needs) VALUES (?, ?, ?, ?, ?)",
                (name, age, category, json.dumps(health_conditions, ensure_ascii=False), special_needs)
            )
            conn.commit()
            member = self.get_member(cursor.lastrowid)
            conn.close()
            return member
        except Exception as e:
            logger.error("Aile üyesi eklenirken hata: %s", e)
            raise

    def get_all_members(self) -> list[dict]:
        try:
            conn = get_connection()
            rows = conn.execute("SELECT * FROM family_profiles ORDER BY id").fetchall()
            conn.close()
            return [self._row_to_dict(r) for r in rows]
        except Exception as e:
            logger.error("Aile üyeleri getirilirken hata: %s", e)
            raise

    def get_member(self, id: int) -> dict:
        try:
            conn = get_connection()
            row = conn.execute("SELECT * FROM family_profiles WHERE id = ?", (id,)).fetchone()
            conn.close()
            if not row:
                return None
            return self._row_to_dict(row)
        except Exception as e:
            logger.error("Aile üyesi getirilirken hata: %s", e)
            raise

    def update_member(self, id: int, **kwargs) -> dict:
        try:
            allowed = {"name", "age", "category", "health_conditions", "special_needs"}
            fields = {k: v for k, v in kwargs.items() if k in allowed}
            if not fields:
                return self.get_member(id)
            if "health_conditions" in fields:
                fields["health_conditions"] = json.dumps(fields["health_conditions"], ensure_ascii=False)
            set_clause = ", ".join(f"{k} = ?" for k in fields)
            values = list(fields.values()) + [id]
            conn = get_connection()
            conn.execute(
                f"UPDATE family_profiles SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                values
            )
            conn.commit()
            member = self.get_member(id)
            conn.close()
            return member
        except Exception as e:
            logger.error("Aile üyesi güncellenirken hata: %s", e)
            raise

    def delete_member(self, id: int) -> bool:
        try:
            conn = get_connection()
            cursor = conn.execute("DELETE FROM family_profiles WHERE id = ?", (id,))
            conn.commit()
            conn.close()
            return cursor.rowcount > 0
        except Exception as e:
            logger.error("Aile üyesi silinirken hata: %s", e)
            raise

    def add_emergency_contact(self, name: str, phone: str,
                              relationship: str = None, priority: int = 0) -> dict:
        try:
            conn = get_connection()
            cursor = conn.execute(
                "INSERT INTO emergency_contacts (name, phone, relationship, priority) VALUES (?, ?, ?, ?)",
                (name, phone, relationship, priority)
            )
            conn.commit()
            row = conn.execute("SELECT * FROM emergency_contacts WHERE id = ?", (cursor.lastrowid,)).fetchone()
            conn.close()
            return dict(row)
        except Exception as e:
            logger.error("Acil durum kişisi eklenirken hata: %s", e)
            raise

    def get_emergency_contacts(self) -> list[dict]:
        try:
            conn = get_connection()
            rows = conn.execute("SELECT * FROM emergency_contacts ORDER BY priority DESC").fetchall()
            conn.close()
            return [dict(r) for r in rows]
        except Exception as e:
            logger.error("Acil durum kişileri getirilirken hata: %s", e)
            raise

    def delete_emergency_contact(self, id: int) -> bool:
        try:
            conn = get_connection()
            cursor = conn.execute("DELETE FROM emergency_contacts WHERE id = ?", (id,))
            conn.commit()
            conn.close()
            return cursor.rowcount > 0
        except Exception as e:
            logger.error("Acil durum kişisi silinirken hata: %s", e)
            raise

    def get_family_summary(self) -> dict:
        try:
            members = self.get_all_members()
            categories = {}
            special_needs = []
            for m in members:
                cat = m["category"]
                categories[cat] = categories.get(cat, 0) + 1
                if m.get("special_needs"):
                    special_needs.append(f"{m['name']}: {m['special_needs']}")
            return {
                "total_members": len(members),
                "categories": categories,
                "special_needs": special_needs,
            }
        except Exception as e:
            logger.error("Aile özeti oluşturulurken hata: %s", e)
            raise

    def _row_to_dict(self, row) -> dict:
        d = dict(row)
        if "health_conditions" in d and isinstance(d["health_conditions"], str):
            d["health_conditions"] = json.loads(d["health_conditions"])
        return d
