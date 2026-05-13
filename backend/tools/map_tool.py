import logging
import time

import requests
from geopy.distance import distance as geo_distance

logger = logging.getLogger(__name__)

PLACE_TYPE_MAP = {
    "hospital": ('amenity', 'hospital'),
    "pharmacy": ('amenity', 'pharmacy'),
    "fire_station": ('amenity', 'fire_station'),
    "police": ('amenity', 'police'),
}

PLACE_TYPE_NAMES_TR = {
    "hospital": "Hastane",
    "pharmacy": "Eczane",
    "fire_station": "İtfaiye",
    "police": "Polis",
    "shelter": "Sığınak",
}

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
HEADERS = {"User-Agent": "AfetHazirAI/1.0", "Accept": "*/*"}


class MapTool:

    CACHE_DURATION = 600

    def __init__(self):
        self._cache: dict[str, tuple[float, list[dict]]] = {}

    def _cache_key(self, lat: float, lon: float, place_type: str) -> str:
        return f"{round(lat, 3)}_{round(lon, 3)}_{place_type}"

    def find_nearby_places(self, lat: float, lon: float, place_type: str,
                           radius_m: int = 5000) -> list[dict]:
        key = self._cache_key(lat, lon, place_type)
        now = time.time()
        if key in self._cache:
            cached_time, cached_data = self._cache[key]
            if now - cached_time < self.CACHE_DURATION:
                return cached_data

        try:
            if place_type == "shelter":
                query = (
                    f'[out:json][timeout:10];'
                    f'('
                    f'node["tourism"="camp_site"](around:{radius_m},{lat},{lon});'
                    f'way["tourism"="camp_site"](around:{radius_m},{lat},{lon});'
                    f'node["emergency"="assembly_point"](around:{radius_m},{lat},{lon});'
                    f'way["emergency"="assembly_point"](around:{radius_m},{lat},{lon});'
                    f');'
                    f'out center;'
                )
            elif place_type in PLACE_TYPE_MAP:
                tag_key, tag_val = PLACE_TYPE_MAP[place_type]
                query = (
                    f'[out:json][timeout:10];'
                    f'('
                    f'node["{tag_key}"="{tag_val}"](around:{radius_m},{lat},{lon});'
                    f'way["{tag_key}"="{tag_val}"](around:{radius_m},{lat},{lon});'
                    f');'
                    f'out center;'
                )
            else:
                logger.warning("Bilinmeyen yer tipi: %s", place_type)
                return []

            for attempt in range(3):
                try:
                    resp = requests.get(OVERPASS_URL, params={"data": query}, headers=HEADERS, timeout=15)
                    if resp.status_code == 429:
                        wait = 5 * (attempt + 1)
                        logger.warning("Overpass 429, %d saniye bekleniyor...", wait)
                        time.sleep(wait)
                        continue
                    resp.raise_for_status()
                    break
                except requests.exceptions.HTTPError as he:
                    if "429" in str(he) and attempt < 2:
                        time.sleep(5 * (attempt + 1))
                        continue
                    raise
            else:
                logger.error("Overpass API 3 denemeden sonra başarısız (%s)", place_type)
                return self._cache.get(key, (0, []))[1]

            data = resp.json()
            type_name = PLACE_TYPE_NAMES_TR.get(place_type, place_type)
            results = []
            for el in data.get("elements", []):
                if "center" in el:
                    p_lat = el["center"]["lat"]
                    p_lon = el["center"]["lon"]
                else:
                    p_lat = el.get("lat")
                    p_lon = el.get("lon")

                if p_lat is None or p_lon is None:
                    continue

                tags = el.get("tags", {})
                name = tags.get("name", f"İsimsiz {type_name}")
                dist_m = geo_distance((lat, lon), (p_lat, p_lon)).meters

                results.append({
                    "name": name,
                    "lat": p_lat,
                    "lon": p_lon,
                    "distance_m": round(dist_m, 1),
                    "walking_time": self.calculate_walking_time(dist_m),
                    "type": place_type,
                })

            results.sort(key=lambda x: x["distance_m"])
            self._cache[key] = (now, results)
            return results

        except Exception as e:
            logger.error("Yakın yerler aranırken hata (%s): %s", place_type, e)
            return self._cache.get(key, (0, []))[1]

    def find_emergency_points(self, lat: float, lon: float) -> dict:
        result = {}
        for ptype, key in [("hospital", "hospitals"), ("pharmacy", "pharmacies"), ("fire_station", "fire_stations")]:
            places = self.find_nearby_places(lat, lon, ptype)
            result[key] = places[:5]
            time.sleep(3)
        return result

    def calculate_walking_time(self, distance_m: float) -> str:
        speed_m_per_min = 4000 / 60
        minutes = distance_m / speed_m_per_min
        if minutes < 60:
            return f"yaklaşık {round(minutes)} dakika"
        hours = int(minutes // 60)
        remaining = round(minutes % 60)
        if remaining == 0:
            return f"yaklaşık {hours} saat"
        return f"yaklaşık {hours} saat {remaining} dakika"

    def format_map_data(self, places: dict) -> dict:
        icon_map = {
            "hospital": "hospital",
            "pharmacy": "pharmacy",
            "fire_station": "fire",
            "police": "shield",
            "shelter": "tent",
        }
        markers = []
        for category_places in places.values():
            for p in category_places:
                markers.append({
                    "lat": p["lat"],
                    "lon": p["lon"],
                    "name": p["name"],
                    "type": p["type"],
                    "icon_type": icon_map.get(p["type"], "default"),
                    "distance_m": p["distance_m"],
                    "walking_time": p["walking_time"],
                })
        return {"markers": markers}

    def format_places_text(self, emergency_points: dict) -> str:
        sections = {
            "hospitals": ("🏥", "En yakın hastaneler"),
            "pharmacies": ("💊", "En yakın eczaneler"),
            "fire_stations": ("🚒", "En yakın itfaiye istasyonları"),
        }
        lines = []
        for key, (emoji, title) in sections.items():
            places = emergency_points.get(key, [])
            lines.append(f"{emoji} {title}:")
            if not places:
                lines.append("  Yakında bulunamadı.")
            else:
                for i, p in enumerate(places, 1):
                    km = p["distance_m"] / 1000
                    lines.append(f"  {i}. {p['name']} - {km:.1f} km ({p['walking_time']})")
            lines.append("")
        return "\n".join(lines)
