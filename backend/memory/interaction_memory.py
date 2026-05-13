"""
Etkileşim belleği.
Kullanıcı-agent konuşma geçmişini kaydeder ve sorgular.
"""

import json
import logging
from .database import get_connection

logger = logging.getLogger(__name__)


class InteractionMemory:

    def save_interaction(self, user_message: str, agent_response: str,
                         tools_used: list = None, intent: str = "") -> dict:
        if tools_used is None:
            tools_used = []
        try:
            conn = get_connection()
            cursor = conn.execute(
                "INSERT INTO interaction_history (user_message, agent_response, tools_used, intent) VALUES (?, ?, ?, ?)",
                (user_message, agent_response, json.dumps(tools_used, ensure_ascii=False), intent)
            )
            conn.commit()
            row = conn.execute("SELECT * FROM interaction_history WHERE id = ?", (cursor.lastrowid,)).fetchone()
            conn.close()
            return self._row_to_dict(row)
        except Exception as e:
            logger.error("Etkileşim kaydedilirken hata: %s", e)
            raise

    def get_recent_interactions(self, limit: int = 10) -> list[dict]:
        try:
            conn = get_connection()
            rows = conn.execute(
                "SELECT * FROM interaction_history ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            conn.close()
            return [self._row_to_dict(r) for r in rows]
        except Exception as e:
            logger.error("Son etkileşimler getirilirken hata: %s", e)
            raise

    def get_interactions_by_intent(self, intent: str) -> list[dict]:
        try:
            conn = get_connection()
            rows = conn.execute(
                "SELECT * FROM interaction_history WHERE intent = ? ORDER BY id DESC", (intent,)
            ).fetchall()
            conn.close()
            return [self._row_to_dict(r) for r in rows]
        except Exception as e:
            logger.error("Intent'e göre etkileşimler getirilirken hata: %s", e)
            raise

    def get_context_summary(self) -> str:
        try:
            interactions = self.get_recent_interactions(limit=5)
            if not interactions:
                return "Henüz etkileşim kaydı yok."
            lines = []
            for i in reversed(interactions):
                msg = (i["user_message"] or "")[:80]
                intent = i.get("intent", "")
                lines.append(f"- user mesajı: {msg}, intent: {intent}")
            return "\n".join(lines)
        except Exception as e:
            logger.error("Bağlam özeti oluşturulurken hata: %s", e)
            raise

    def _row_to_dict(self, row) -> dict:
        d = dict(row)
        if "tools_used" in d and isinstance(d["tools_used"], str):
            d["tools_used"] = json.loads(d["tools_used"])
        return d
