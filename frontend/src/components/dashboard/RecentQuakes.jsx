import { useNavigate } from "react-router-dom";
import { Globe, Activity } from "lucide-react";

function MagnitudeBadge({ mag }) {
  const color = mag < 3 ? "var(--green-safe)" : mag < 5 ? "var(--amber-warn)" : "var(--red-alert)";
  const bg = mag < 3 ? "var(--green-glow)" : mag < 5 ? "var(--amber-glow)" : "var(--red-glow)";
  const pulse = mag >= 5;

  return (
    <span
      className={`shrink-0 w-10 h-10 flex items-center justify-center rounded-full text-sm font-data font-bold ${pulse ? "animate-seismic" : ""}`}
      style={{ background: bg, color }}
    >
      {mag.toFixed(1)}
    </span>
  );
}

export default function RecentQuakes({ earthquakes }) {
  const navigate = useNavigate();
  const list = (earthquakes || []).slice(0, 5);

  return (
    <div className="card animate-fade-up" style={{ animationDelay: "150ms" }}>
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <div className="w-7 h-7 rounded-lg flex items-center justify-center" style={{ background: "rgba(6,182,212,0.15)" }}>
            <Globe size={14} style={{ color: "var(--cyan-accent)" }} />
          </div>
          <h3 className="text-xs font-heading uppercase tracking-wider" style={{ color: "var(--text-muted)" }}>
            Son Depremler
          </h3>
        </div>
        <span className="text-[10px] font-data px-2 py-0.5 rounded-full" style={{ background: "var(--bg-primary)", color: "var(--text-muted)" }}>
          24 saat
        </span>
      </div>

      {list.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-6 gap-2">
          <Activity size={20} style={{ color: "var(--text-muted)", opacity: 0.4 }} />
          <p className="text-xs font-body" style={{ color: "var(--text-muted)" }}>
            Son 24 saatte kayda değer deprem yok
          </p>
        </div>
      ) : (
        <div className="space-y-2">
          {list.map((eq, i) => (
            <div
              key={i}
              className="flex items-center gap-3 p-2 rounded-lg transition-colors duration-200 animate-fade-up"
              style={{ animationDelay: `${i * 75}ms`, background: "var(--bg-primary)" }}
            >
              <MagnitudeBadge mag={eq.magnitude} />
              <div className="min-w-0 flex-1">
                <p className="text-xs font-body truncate" style={{ color: "var(--text-primary)" }}>{eq.location}</p>
                <p className="text-[10px] font-data" style={{ color: "var(--text-muted)" }}>
                  {eq.date} {eq.time?.slice(0, 5)} · {eq.depth_km} km
                </p>
              </div>
            </div>
          ))}
        </div>
      )}

      <button
        onClick={() => navigate("/")}
        className="btn-secondary w-full mt-3 text-xs"
      >
        Tümünü gör
      </button>
    </div>
  );
}
