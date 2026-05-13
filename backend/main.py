"""
AfetHazır AI - Ana uygulama giriş noktası.
Tüm API endpointlerini, middleware'leri ve startup mantığını barındırır.
"""

import json
import logging
import os
import random
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sse_starlette.sse import EventSourceResponse

from memory.database import init_db
from memory.profile_memory import FamilyProfileMemory
from memory.state_memory import BagStateMemory
from memory.interaction_memory import InteractionMemory
from agent.orchestrator import AgentOrchestrator
from tools.earthquake_api import EarthquakeAPI
from tools.map_tool import MapTool
from tools.calculator import SurvivalCalculator
from models.schemas import ChatMessage, FamilyMember, EmergencyContact, BagItem, DrillEvaluation

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

orchestrator: AgentOrchestrator = None
profile_memory: FamilyProfileMemory = None
state_memory: BagStateMemory = None
interaction_memory: InteractionMemory = None
earthquake_api: EarthquakeAPI = None
map_tool: MapTool = None
calculator: SurvivalCalculator = None

DRILL_SCENARIOS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "drill_scenarios.json")
GENERATED_DIR = os.path.join(os.path.dirname(__file__), "generated")


@asynccontextmanager
async def lifespan(app: FastAPI):
    global orchestrator, profile_memory, state_memory, interaction_memory
    global earthquake_api, map_tool, calculator

    init_db()
    orchestrator = AgentOrchestrator()
    profile_memory = orchestrator.profile_memory
    state_memory = orchestrator.state_memory
    interaction_memory = orchestrator.interaction_memory
    earthquake_api = orchestrator.earthquake_api
    map_tool = orchestrator.map_tool
    calculator = orchestrator.calculator
    logger.info("AfetHazır AI başlatıldı")
    yield


app = FastAPI(title="AfetHazır AI", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ──────────────────── GENEL ────────────────────


@app.get("/")
async def root():
    return {"message": "AfetHazır AI çalışıyor", "version": "1.0.0"}


# ──────────────────── CHAT ────────────────────


@app.post("/api/chat")
async def chat(body: ChatMessage):
    try:
        logger.info("Chat isteği: %s", body.message[:80])
        result = orchestrator.run(body.message, body.lat, body.lon)
        return result
    except Exception as e:
        logger.error("Chat hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/chat/stream")
async def chat_stream(
    message: str = Query(...),
    lat: float = Query(None),
    lon: float = Query(None),
):
    logger.info("Stream isteği: %s", message[:80])

    async def event_generator():
        try:
            async for step in orchestrator.run_stream(message, lat, lon):
                yield {"event": step["event"], "data": step["data"]}
        except Exception as e:
            logger.error("Stream hatası: %s", e)
            yield {"event": "error", "data": json.dumps({"error": str(e)}, ensure_ascii=False)}

    return EventSourceResponse(event_generator())


# ──────────────────── AİLE ────────────────────


@app.get("/api/family")
async def get_family():
    try:
        return {
            "members": profile_memory.get_all_members(),
            "contacts": profile_memory.get_emergency_contacts(),
            "summary": profile_memory.get_family_summary(),
        }
    except Exception as e:
        logger.error("Aile bilgisi hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/family/member")
async def add_member(member: FamilyMember):
    try:
        result = profile_memory.add_member(**member.model_dump())
        logger.info("Aile üyesi eklendi: %s", member.name)
        return {"success": True, "member": result}
    except Exception as e:
        logger.error("Üye ekleme hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/family/member/{member_id}")
async def update_member(member_id: int, body: dict):
    try:
        result = profile_memory.update_member(member_id, **body)
        if not result:
            raise HTTPException(status_code=404, detail="Üye bulunamadı")
        logger.info("Aile üyesi güncellendi: id=%d", member_id)
        return {"success": True, "member": result}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Üye güncelleme hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/family/member/{member_id}")
async def delete_member(member_id: int):
    try:
        deleted = profile_memory.delete_member(member_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Üye bulunamadı")
        logger.info("Aile üyesi silindi: id=%d", member_id)
        return {"success": True}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Üye silme hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/family/contact")
async def add_contact(contact: EmergencyContact):
    try:
        result = profile_memory.add_emergency_contact(**contact.model_dump())
        logger.info("Acil kişi eklendi: %s", contact.name)
        return {"success": True, "contact": result}
    except Exception as e:
        logger.error("Kişi ekleme hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/family/contact/{contact_id}")
async def delete_contact(contact_id: int):
    try:
        deleted = profile_memory.delete_emergency_contact(contact_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Kişi bulunamadı")
        logger.info("Acil kişi silindi: id=%d", contact_id)
        return {"success": True}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Kişi silme hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


# ──────────────────── ÇANTA ────────────────────


@app.get("/api/bag")
async def get_bag():
    try:
        return {
            "items": state_memory.get_all_items(),
            "completion_percentage": state_memory.get_bag_completion_percentage(),
            "expiring_items": state_memory.get_expiring_items(30),
        }
    except Exception as e:
        logger.error("Çanta bilgisi hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/bag/item")
async def add_bag_item(item: BagItem):
    try:
        result = state_memory.add_item(
            item_name=item.item_name,
            category=item.category,
            quantity=item.quantity,
            unit=item.unit,
            expiry_date=item.expiry_date,
        )
        logger.info("Çanta öğesi eklendi: %s", item.item_name)
        return {"success": True, "item": result}
    except Exception as e:
        logger.error("Öğe ekleme hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/bag/item/{item_id}")
async def update_bag_item(item_id: int, body: dict):
    try:
        result = state_memory.update_item(item_id, **body)
        if not result:
            raise HTTPException(status_code=404, detail="Öğe bulunamadı")
        logger.info("Çanta öğesi güncellendi: id=%d", item_id)
        return {"success": True, "item": result}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Öğe güncelleme hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/bag/item/{item_id}/check")
async def check_bag_item(item_id: int):
    try:
        result = state_memory.mark_checked(item_id)
        if not result:
            raise HTTPException(status_code=404, detail="Öğe bulunamadı")
        logger.info("Çanta öğesi kontrol edildi: id=%d", item_id)
        return {"success": True, "item": result}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Öğe kontrol hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/bag/item/{item_id}/available")
async def set_bag_item_available(item_id: int, available: bool = Query(True)):
    try:
        result = state_memory.mark_available(item_id, available)
        if not result:
            raise HTTPException(status_code=404, detail="Öğe bulunamadı")
        logger.info("Çanta öğesi durumu güncellendi: id=%d, available=%s", item_id, available)
        return {"success": True, "item": result}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Öğe durum hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/bag/item/{item_id}")
async def delete_bag_item(item_id: int):
    try:
        deleted = state_memory.remove_item(item_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Öğe bulunamadı")
        logger.info("Çanta öğesi silindi: id=%d", item_id)
        return {"success": True}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Öğe silme hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/bag/expiring")
async def get_expiring_items():
    try:
        return {"items": state_memory.get_expiring_items(30)}
    except Exception as e:
        logger.error("Son kullanma tarihi hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


# ──────────────────── DEPREM ────────────────────


@app.get("/api/earthquakes")
async def get_earthquakes(hours: int = Query(24)):
    try:
        quakes = earthquake_api.get_recent_earthquakes(hours)
        logger.info("Deprem verisi: %d sonuç (%d saat)", len(quakes), hours)
        return {"earthquakes": quakes}
    except Exception as e:
        logger.error("Deprem verisi hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/earthquakes/nearby")
async def get_nearby_earthquakes(
    lat: float = Query(...),
    lon: float = Query(...),
    radius_km: float = Query(100),
):
    try:
        quakes = earthquake_api.get_earthquakes_near_location(lat, lon, radius_km)
        logger.info("Yakın depremler: %d sonuç (%.1f km)", len(quakes), radius_km)
        return {"earthquakes": quakes}
    except Exception as e:
        logger.error("Yakın deprem hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/risk")
async def get_risk_score(lat: float = Query(...), lon: float = Query(...)):
    try:
        score = earthquake_api.calculate_risk_score(lat, lon)
        logger.info("Risk skoru: lat=%.2f, lon=%.2f -> %d", lat, lon, score["score"])
        return score
    except Exception as e:
        logger.error("Risk skoru hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


# ──────────────────── HARİTA ────────────────────


@app.get("/api/emergency-points")
async def get_emergency_points(lat: float = Query(...), lon: float = Query(...)):
    try:
        points = map_tool.find_emergency_points(lat, lon)
        logger.info("Acil noktalar: lat=%.2f, lon=%.2f", lat, lon)
        return points
    except Exception as e:
        logger.error("Acil nokta hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


# ──────────────────── BELGE ────────────────────


@app.post("/api/generate-plan")
async def generate_plan(body: dict):
    try:
        lat = body.get("lat")
        lon = body.get("lon")
        if lat is None or lon is None:
            raise HTTPException(status_code=400, detail="lat ve lon gerekli")

        members = profile_memory.get_all_members()
        if not members:
            raise HTTPException(status_code=400, detail="Önce aile üyesi ekleyin")

        family_data = {
            "members": members,
            "emergency_contacts": profile_memory.get_emergency_contacts(),
        }
        emergency_points = map_tool.find_emergency_points(lat, lon)
        survival_report = calculator.calculate_full_report(members)

        filepath = orchestrator.document_gen.generate_emergency_plan_pdf(
            family_data, emergency_points, survival_report
        )
        filename = os.path.basename(filepath)
        logger.info("Plan PDF oluşturuldu: %s", filename)
        return {"success": True, "filename": filename, "download_url": f"/api/download/{filename}"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Plan oluşturma hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/download/{filename}")
async def download_file(filename: str):
    filepath = os.path.join(GENERATED_DIR, filename)
    if not os.path.isfile(filepath):
        raise HTTPException(status_code=404, detail="Dosya bulunamadı")
    logger.info("Dosya indirme: %s", filename)
    return FileResponse(filepath, filename=filename)


# ──────────────────── TATBİKAT ────────────────────


def _load_scenarios() -> list[dict]:
    with open(DRILL_SCENARIOS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/api/drill/random")
async def get_random_drill():
    try:
        scenarios = _load_scenarios()
        scenario = random.choice(scenarios)
        logger.info("Tatbikat senaryosu: %s", scenario["id"])
        return scenario
    except Exception as e:
        logger.error("Tatbikat hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/drill/evaluate")
async def evaluate_drill(body: DrillEvaluation):
    try:
        scenarios = _load_scenarios()
        scenario = next((s for s in scenarios if s["id"] == body.scenario_id), None)
        if not scenario:
            raise HTTPException(status_code=404, detail="Senaryo bulunamadı")

        prompt = (
            f"Senaryo: {scenario['title']} - {scenario['description']}\n"
            f"Doğru aksiyonlar: {json.dumps(scenario['correct_actions'], ensure_ascii=False)}\n"
            f"Yaygın hatalar: {json.dumps(scenario['common_mistakes'], ensure_ascii=False)}\n"
            f"Kullanıcının aksiyonları: {json.dumps(body.user_actions, ensure_ascii=False)}\n\n"
            "Bu kullanıcının performansını 100 üzerinden puanla. "
            "Kısa ve net Türkçe geri bildirim ver. "
            "JSON formatında yanıt ver: {\"score\": int, \"feedback\": str}"
        )

        response = orchestrator.client.chat.completions.create(
            model=orchestrator.model,
            messages=[
                {"role": "system", "content": "Sen bir deprem tatbikat değerlendiricisisin. JSON formatında yanıt ver."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=512,
        )

        content = response.choices[0].message.content
        try:
            start = content.index("{")
            end = content.rindex("}") + 1
            eval_result = json.loads(content[start:end])
        except (ValueError, json.JSONDecodeError):
            eval_result = {"score": 50, "feedback": content}

        logger.info("Tatbikat değerlendirme: senaryo=%s, skor=%d", body.scenario_id, eval_result.get("score", 0))
        return {
            "score": eval_result.get("score", 0),
            "feedback": eval_result.get("feedback", ""),
            "correct_actions": scenario["correct_actions"],
            "user_actions": body.user_actions,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Tatbikat değerlendirme hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


# ──────────────────── HESAPLAMA ────────────────────


@app.get("/api/calculate")
async def calculate_needs():
    try:
        members = profile_memory.get_all_members()
        if not members:
            raise HTTPException(status_code=400, detail="Önce aile üyesi ekleyin")
        report = calculator.calculate_full_report(members)
        logger.info("Hesaplama yapıldı: %d kişi", len(members))
        return report
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Hesaplama hatası: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
