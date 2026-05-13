"""
Çanta durum belleği.
Deprem çantası içeriğini ve durumunu yönetir.
"""

import logging
from datetime import datetime, timedelta
from .database import get_connection

logger = logging.getLogger(__name__)


class BagStateMemory:

    def add_item(self, item_name: str, category: str, quantity: float,
                 unit: str = "adet", expiry_date: str = None, is_available: bool = True) -> dict:
        try:
            conn = get_connection()
            cursor = conn.execute(
                "INSERT INTO bag_items (item_name, category, quantity, unit, expiry_date, is_available) VALUES (?, ?, ?, ?, ?, ?)",
                (item_name, category, quantity, unit, expiry_date, 1 if is_available else 0)
            )
            conn.commit()
            row = conn.execute("SELECT * FROM bag_items WHERE id = ?", (cursor.lastrowid,)).fetchone()
            conn.close()
            return dict(row)
        except Exception as e:
            logger.error("Çanta öğesi eklenirken hata: %s", e)
            raise

    def update_item(self, id: int, **kwargs) -> dict:
        try:
            allowed = {"item_name", "category", "quantity", "unit", "expiry_date", "is_available"}
            fields = {k: v for k, v in kwargs.items() if k in allowed}
            if not fields:
                return self._get_item(id)
            set_clause = ", ".join(f"{k} = ?" for k in fields)
            values = list(fields.values()) + [id]
            conn = get_connection()
            conn.execute(f"UPDATE bag_items SET {set_clause} WHERE id = ?", values)
            conn.commit()
            item = self._get_item(id)
            conn.close()
            return item
        except Exception as e:
            logger.error("Çanta öğesi güncellenirken hata: %s", e)
            raise

    def mark_checked(self, id: int) -> dict:
        try:
            now = datetime.now().isoformat()
            conn = get_connection()
            conn.execute("UPDATE bag_items SET last_checked = ? WHERE id = ?", (now, id))
            conn.commit()
            item = self._get_item(id)
            conn.close()
            return item
        except Exception as e:
            logger.error("Çanta öğesi kontrol edilirken hata: %s", e)
            raise

    def mark_available(self, id: int, available: bool = True) -> dict:
        try:
            conn = get_connection()
            conn.execute("UPDATE bag_items SET is_available = ? WHERE id = ?", (1 if available else 0, id))
            conn.commit()
            item = self._get_item(id)
            conn.close()
            return item
        except Exception as e:
            logger.error("Çanta öğesi durumu güncellenirken hata: %s", e)
            raise

    def remove_item(self, id: int) -> bool:
        try:
            conn = get_connection()
            cursor = conn.execute("DELETE FROM bag_items WHERE id = ?", (id,))
            conn.commit()
            conn.close()
            return cursor.rowcount > 0
        except Exception as e:
            logger.error("Çanta öğesi silinirken hata: %s", e)
            raise

    def get_all_items(self) -> list[dict]:
        try:
            conn = get_connection()
            rows = conn.execute("SELECT * FROM bag_items ORDER BY category, item_name").fetchall()
            conn.close()
            return [dict(r) for r in rows]
        except Exception as e:
            logger.error("Çanta öğeleri getirilirken hata: %s", e)
            raise

    def get_items_by_category(self, category: str) -> list[dict]:
        try:
            conn = get_connection()
            rows = conn.execute("SELECT * FROM bag_items WHERE category = ? ORDER BY item_name", (category,)).fetchall()
            conn.close()
            return [dict(r) for r in rows]
        except Exception as e:
            logger.error("Kategoriye göre çanta öğeleri getirilirken hata: %s", e)
            raise

    def get_expiring_items(self, days: int = 30) -> list[dict]:
        try:
            threshold = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")
            conn = get_connection()
            rows = conn.execute(
                "SELECT * FROM bag_items WHERE expiry_date IS NOT NULL AND expiry_date <= ? ORDER BY expiry_date",
                (threshold,)
            ).fetchall()
            conn.close()
            return [dict(r) for r in rows]
        except Exception as e:
            logger.error("Son kullanma tarihi yaklaşan öğeler getirilirken hata: %s", e)
            raise

    def get_bag_completion_percentage(self) -> float:
        try:
            conn = get_connection()
            total = conn.execute("SELECT COUNT(*) FROM bag_items").fetchone()[0]
            if total == 0:
                conn.close()
                return 0.0
            available = conn.execute("SELECT COUNT(*) FROM bag_items WHERE is_available = 1").fetchone()[0]
            conn.close()
            return round((available / total) * 100, 1)
        except Exception as e:
            logger.error("Çanta tamamlanma yüzdesi hesaplanırken hata: %s", e)
            raise

    def _get_item(self, id: int) -> dict:
        conn = get_connection()
        row = conn.execute("SELECT * FROM bag_items WHERE id = ?", (id,)).fetchone()
        conn.close()
        return dict(row) if row else None
