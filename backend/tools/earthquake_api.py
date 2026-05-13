"""
Deprem veri API'si.
Kandilli Rasathanesi'nden gerçek zamanlı deprem verilerini çeker.
"""

import logging
import time
from datetime import datetime, timedelta

import requests
from bs4 import BeautifulSoup
from geopy.distance import distance as geo_distance

logger = logging.getLogger(__name__)


class EarthquakeAPI:

    CACHE_DURATION = 60

    FAULT_LINE_COORDS = [
        (40.7, 30.4),
        (40.8, 32.0),
        (40.6, 36.0),
        (40.0, 39.0),
        (39.9, 41.0),
    ]

    def __init__(self):
        self._cache: list[dict] | None = None
        self._cache_time: float | None = None

    def _fetch_earthquakes(self) -> list[dict]:
        now = time.time()
        if self._cache is not None and self._cache_time is not None:
            if now - self._cache_time < self.CACHE_DURATION:
                return self._cache

        try:
            url = "http://www.koeri.boun.edu.tr/scripts/lst0.asp"
            resp = requests.get(url, timeout=15)
            resp.encoding = "ISO-8859-9"
            soup = BeautifulSoup(resp.text, "html.parser")
            pre = soup.find("pre")
            if not pre:
                logger.error("Kandilli sayfasında <pre> tag'i bulunamadı")
                return self._cache or []

            lines = pre.get_text().splitlines()
            earthquakes = []

            header_passed = False
            for line in lines:
                if "------" in line:
                    header_passed = True
                    continue
                if not header_passed or len(line) < 70:
                    continue

                try:
                    date_str = line[0:10].strip()
                    time_str = line[11:19].strip()
                    lat = float(line[21:28].strip())
                    lon = float(line[31:38].strip())
                    depth = float(line[38:50].strip())

                    ml_str = line[60:64].strip()
                    if ml_str == "-.-":
                        md_str = line[55:59].strip()
                        mw_str = line[65:69].strip()
                        if md_str != "-.-":
                            magnitude = float(md_str)
                        elif mw_str != "-.-":
                            magnitude = float(mw_str)
                        else:
                            continue
                    else:
                        magnitude = float(ml_str)

                    location = line[70:].strip()
                    for suffix in ("İlksel", "REVIZE"):
                        if location.endswith(suffix):
                            location = location[:-len(suffix)].strip()

                    earthquakes.append({
                        "date": date_str,
                        "time": time_str,
                        "latitude": lat,
                        "longitude": lon,
                        "depth_km": depth,
                        "magnitude": magnitude,
                        "location": location,
                    })
                except (ValueError, IndexError):
                    continue

            self._cache = earthquakes
            self._cache_time = now
            logger.info("Kandilli'den %d deprem verisi çekildi", len(earthquakes))
            return earthquakes

        except Exception as e:
            logger.error("Deprem verisi çekilirken hata: %s", e)
            return self._cache or []

    def get_recent_earthquakes(self, hours: int = 24) -> list[dict]:
        try:
            all_quakes = self._fetch_earthquakes()
            cutoff = datetime.now() - timedelta(hours=hours)

            filtered = []
            for eq in all_quakes:
                try:
                    eq_dt = datetime.strptime(f"{eq['date']} {eq['time']}", "%Y.%m.%d %H:%M:%S")
                    if eq_dt >= cutoff:
                        filtered.append(eq)
                except ValueError:
                    continue

            filtered.sort(key=lambda x: f"{x['date']} {x['time']}", reverse=True)
            return filtered

        except Exception as e:
            logger.error("Son depremler getirilirken hata: %s", e)
            return []

    def get_earthquakes_near_location(self, lat: float, lon: float,
                                      radius_km: float = 100, hours: int = 72) -> list[dict]:
        try:
            quakes = self.get_recent_earthquakes(hours=hours)
            results = []
            for eq in quakes:
                dist = geo_distance((lat, lon), (eq["latitude"], eq["longitude"])).km
                if dist <= radius_km:
                    entry = dict(eq)
                    entry["distance_km"] = round(dist, 1)
                    results.append(entry)

            results.sort(key=lambda x: x["distance_km"])
            return results

        except Exception as e:
            logger.error("Yakın depremler hesaplanırken hata: %s", e)
            return []

    def calculate_risk_score(self, lat: float, lon: float) -> dict:
        try:
            nearby = self.get_earthquakes_near_location(lat, lon, radius_km=100, hours=72)
            count = len(nearby)

            if count == 0:
                avg_mag = 0
            else:
                avg_mag = sum(eq["magnitude"] for eq in nearby) / count

            raw_score = count * avg_mag
            score = min(10, max(1, round(raw_score / 3)))

            fault_proximity = False
            for flat, flon in self.FAULT_LINE_COORDS:
                if geo_distance((lat, lon), (flat, flon)).km < 50:
                    fault_proximity = True
                    score = min(10, score + 3)
                    break

            if score <= 3:
                level, color = "düşük", "green"
            elif score <= 6:
                level, color = "orta", "yellow"
            elif score <= 8:
                level, color = "yüksek", "orange"
            else:
                level, color = "çok yüksek", "red"

            parts = [f"Son 72 saatte 100 km içinde {count} deprem kaydedildi."]
            if count > 0:
                parts.append(f"Ortalama büyüklük: {avg_mag:.1f}")
            if fault_proximity:
                parts.append("Kuzey Anadolu Fay Hattı'na yakın konum.")

            return {
                "score": score,
                "level": level,
                "level_color": color,
                "explanation": " ".join(parts),
                "nearby_count": count,
                "fault_line_proximity": fault_proximity,
            }

        except Exception as e:
            logger.error("Risk skoru hesaplanırken hata: %s", e)
            return {
                "score": 0,
                "level": "hesaplanamadı",
                "level_color": "gray",
                "explanation": "Risk skoru hesaplanamadı.",
                "nearby_count": 0,
                "fault_line_proximity": False,
            }

    def format_earthquake_text(self, earthquakes: list[dict]) -> str:
        if not earthquakes:
            return "Son dönemde kayda değer deprem kaydedilmedi."

        lines = []
        for eq in earthquakes:
            dist_info = ""
            if "distance_km" in eq:
                dist_info = f" ({eq['distance_km']} km uzaklıkta)"
            lines.append(
                f"📍 {eq['magnitude']} büyüklüğünde deprem - {eq['location']} "
                f"({eq['depth_km']:.0f} km derinlik) - "
                f"{eq['date']} {eq['time']}{dist_info}"
            )
        return "\n".join(lines)
