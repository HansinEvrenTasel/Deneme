import { useState, useEffect } from "react";
import { getFamily, getBag, getEarthquakes, getRiskScore } from "../utils/api";
import FamilySummary from "../components/dashboard/FamilySummary";
import BagStatus from "../components/dashboard/BagStatus";
import RecentQuakes from "../components/dashboard/RecentQuakes";
import RiskGauge from "../components/dashboard/RiskGauge";
import ReadinessScore from "../components/dashboard/ReadinessScore";
import QuickDashActions from "../components/dashboard/QuickDashActions";

const DEFAULT_LAT = 40.694;
const DEFAULT_LON = 30.4358;

function getUserLocation() {
  try {
    const s = localStorage.getItem("userLocation");
    if (s) {
      const loc = JSON.parse(s);
      return { lat: loc.lat || DEFAULT_LAT, lon: loc.lon || DEFAULT_LON };
    }
  } catch {}
  return { lat: DEFAULT_LAT, lon: DEFAULT_LON };
}

function SkeletonCard({ i }) {
  return (
    <div
      className="rounded-2xl p-5 animate-fade-up"
      style={{ background: "var(--bg-secondary)", border: "1px solid var(--border-default)", animationDelay: `${i * 75}ms` }}
    >
      <div className="h-4 w-32 rounded skeleton mb-4" />
      <div className="h-24 rounded-lg skeleton" />
    </div>
  );
}

function DashHeader() {
  const [time, setTime] = useState(new Date());
  useEffect(() => {
    const id = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(id);
  }, []);

  return (
    <div className="flex items-center justify-between mb-6">
      <div>
        <h1 className="text-xl font-heading font-bold" style={{ color: "var(--text-primary)" }}>
          Kontrol Paneli
        </h1>
        <div className="h-0.5 w-12 rounded-full mt-2" style={{ background: "var(--red-alert)" }} />
      </div>
      <div className="flex items-center gap-3">
        <span className="text-xs font-data" style={{ color: "var(--text-muted)" }}>
          {time.toLocaleDateString("tr-TR")} {time.toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" })}
        </span>
        <div className="flex items-center gap-1.5">
          <span className="w-2 h-2 rounded-full animate-pulse" style={{ background: "var(--green-safe)" }} />
          <span className="text-[11px] font-body" style={{ color: "var(--green-safe)" }}>Sistem aktif</span>
        </div>
      </div>
    </div>
  );
}

export default function Dashboard() {
  const [familyData, setFamilyData] = useState(null);
  const [bagData, setBagData] = useState(null);
  const [earthquakes, setEarthquakes] = useState(null);
  const [riskScore, setRiskScore] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const { lat, lon } = getUserLocation();
    Promise.all([
      getFamily().catch(() => ({ data: { members: [], contacts: [], summary: { total_members: 0, categories: {}, special_needs: [] } } })),
      getBag().catch(() => ({ data: { items: [], completion_percentage: 0, expiring_items: [] } })),
      getEarthquakes(24).catch(() => ({ data: { earthquakes: [] } })),
      getRiskScore(lat, lon).catch(() => ({ data: { score: 0, level: "bilinmiyor", level_color: "gray", explanation: "", nearby_count: 0, fault_line_proximity: false } })),
    ]).then(([famRes, bagRes, eqRes, riskRes]) => {
      setFamilyData(famRes.data);
      setBagData(bagRes.data);
      setEarthquakes(eqRes.data.earthquakes);
      setRiskScore(riskRes.data);
      setLoading(false);
    });
  }, []);

  if (loading) {
    return (
      <div className="p-5 h-full overflow-y-auto" style={{ background: "var(--bg-primary)" }}>
        <DashHeader />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => <SkeletonCard key={i} i={i} />)}
        </div>
      </div>
    );
  }

  return (
    <div className="p-5 h-full overflow-y-auto" style={{ background: "var(--bg-primary)" }}>
      <DashHeader />
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <FamilySummary data={familyData} />
        <BagStatus data={bagData} />
        <RecentQuakes earthquakes={earthquakes} />
        <RiskGauge data={riskScore} />
        <ReadinessScore familyData={familyData} bagData={bagData} />
        <QuickDashActions />
      </div>
    </div>
  );
}
