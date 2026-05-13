import { useNavigate } from "react-router-dom";
import { Users, UserPlus, Heart } from "lucide-react";

const CAT_COLORS = {
  adult: "var(--blue-info)",
  elderly: "var(--amber-warn)",
  child: "var(--green-safe)",
  baby: "var(--cyan-accent)",
  pregnant: "var(--red-alert)",
};

function MemberRow({ member, index }) {
  const color = CAT_COLORS[member.category] || "var(--text-muted)";
  const initial = (member.name || "?")[0].toUpperCase();

  return (
    <div
      className="flex items-center gap-3 p-2 rounded-lg transition-colors duration-200 animate-fade-up"
      style={{ animationDelay: `${index * 75}ms`, background: "var(--bg-primary)" }}
    >
      <div
        className="w-8 h-8 rounded-full flex items-center justify-center shrink-0 text-xs font-heading font-bold"
        style={{ background: `${color}20`, color }}
      >
        {initial}
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-sm font-body truncate" style={{ color: "var(--text-primary)" }}>{member.name}</p>
        <p className="text-[10px] font-data" style={{ color: "var(--text-muted)" }}>
          {member.age} yaş
        </p>
      </div>
      {member.health_conditions && member.health_conditions.length > 0 && (
        <span
          className="flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-full font-body"
          style={{ background: "var(--amber-glow)", color: "var(--amber-warn)" }}
        >
          <Heart size={10} />
          {member.health_conditions[0]}
        </span>
      )}
    </div>
  );
}

export default function FamilySummary({ data }) {
  const navigate = useNavigate();
  const members = data?.members || [];
  const total = data?.summary?.total_members || 0;
  const visible = members.slice(0, 5);
  const remaining = total - visible.length;

  return (
    <div className="card animate-fade-up">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <div className="w-7 h-7 rounded-lg flex items-center justify-center" style={{ background: "var(--blue-glow)" }}>
            <Users size={14} style={{ color: "var(--blue-info)" }} />
          </div>
          <h3 className="text-xs font-heading uppercase tracking-wider" style={{ color: "var(--text-muted)" }}>
            Aile
          </h3>
        </div>
        {total > 0 && (
          <span className="text-xs font-data px-2 py-0.5 rounded-full" style={{ background: "var(--bg-primary)", color: "var(--text-muted)" }}>
            {total} kişi
          </span>
        )}
      </div>

      {total === 0 ? (
        <div className="flex flex-col items-center justify-center py-6 gap-3">
          <div className="w-10 h-10 rounded-full flex items-center justify-center" style={{ background: "var(--bg-primary)" }}>
            <UserPlus size={18} style={{ color: "var(--text-muted)" }} />
          </div>
          <p className="text-xs font-body" style={{ color: "var(--text-muted)" }}>Henüz üye eklenmemiş</p>
          <button onClick={() => navigate("/settings")} className="btn-secondary text-xs">
            Üye Ekle
          </button>
        </div>
      ) : (
        <div className="space-y-1.5">
          {visible.map((m, i) => (
            <MemberRow key={m.id} member={m} index={i} />
          ))}
          {remaining > 0 && (
            <p className="text-[11px] font-body text-center pt-1" style={{ color: "var(--text-muted)" }}>
              ve {remaining} kişi daha
            </p>
          )}
        </div>
      )}
    </div>
  );
}
