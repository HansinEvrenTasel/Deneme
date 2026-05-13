import { useState } from "react";
import { NavLink } from "react-router-dom";
import { MessageSquare, LayoutDashboard, Settings } from "lucide-react";

const links = [
  { to: "/", icon: MessageSquare, label: "Sohbet" },
  { to: "/dashboard", icon: LayoutDashboard, label: "Panel" },
  { to: "/settings", icon: Settings, label: "Ayarlar" },
];

function Logo() {
  return (
    <svg viewBox="0 0 50 50" className="w-8 h-8">
      <circle cx="25" cy="25" r="23" fill="none" stroke="var(--red-alert)" strokeWidth="2" />
      <polyline
        points="5,25 15,25 18,10 22,40 26,5 30,42 34,25 45,25"
        fill="none"
        stroke="var(--red-alert)"
        strokeWidth="2.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export default function Sidebar({ mobile = false }) {
  const [expanded, setExpanded] = useState(false);

  if (mobile) {
    return (
      <nav className="flex items-center justify-around py-2 px-2"
        style={{ background: "var(--bg-secondary)", borderTop: "1px solid var(--border-default)" }}>
        {links.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            className={({ isActive }) =>
              `flex flex-col items-center gap-0.5 px-4 py-1.5 rounded-xl transition-all duration-200 ${
                isActive ? "text-[var(--red-alert)]" : "text-[var(--text-muted)] hover:text-[var(--text-secondary)]"
              }`
            }
            style={({ isActive }) => isActive ? { background: "var(--red-glow)" } : {}}
          >
            <Icon size={20} />
            <span className="text-[10px] font-medium font-body">{label}</span>
          </NavLink>
        ))}
      </nav>
    );
  }

  return (
    <nav
      className="flex flex-col h-screen py-4 transition-all duration-300 ease-[cubic-bezier(0.4,0,0.2,1)]"
      style={{
        width: expanded ? 200 : 72,
        background: "var(--bg-primary)",
        borderRight: "1px solid var(--border-default)",
      }}
      onMouseEnter={() => setExpanded(true)}
      onMouseLeave={() => setExpanded(false)}
    >
      <div className="flex items-center gap-3 px-4 mb-8">
        <div className="shrink-0 transition-transform duration-300 hover:rotate-[5deg]">
          <Logo />
        </div>
        <span
          className="font-heading text-sm font-bold text-[var(--text-primary)] whitespace-nowrap transition-opacity duration-200"
          style={{ opacity: expanded ? 1 : 0 }}
        >
          AfetHazır
        </span>
      </div>

      <div className="flex flex-col gap-1 px-2 flex-1">
        {links.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            title={label}
            className={({ isActive }) =>
              `group relative flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all duration-200 ${
                isActive
                  ? "text-[var(--red-alert)]"
                  : "text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:animate-[iconBounce_0.4s_ease]"
              }`
            }
            style={({ isActive }) =>
              isActive
                ? { background: "var(--red-glow)" }
                : {}
            }
          >
            {({ isActive }) => (
              <>
                {isActive && (
                  <span className="absolute left-0 top-2 bottom-2 w-[3px] rounded-r-full" style={{ background: "var(--red-alert)" }} />
                )}
                <Icon size={20} className="shrink-0" style={isActive ? {} : {}} />
                <span
                  className="text-sm font-medium font-body whitespace-nowrap transition-opacity duration-200"
                  style={{ opacity: expanded ? 1 : 0 }}
                >
                  {label}
                </span>
              </>
            )}
          </NavLink>
        ))}
      </div>

      <div className="px-4 flex items-center gap-2">
        <span className="w-2 h-2 rounded-full animate-pulse" style={{ background: "var(--green-safe)" }} />
        <span
          className="text-[11px] font-data whitespace-nowrap transition-opacity duration-200"
          style={{ color: "var(--text-muted)", opacity: expanded ? 1 : 0 }}
        >
          v1.0
        </span>
      </div>
    </nav>
  );
}
