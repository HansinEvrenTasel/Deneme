import { useNavigate } from "react-router-dom";
import { Backpack, AlertTriangle, Clock } from "lucide-react";

function ProgressRing({ percentage }) {
  const radius = 44;
  const stroke = 6;
  const center = radius + stroke;
  const size = center * 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (percentage / 100) * circumference;

  const color = percentage <= 30 ? "var(--red-alert)" : percentage <= 60 ? "var(--amber-warn)" : "var(--green-safe)";

  return (
    <div className="relative flex items-center justify-center">
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={center} cy={center} r={radius} fill="none" stroke="var(--border-default)" strokeWidth={stroke} />
        <circle
          cx={center} cy={center} r={radius} fill="none"
          stroke={color} strokeWidth={stroke} strokeLinecap="round"
          strokeDasharray={circumference} strokeDashoffset={offset}
          style={{ transition: "stroke-dashoffset 1s cubic-bezier(0.4,0,0.2,1)" }}
        />
      </svg>
      <div className="absolute flex flex-col items-center">
        <span className="text-2xl font-data font-bold" style={{ color }}>%{Math.round(percentage)}</span>
        <span className="text-[10px] font-body" style={{ color: "var(--text-muted)" }}>tamamlandı</span>
      </div>
    </div>
  );
}

export default function BagStatus({ data }) {
  const navigate = useNavigate();
  const pct = data?.completion_percentage || 0;
  const items = data?.items || [];
  const expiring = data?.expiring_items || [];
  const missing = items.filter((i) => !i.is_available).length;

  return (
    <div className="card animate-fade-up" style={{ animationDelay: "75ms" }}>
      <div className="flex items-center gap-2 mb-3">
        <div className="w-7 h-7 rounded-lg flex items-center justify-center" style={{ background: "var(--green-glow)" }}>
          <Backpack size={14} style={{ color: "var(--green-safe)" }} />
        </div>
        <h3 className="text-xs font-heading uppercase tracking-wider" style={{ color: "var(--text-muted)" }}>
          Deprem Çantası
        </h3>
      </div>

      <div className="flex justify-center my-2">
        <ProgressRing percentage={pct} />
      </div>

      <div className="flex justify-center gap-3 mt-3">
        {missing > 0 && (
          <span className="flex items-center gap-1 text-[11px] px-2.5 py-1 rounded-full font-body" style={{ background: "var(--red-glow)", color: "var(--red-alert)" }}>
            <AlertTriangle size={10} />
            {missing} eksik
          </span>
        )}
        {expiring.length > 0 && (
          <span className="flex items-center gap-1 text-[11px] px-2.5 py-1 rounded-full font-body" style={{ background: "var(--amber-glow)", color: "var(--amber-warn)" }}>
            <Clock size={10} />
            {expiring.length} tarihi yakın
          </span>
        )}
        {items.length === 0 && (
          <span className="text-xs font-body" style={{ color: "var(--text-muted)" }}>Öğe eklenmemiş</span>
        )}
      </div>

      <button
        onClick={() => navigate("/settings")}
        className="btn-secondary w-full mt-3 text-xs"
      >
        Güncelle
      </button>
    </div>
  );
}
