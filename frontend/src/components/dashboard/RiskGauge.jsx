import { AlertTriangle, MapPin } from "lucide-react";

const LEVEL_STYLES = {
  green: { color: "var(--green-safe)", bg: "var(--green-glow)" },
  yellow: { color: "var(--amber-warn)", bg: "var(--amber-glow)" },
  orange: { color: "var(--amber-warn)", bg: "var(--amber-glow)" },
  red: { color: "var(--red-alert)", bg: "var(--red-glow)" },
  gray: { color: "var(--text-muted)", bg: "var(--bg-primary)" },
};

export default function RiskGauge({ data }) {
  const score = data?.score || 0;
  const level = data?.level || "bilinmiyor";
  const colorKey = data?.level_color || "gray";
  const explanation = data?.explanation || "";
  const faultLine = data?.fault_line_proximity || false;
  const styles = LEVEL_STYLES[colorKey] || LEVEL_STYLES.gray;

  return (
    <div className="card animate-fade-up" style={{ animationDelay: "225ms" }}>
      <div className="flex items-center gap-2 mb-3">
        <div className="w-7 h-7 rounded-lg flex items-center justify-center" style={{ background: "var(--amber-glow)" }}>
          <AlertTriangle size={14} style={{ color: "var(--amber-warn)" }} />
        </div>
        <h3 className="text-xs font-heading uppercase tracking-wider" style={{ color: "var(--text-muted)" }}>
          Bölgesel Risk
        </h3>
      </div>

      <div className="flex flex-col items-center gap-2 my-4">
        <div
          className="w-24 h-24 rounded-full flex items-center justify-center"
          style={{ background: styles.bg, boxShadow: `0 0 30px ${styles.color}15` }}
        >
          <span className="text-5xl font-data font-bold animate-count" style={{ color: styles.color }}>
            {score}
          </span>
        </div>
        <span
          className="text-sm font-heading font-semibold capitalize px-3 py-0.5 rounded-full"
          style={{ background: styles.bg, color: styles.color }}
        >
          {level}
        </span>
      </div>

      {explanation && (
        <p className="text-[11px] font-body text-center leading-relaxed" style={{ color: "var(--text-muted)" }}>
          {explanation}
        </p>
      )}

      {faultLine && (
        <div
          className="mt-3 flex items-center justify-center gap-1.5 text-[11px] font-body px-3 py-1.5 rounded-lg"
          style={{ background: "var(--red-glow)", color: "var(--red-alert)" }}
        >
          <MapPin size={12} />
          Kuzey Anadolu Fay Hattı yakınında
        </div>
      )}
    </div>
  );
}
