import { BarChart3, AlertCircle } from "lucide-react";

function ProgressBar({ label, value, color, delay }) {
  return (
    <div className="animate-fade-up" style={{ animationDelay: `${delay}ms` }}>
      <div className="flex justify-between items-center mb-1.5">
        <span className="text-xs font-body" style={{ color: "var(--text-secondary)" }}>{label}</span>
        <span className="text-xs font-data font-bold" style={{ color }}>%{value}</span>
      </div>
      <div className="h-2 rounded-full overflow-hidden" style={{ background: "var(--bg-primary)" }}>
        <div
          className="h-full rounded-full"
          style={{
            width: `${value}%`,
            backgroundColor: color,
            transition: "width 1s cubic-bezier(0.4,0,0.2,1)",
          }}
        />
      </div>
    </div>
  );
}

export default function ReadinessScore({ familyData, bagData }) {
  const hasFamily = (familyData?.summary?.total_members || 0) > 0;
  const bagPct = bagData?.completion_percentage || 0;

  const familyScore = hasFamily ? 100 : 0;
  const bagScore = Math.round(bagPct);
  const planScore = 0;

  const overall = Math.round(bagScore * 0.4 + familyScore * 0.3 + planScore * 0.3);

  const overallColor = overall <= 30 ? "var(--red-alert)" : overall <= 60 ? "var(--amber-warn)" : "var(--green-safe)";

  const barColor = (v) => v <= 30 ? "var(--red-alert)" : v <= 60 ? "var(--amber-warn)" : "var(--green-safe)";

  const missing = [];
  if (!hasFamily) missing.push("Aile bilgisi girin");
  if (bagPct < 50) missing.push("Çantayı tamamlayın");
  if (planScore === 0) missing.push("Acil durum planı oluşturun");

  return (
    <div className="card animate-fade-up" style={{ animationDelay: "300ms" }}>
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <div className="w-7 h-7 rounded-lg flex items-center justify-center" style={{ background: "var(--blue-glow)" }}>
            <BarChart3 size={14} style={{ color: "var(--blue-info)" }} />
          </div>
          <h3 className="text-xs font-heading uppercase tracking-wider" style={{ color: "var(--text-muted)" }}>
            Hazırlık Durumu
          </h3>
        </div>
        <span className="text-2xl font-data font-bold animate-count" style={{ color: overallColor }}>
          %{overall}
        </span>
      </div>

      <div className="space-y-3">
        <ProgressBar label="Çanta" value={bagScore} color={barColor(bagScore)} delay={100} />
        <ProgressBar label="Aile Bilgisi" value={familyScore} color={barColor(familyScore)} delay={175} />
        <ProgressBar label="Acil Plan" value={planScore} color={barColor(planScore)} delay={250} />
      </div>

      {missing.length > 0 && (
        <div className="mt-3 pt-3 space-y-1" style={{ borderTop: "1px solid var(--border-default)" }}>
          {missing.map((m, i) => (
            <div key={i} className="flex items-center gap-1.5 text-[11px] font-body" style={{ color: "var(--amber-warn)" }}>
              <AlertCircle size={10} className="shrink-0" />
              {m}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
