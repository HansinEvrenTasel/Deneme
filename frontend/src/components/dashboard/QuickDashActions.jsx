import { useNavigate } from "react-router-dom";
import { FileText, Backpack, Target, MessageSquare } from "lucide-react";

const ACTIONS = [
  { icon: FileText, label: "PDF Plan İndir", path: "/", color: "var(--blue-info)", bg: "var(--blue-glow)" },
  { icon: Backpack, label: "Çantayı Güncelle", path: "/settings", color: "var(--green-safe)", bg: "var(--green-glow)" },
  { icon: Target, label: "Tatbikat Başlat", path: "/", color: "var(--amber-warn)", bg: "var(--amber-glow)" },
  { icon: MessageSquare, label: "Sohbete Git", path: "/", color: "var(--red-alert)", bg: "var(--red-glow)" },
];

export default function QuickDashActions() {
  const navigate = useNavigate();

  return (
    <div className="card animate-fade-up" style={{ animationDelay: "375ms" }}>
      <div className="flex items-center gap-2 mb-3">
        <div className="w-7 h-7 rounded-lg flex items-center justify-center" style={{ background: "var(--amber-glow)" }}>
          <Target size={14} style={{ color: "var(--amber-warn)" }} />
        </div>
        <h3 className="text-xs font-heading uppercase tracking-wider" style={{ color: "var(--text-muted)" }}>
          Hızlı İşlemler
        </h3>
      </div>

      <div className="grid grid-cols-2 gap-2">
        {ACTIONS.map(({ icon: Icon, label, path, color, bg }, i) => (
          <button
            key={label}
            onClick={() => navigate(path)}
            className="glass flex flex-col items-center gap-2 py-3.5 px-2 rounded-xl transition-all duration-200 hover:-translate-y-0.5 active:scale-[0.97] animate-fade-up"
            style={{ animationDelay: `${400 + i * 75}ms` }}
          >
            <div
              className="w-9 h-9 rounded-lg flex items-center justify-center transition-transform duration-200"
              style={{ background: bg }}
            >
              <Icon size={16} style={{ color }} />
            </div>
            <span className="text-[11px] font-body leading-tight text-center" style={{ color: "var(--text-secondary)" }}>
              {label}
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}
