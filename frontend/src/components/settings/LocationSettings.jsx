import { useState } from "react";
import { MapContainer, TileLayer, Marker, useMapEvents } from "react-leaflet";
import { MapPin, Crosshair, Loader2, Save } from "lucide-react";
import { useToast, Toast } from "./Toast";
import "leaflet/dist/leaflet.css";
import L from "leaflet";

const DEFAULT_LAT = 40.694;
const DEFAULT_LON = 30.4358;

const redIcon = new L.Icon({
  iconUrl: "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png",
  shadowUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

function ClickHandler({ onSelect }) {
  useMapEvents({
    click(e) {
      onSelect(e.latlng.lat, e.latlng.lng);
    },
  });
  return null;
}

function getStored() {
  try {
    const s = localStorage.getItem("userLocation");
    if (s) return JSON.parse(s);
  } catch {}
  return null;
}

export default function LocationSettings() {
  const stored = getStored();
  const [lat, setLat] = useState(stored?.lat || DEFAULT_LAT);
  const [lon, setLon] = useState(stored?.lon || DEFAULT_LON);
  const [locating, setLocating] = useState(false);
  const { toast, show } = useToast();

  function handleSelect(newLat, newLon) {
    setLat(Math.round(newLat * 10000) / 10000);
    setLon(Math.round(newLon * 10000) / 10000);
  }

  function handleSave() {
    localStorage.setItem("userLocation", JSON.stringify({ lat, lon }));
    show("Konum kaydedildi");
  }

  function handleGeolocate() {
    if (!navigator.geolocation) {
      show("Tarayıcınız konum desteklemiyor", "error");
      return;
    }
    setLocating(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        handleSelect(pos.coords.latitude, pos.coords.longitude);
        setLocating(false);
        show("Konumunuz alındı");
      },
      () => {
        setLocating(false);
        show("Konum alınamadı", "error");
      },
      { timeout: 10000 }
    );
  }

  return (
    <div>
      <Toast toast={toast} />

      <div className="card p-0! overflow-hidden mb-4">
        <div className="h-[300px]">
          <MapContainer
            center={[lat, lon]}
            zoom={12}
            className="h-full w-full"
            key={`${lat}-${lon}`}
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            <Marker position={[lat, lon]} icon={redIcon} />
            <ClickHandler onSelect={handleSelect} />
          </MapContainer>
        </div>
      </div>

      <div className="card mb-4">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-full flex items-center justify-center" style={{ background: "var(--red-glow)" }}>
            <MapPin size={14} style={{ color: "var(--red-alert)" }} />
          </div>
          <div className="flex items-center gap-4 text-sm font-data" style={{ color: "var(--text-secondary)" }}>
            <span>Enlem: <strong style={{ color: "var(--text-primary)" }}>{lat}</strong></span>
            <span style={{ color: "var(--border-default)" }}>|</span>
            <span>Boylam: <strong style={{ color: "var(--text-primary)" }}>{lon}</strong></span>
          </div>
        </div>
      </div>

      <div className="flex gap-3">
        <button
          onClick={handleGeolocate}
          disabled={locating}
          className="btn-secondary flex items-center gap-2"
        >
          {locating ? <Loader2 size={14} className="animate-spin" /> : <Crosshair size={14} />}
          Tarayıcı Konumumu Kullan
        </button>
        <button onClick={handleSave} className="btn-primary flex items-center gap-2">
          <Save size={14} />
          Kaydet
        </button>
      </div>
    </div>
  );
}
