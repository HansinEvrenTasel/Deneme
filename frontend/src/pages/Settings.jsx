import { useState } from "react";
import { Users, Phone, Backpack, MapPin } from "lucide-react";
import FamilyMembers from "../components/settings/FamilyMembers";
import EmergencyContacts from "../components/settings/EmergencyContacts";
import BagManager from "../components/settings/BagManager";
import LocationSettings from "../components/settings/LocationSettings";

const TABS = [
  { id: "family", label: "Aile Üyeleri", icon: Users },
  { id: "contacts", label: "Acil Kişiler", icon: Phone },
  { id: "bag", label: "Deprem Çantası", icon: Backpack },
  { id: "location", label: "Konum", icon: MapPin },
];

export default function Settings() {
  const [tab, setTab] = useState("family");

  return (
    <div className="flex flex-col h-full overflow-hidden" style={{ background: "var(--bg-primary)" }}>
      <div className="shrink-0 px-5 pt-5 pb-0">
        <h1 className="text-xl font-heading font-bold mb-1" style={{ color: "var(--text-primary)" }}>
          Ayarlar
        </h1>
        <div className="h-0.5 w-10 rounded-full mb-4" style={{ background: "var(--red-alert)" }} />
      </div>

      <div className="shrink-0 flex gap-1 px-5 overflow-x-auto scrollbar-none pb-3">
        {TABS.map(({ id, label, icon: Icon }) => {
          const active = tab === id;
          return (
            <button
              key={id}
              onClick={() => setTab(id)}
              className="shrink-0 flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-body transition-all duration-200"
              style={{
                background: active ? "var(--red-glow)" : "transparent",
                color: active ? "var(--red-alert)" : "var(--text-muted)",
                border: `1px solid ${active ? "var(--red-alert)" : "var(--border-default)"}`,
              }}
            >
              <Icon size={14} />
              {label}
            </button>
          );
        })}
      </div>

      <div className="flex-1 overflow-y-auto p-5">
        {tab === "family" && <FamilyMembers />}
        {tab === "contacts" && <EmergencyContacts />}
        {tab === "bag" && <BagManager />}
        {tab === "location" && <LocationSettings />}
      </div>
    </div>
  );
}
