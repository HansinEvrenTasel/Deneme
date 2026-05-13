import logging
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL

logger = logging.getLogger(__name__)


class WebSearchTool:

    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = GROQ_MODEL

    def search(self, query: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Sen yardımcı bir bilgi asistanısın. "
                            "Güncel bilgilerle kısa ve öz Türkçe yanıt ver. "
                            "Deprem, afet hazırlığı ve güvenlik konularında uzmanlaşmışsın."
                        ),
                    },
                    {"role": "user", "content": query},
                ],
                temperature=0.4,
                max_tokens=1024,
            )
            return response.choices[0].message.content or "Yanıt alınamadı."
        except Exception as e:
            logger.error("WebSearchTool hatası: %s", e)
            return f"Arama hatası: {str(e)}"
