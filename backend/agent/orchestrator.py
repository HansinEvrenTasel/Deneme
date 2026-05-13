"""
Ajan orkestratörü.
Kullanıcı mesajlarını alır, niyeti sınıflandırır, uygun araçları çağırır
ve LLM ile koordineli şekilde yanıt üretir. Projenin kalbi.
"""

import json
import logging

from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL
from agent.prompts import SYSTEM_PROMPT, TOOL_DEFINITIONS
from agent.intent_classifier import IntentClassifier
from tools.earthquake_api import EarthquakeAPI
from tools.map_tool import MapTool
from tools.calculator import SurvivalCalculator
from tools.document_gen import DocumentGenerator
from tools.knowledge_base import KnowledgeBase
from tools.web_search import WebSearchTool
from memory.profile_memory import FamilyProfileMemory
from memory.state_memory import BagStateMemory
from memory.interaction_memory import InteractionMemory

logger = logging.getLogger(__name__)


class AgentOrchestrator:

    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = GROQ_MODEL

        self.earthquake_api = EarthquakeAPI()
        self.map_tool = MapTool()
        self.calculator = SurvivalCalculator()
        self.document_gen = DocumentGenerator()
        self.knowledge_base = KnowledgeBase()
        self.web_search = WebSearchTool()

        self.profile_memory = FamilyProfileMemory()
        self.state_memory = BagStateMemory()
        self.interaction_memory = InteractionMemory()

        self.intent_classifier = IntentClassifier()
        self.tool_definitions = TOOL_DEFINITIONS
        self.max_turns = 8

    def _build_context(self) -> str:
        parts = ["MEVCUT BAĞLAM:"]

        try:
            summary = self.profile_memory.get_family_summary()
            if summary["total_members"] > 0:
                cats = summary["categories"]
                cat_names = {"adult": "Yetişkin", "elderly": "Yaşlı", "child": "Çocuk", "baby": "Bebek", "pregnant": "Hamile"}
                cat_parts = [f"{cat_names.get(k, k)}: {v}" for k, v in cats.items()]
                parts.append(f"Aile: {summary['total_members']} kişi ({', '.join(cat_parts)})")
                if summary["special_needs"]:
                    parts.append(f"Özel ihtiyaçlar: {'; '.join(summary['special_needs'])}")
            else:
                parts.append("Aile: Henüz aile bilgisi girilmemiş.")
        except Exception:
            parts.append("Aile: Bilgi alınamadı.")

        try:
            pct = self.state_memory.get_bag_completion_percentage()
            total = len(self.state_memory.get_all_items())
            if total > 0:
                parts.append(f"Çanta doluluk: %{pct} ({total} kalem)")
            else:
                parts.append("Çanta: Henüz öğe eklenmemiş.")
        except Exception:
            pass

        try:
            ctx = self.interaction_memory.get_context_summary()
            if "Henüz" not in ctx:
                parts.append(f"Son konuşmalar:\n{ctx}")
        except Exception:
            pass

        return "\n".join(parts)

    def _execute_tool(self, tool_name: str, arguments: dict) -> str:
        try:
            if tool_name == "get_recent_earthquakes":
                hours = arguments.get("hours", 24)
                result = self.earthquake_api.get_recent_earthquakes(hours)
                return self.earthquake_api.format_earthquake_text(result[:10])

            elif tool_name == "get_risk_score":
                result = self.earthquake_api.calculate_risk_score(arguments["lat"], arguments["lon"])
                return json.dumps(result, ensure_ascii=False)

            elif tool_name == "find_emergency_points":
                result = self.map_tool.find_emergency_points(arguments["lat"], arguments["lon"])
                return self.map_tool.format_places_text(result)

            elif tool_name == "calculate_survival_needs":
                members = self.profile_memory.get_all_members()
                if not members:
                    return "Hata: Henüz aile üyesi eklenmemiş. Önce aile bilgilerini girin."
                report = self.calculator.calculate_full_report(members)
                return self.calculator.format_report_text(report)

            elif tool_name == "get_safety_info":
                category = arguments.get("category", "during_earthquake")
                return self.knowledge_base.get_info(category)

            elif tool_name == "generate_emergency_plan":
                members = self.profile_memory.get_all_members()
                if not members:
                    return "Hata: Önce aile üyesi ekleyin."
                family_data = {
                    "members": members,
                    "emergency_contacts": self.profile_memory.get_emergency_contacts(),
                }
                emergency_points = self.map_tool.find_emergency_points(arguments["lat"], arguments["lon"])
                survival_report = self.calculator.calculate_full_report(members)
                filepath = self.document_gen.generate_emergency_plan_pdf(family_data, emergency_points, survival_report)
                return f"Acil durum planı oluşturuldu: {filepath}"

            elif tool_name == "web_search":
                query = arguments.get("query", "")
                return self.web_search.search(query)

            else:
                return f"Bilinmeyen araç: {tool_name}"

        except Exception as e:
            logger.error("Araç çalıştırılırken hata (%s): %s", tool_name, e)
            return f"Araç hatası ({tool_name}): {str(e)}"

    def _resolve_tool_for_intent(self, intent: str, message: str, lat: float = None, lon: float = None) -> tuple[str, dict]:
        if intent == "education":
            lower = message.lower()
            if "ilk yardım" in lower:
                return "get_safety_info", {"category": "first_aid"}
            if "sonrası" in lower or "sonra" in lower:
                return "get_safety_info", {"category": "after_earthquake"}
            if "hazırlık" in lower or "önce" in lower:
                return "get_safety_info", {"category": "before_earthquake"}
            if "su arıt" in lower:
                return "get_safety_info", {"category": "water_purification"}
            if "hayatta kal" in lower:
                return "get_safety_info", {"category": "survival_tips"}
            return "get_safety_info", {"category": "during_earthquake"}
        if intent == "emergency_plan":
            if lat and lon:
                return "generate_emergency_plan", {"lat": lat, "lon": lon}
            return "generate_emergency_plan", {"lat": 40.694, "lon": 30.4358}
        if intent == "earthquake_query":
            return "get_recent_earthquakes", {"hours": 24}
        if intent == "calculation":
            return "calculate_survival_needs", {"include_food_pack": True}
        if intent == "location_info" and lat and lon:
            return "find_emergency_points", {"lat": lat, "lon": lon}
        return None, {}

    def _fallback_with_manual_tool(self, messages: list, intent: str, user_message: str,
                                   lat: float, lon: float,
                                   thinking_steps: list, tools_used: list) -> str:
        tool_name, arguments = self._resolve_tool_for_intent(intent, user_message, lat, lon)
        tool_result = ""
        if tool_name:
            thinking_steps.append({"step": len(thinking_steps) + 1, "action": "tool_call", "tool": tool_name, "arguments": arguments})
            tools_used.append(tool_name)
            tool_result = self._execute_tool(tool_name, arguments)
            thinking_steps.append({"step": len(thinking_steps) + 1, "action": "tool_result", "tool": tool_name,
                                   "result_preview": tool_result[:200] + "..." if len(tool_result) > 200 else tool_result})

        context = self._build_context()
        if lat and lon:
            context += f"\nKullanıcı konumu: {lat}, {lon}"

        if tool_result:
            retry_messages = [
                {"role": "system", "content": (
                    "Sen deprem güvenliği uzmanısın. Kullanıcının sorusuna DOĞRUDAN ve KİŞİSEL yanıt ver.\n"
                    "Aşağıdaki referans bilgiyi arka plan olarak kullanabilirsin ama ASLA olduğu gibi kopyalama.\n"
                    "Kullanıcının bahsettiği duruma (mekan, konum, senaryo) özel pratik adımlar yaz.\n"
                    "Türkçe, kısa ve madde madde yanıt ver.\n\n" + context
                )},
                {"role": "user", "content": f"{user_message}\n\n[Arka plan bilgisi - kopyalama, kendi cümlelerinle yaz]:\n{tool_result[:2000]}"},
            ]
        else:
            retry_messages = [
                {"role": "system", "content": SYSTEM_PROMPT + "\n\n" + context},
                {"role": "user", "content": user_message},
            ]
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=retry_messages,
                temperature=0.3,
                max_tokens=2048,
            )
            return response.choices[0].message.content or "Yanıt üretilemedi."
        except Exception as e:
            logger.error("Fallback Groq hatası: %s", e)
            if tool_result:
                return self._format_tool_result_locally(user_message, tool_result)
            if "rate_limit" in str(e) or "429" in str(e):
                return "API kullanım limiti doldu. Lütfen birkaç dakika sonra tekrar deneyin."
            return "Bir hata oluştu, lütfen tekrar deneyin."

    @staticmethod
    def _normalize_turkish(text: str) -> str:
        replacements = {"ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u",
                        "Ç": "c", "Ğ": "g", "İ": "i", "Ö": "o", "Ş": "s", "Ü": "u"}
        for tr_char, ascii_char in replacements.items():
            text = text.replace(tr_char, ascii_char)
        return text.lower()

    _LOCATION_KEYWORDS = {
        "havuz": "Havuz kenarında deprem anında",
        "deniz": "Deniz kenarında deprem anında",
        "sahil": "Sahilde deprem anında",
        "araba": "Araç içinde deprem anında",
        "okul": "Okulda deprem anında",
        "metro": "Metroda deprem anında",
        "avm": "AVM'de deprem anında",
        "asansor": "Asansörde deprem anında",
        "mutfak": "Mutfakta deprem anında",
        "banyo": "Banyoda deprem anında",
        "apartman": "Apartmanda deprem anında",
        "ev": "Evde deprem anında",
        "disari": "Açık alanda deprem anında",
        "sokak": "Sokakta deprem anında",
        "ofis": "Ofiste deprem anında",
        "kat": "Yüksek katlı binada deprem anında",
    }

    _LOCATION_TIPS = {
        "havuz": [
            "Derhal havuzdan çıkın",
            "Cam çit ve duvarlardan uzak durun",
            "Açık alana geçin, bina girişlerinden uzaklaşın",
            "Havuz kenarındaki sert zeminlerde kayma riski var, dikkatli hareket edin",
            "Tsunami riski varsa yüksek yere çıkın",
        ],
        "deniz": [
            "Denizden hemen çıkın",
            "Sahilden uzaklaşıp yüksek bir alana gidin",
            "Tsunami uyarılarını takip edin",
            "En az 30 metre yüksekliğe veya 2 km içeriye kaçın",
            "Resmi uyarı gelene kadar sahile dönmeyin",
        ],
        "sahil": [
            "Sahilden derhal uzaklaşın, yüksek alana gidin",
            "Tsunami ilk dalgası küçük olabilir, aldanmayın",
            "Deniz çekiliyorsa bu tsunami habercisidir, hemen kaçın",
            "En az 2 saat boyunca sahile dönmeyin",
        ],
        "araba": [
            "Aracı yolun kenarına çekin ve durun",
            "Köprü, üst geçit ve tünel altından uzaklaşın",
            "Motor çalışır halde aracın içinde kalın",
            "Elektrik hatları veya direklerin yakınında park etmeyin",
            "Sarsıntı bitene kadar araçtan inmeyin",
        ],
        "okul": [
            "Sıralarının altına girin: ÇÖK-KAPAN-TUTUN",
            "Pencerelerden ve camlardan uzak durun",
            "Öğretmenin yönlendirmelerini bekleyin",
            "Sarsıntı bitince toplanma alanına çıkın",
            "Asansör kullanmayın, merdivenleri kullanın",
        ],
        "metro": [
            "Tutunma demirlerine sıkıca tutunun",
            "Kapılardan uzak durun, orta bölümde kalın",
            "Raylara kesinlikle inmeyin",
            "Metro görevlilerinin yönlendirmelerini bekleyin",
            "Panik yapmayın, itişmeden tahliye edin",
        ],
        "avm": [
            "Raflardan ve vitrinlerden uzaklaşın",
            "Kolon yanında ÇÖK-KAPAN-TUTUN pozisyonu alın",
            "Asansör kullanmayın",
            "Merdiven veya acil çıkışlara yönelin",
            "Cam kapı ve pencerelerden uzak durun",
        ],
        "asansor": [
            "Tüm kat düğmelerine basın",
            "İlk açılan katta inin",
            "Asansörde mahsur kalırsanız alarm düğmesine basın",
            "Kapıları zorla açmaya çalışmayın",
            "Sakin olun ve kurtarma ekibini bekleyin",
        ],
        "mutfak": [
            "Ocağı ve gazı hemen kapatın",
            "Bıçak, cam eşya ve sıcak tencerelerden uzaklaşın",
            "Sağlam bir masanın altına girin",
            "Buzdolabı devrilebilir, yanından uzak durun",
            "Sarsıntı bitince gaz kaçağı kontrolü yapın",
        ],
        "banyo": [
            "Küvet veya duş teknesi içinde çömelin",
            "Ayna ve cam raflardan uzak durun",
            "Başınızı kollarınızla koruyun",
            "Sarsıntı bitene kadar banyoda kalın, burası küçük ve güvenli bir alandır",
        ],
        "apartman": [
            "İç duvara yakın ÇÖK-KAPAN-TUTUN pozisyonu alın",
            "Pencere ve balkonlardan uzak durun",
            "Asansörü kesinlikle kullanmayın",
            "Sarsıntı bittikten sonra merdivenden tahliye edin",
            "Binayı terk ederken ayakkabı giyin, cam kırıkları olabilir",
        ],
        "kat": [
            "Yüksek katlarda sallanma daha fazla hissedilir, panik yapmayın",
            "İç duvara yakın pozisyon alın",
            "Pencere ve balkondan uzak durun",
            "Asansör kullanmayın, sarsıntı bitince merdivenle inin",
            "Eşyaların devrilmesine karşı dikkatli olun",
        ],
        "ev": [
            "ÇÖK-KAPAN-TUTUN pozisyonu alın",
            "Sağlam bir masa veya yatak yanına sığının",
            "Pencere, ayna ve ağır mobilyalardan uzak durun",
            "Gazı ve elektriği kapatın",
            "Sarsıntı bitince ayakkabı giyerek dışarı çıkın",
        ],
        "ofis": [
            "Masanızın altına girin, ÇÖK-KAPAN-TUTUN",
            "Bilgisayar monitörü ve raflardan uzak durun",
            "Asansör kullanmayın, merdivenden tahliye edin",
            "Acil çıkış yollarını takip edin",
            "Bina tahliye planına uygun hareket edin",
        ],
        "sokak": [
            "Binalardan, elektrik direklerinden ve ağaçlardan uzaklaşın",
            "Açık bir alana geçin",
            "Başınızı çanta veya kollarınızla koruyun",
            "Düşebilecek cam, sıva ve tabelalardan kaçının",
            "Köprü ve üst geçitlerin altında durmayın",
        ],
        "disari": [
            "Bina, direk ve ağaçlardan uzaklaşın",
            "Açık ve düz bir alanda çömelin",
            "Elektrik hatlarından uzak durun",
            "Başınızı koruyun ve sarsıntının bitmesini bekleyin",
        ],
    }

    def _format_tool_result_locally(self, user_message: str, tool_result: str) -> str:
        lower = self._normalize_turkish(user_message)

        matched_location = None
        matched_key = None
        for key, title in self._LOCATION_KEYWORDS.items():
            if key in lower:
                matched_location = title
                matched_key = key
                break

        if matched_key and matched_key in self._LOCATION_TIPS:
            tips = self._LOCATION_TIPS[matched_key]
            lines = [f"**{matched_location}** yapmanız gerekenler:\n"]
            for i, tip in enumerate(tips, 1):
                lines.append(f"{i}. {tip}")
            lines.append("\n⚠️ *Genel kural: ÇÖK-KAPAN-TUTUN! Sarsıntı tamamen bitene kadar güvenli pozisyonunuzu koruyun.*")
            return "\n".join(lines)

        items = tool_result.split("\n")
        content_items = [item for item in items if item.strip() and not item.startswith("=")]

        if len(content_items) > 1:
            title = content_items[0] if not content_items[0][0].isdigit() else "Deprem Güvenlik Bilgileri"
            numbered = [item for item in content_items if item.strip() and item[0:1].isdigit()]
            relevant = []
            for item in numbered:
                item_lower = item.lower()
                if any(w in item_lower for w in lower.split() if len(w) > 3):
                    relevant.append(item)

            if relevant:
                lines = [f"**{title}** — sorunuzla ilgili bilgiler:\n"]
                lines.extend(relevant[:8])
                return "\n".join(lines)

            lines = [f"**{title}**\n"]
            lines.extend(numbered[:8])
            return "\n".join(lines)

        return "Deprem güvenliği hakkında bilgi almak için lütfen sorunuzu biraz daha detaylı yazın."

    _DIRECT_INTENTS = {"emergency_plan", "calculation", "education"}

    def run(self, user_message: str, lat: float = None, lon: float = None) -> dict:
        thinking_steps = []
        tools_used = []
        final_response = "Yanıt üretilemedi."

        intent = self.intent_classifier.classify(user_message)

        if intent in self._DIRECT_INTENTS:
            messages = []
            final_response = self._fallback_with_manual_tool(
                messages, intent, user_message, lat, lon, thinking_steps, tools_used
            )
            try:
                self.interaction_memory.save_interaction(user_message, final_response, tools_used, intent)
            except Exception as e:
                logger.error("Etkileşim kayıt hatası: %s", e)
            return {
                "response": final_response,
                "thinking_steps": thinking_steps,
                "tools_used": list(set(tools_used)),
                "intent": intent,
            }

        context = self._build_context()
        if lat and lon:
            context += f"\nKullanıcı konumu: {lat}, {lon}"

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT + "\n\n" + context},
            {"role": "user", "content": user_message},
        ]

        for turn in range(self.max_turns):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=self.tool_definitions,
                    tool_choice="auto",
                    temperature=0.3,
                    max_tokens=2048,
                )
            except Exception as e:
                error_str = str(e)
                if "tool_use_failed" in error_str or "400" in error_str:
                    logger.warning("Groq hatası (%s), fallback deneniyor", error_str[:100])
                    final_response = self._fallback_with_manual_tool(messages, intent, user_message, lat, lon, thinking_steps, tools_used)
                    break
                logger.error("Groq API hatası: %s", e)
                final_response = self._fallback_with_manual_tool(messages, intent, user_message, lat, lon, thinking_steps, tools_used)
                break

            choice = response.choices[0]

            if choice.finish_reason == "stop" or not choice.message.tool_calls:
                final_response = choice.message.content or "Yanıt üretilemedi."
                break

            messages.append(choice.message)

            for tool_call in choice.message.tool_calls:
                tool_name = tool_call.function.name
                try:
                    arguments = json.loads(tool_call.function.arguments)
                except Exception:
                    arguments = {}

                thinking_steps.append({
                    "step": len(thinking_steps) + 1,
                    "action": "tool_call",
                    "tool": tool_name,
                    "arguments": arguments,
                })
                tools_used.append(tool_name)

                tool_result = self._execute_tool(tool_name, arguments)

                thinking_steps.append({
                    "step": len(thinking_steps) + 1,
                    "action": "tool_result",
                    "tool": tool_name,
                    "result_preview": tool_result[:200] + "..." if len(tool_result) > 200 else tool_result,
                })

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result,
                })
        else:
            final_response = "İşlem çok uzun sürdü, lütfen sorunuzu basitleştirin."

        try:
            self.interaction_memory.save_interaction(user_message, final_response, tools_used, intent)
        except Exception as e:
            logger.error("Etkileşim kayıt hatası: %s", e)

        return {
            "response": final_response,
            "thinking_steps": thinking_steps,
            "tools_used": list(set(tools_used)),
            "intent": intent,
        }

    async def run_stream(self, user_message: str, lat: float = None, lon: float = None):
        thinking_steps = []
        tools_used = []
        final_response = "Yanıt üretilemedi."

        intent = self.intent_classifier.classify(user_message)

        yield {"event": "thinking", "data": json.dumps({"step": 1, "action": "intent", "intent": intent}, ensure_ascii=False)}

        if intent in self._DIRECT_INTENTS:
            messages = []
            final_response = self._fallback_with_manual_tool(
                messages, intent, user_message, lat, lon, thinking_steps, tools_used
            )
            for step in thinking_steps:
                yield {"event": "thinking", "data": json.dumps(step, ensure_ascii=False)}
            try:
                self.interaction_memory.save_interaction(user_message, final_response, tools_used, intent)
            except Exception as e:
                logger.error("Etkileşim kayıt hatası: %s", e)
            yield {
                "event": "response",
                "data": json.dumps({
                    "response": final_response,
                    "tools_used": list(set(tools_used)),
                    "intent": intent,
                }, ensure_ascii=False),
            }
            return

        context = self._build_context()
        if lat and lon:
            context += f"\nKullanıcı konumu: {lat}, {lon}"

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT + "\n\n" + context},
            {"role": "user", "content": user_message},
        ]

        for turn in range(self.max_turns):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=self.tool_definitions,
                    tool_choice="auto",
                    temperature=0.3,
                    max_tokens=2048,
                )
            except Exception as e:
                error_str = str(e)
                logger.warning("Stream: Groq hatası (%s), fallback deneniyor", error_str[:100])
                final_response = self._fallback_with_manual_tool(messages, intent, user_message, lat, lon, thinking_steps, tools_used)
                break

            choice = response.choices[0]

            if choice.finish_reason == "stop" or not choice.message.tool_calls:
                final_response = choice.message.content or "Yanıt üretilemedi."
                break

            messages.append(choice.message)

            for tool_call in choice.message.tool_calls:
                tool_name = tool_call.function.name
                try:
                    arguments = json.loads(tool_call.function.arguments)
                except Exception:
                    arguments = {}

                step = {
                    "step": len(thinking_steps) + 1,
                    "action": "tool_call",
                    "tool": tool_name,
                    "arguments": arguments,
                }
                thinking_steps.append(step)
                tools_used.append(tool_name)

                yield {"event": "thinking", "data": json.dumps(step, ensure_ascii=False)}

                tool_result = self._execute_tool(tool_name, arguments)

                result_step = {
                    "step": len(thinking_steps) + 1,
                    "action": "tool_result",
                    "tool": tool_name,
                    "result_preview": tool_result[:200] + "..." if len(tool_result) > 200 else tool_result,
                }
                thinking_steps.append(result_step)

                yield {"event": "thinking", "data": json.dumps(result_step, ensure_ascii=False)}

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result,
                })
        else:
            final_response = "İşlem çok uzun sürdü, lütfen sorunuzu basitleştirin."

        try:
            self.interaction_memory.save_interaction(user_message, final_response, tools_used, intent)
        except Exception as e:
            logger.error("Etkileşim kayıt hatası: %s", e)

        yield {
            "event": "response",
            "data": json.dumps({
                "response": final_response,
                "tools_used": list(set(tools_used)),
                "intent": intent,
            }, ensure_ascii=False),
        }
