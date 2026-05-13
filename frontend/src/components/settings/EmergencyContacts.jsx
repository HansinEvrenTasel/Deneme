import { useState, useEffect } from "react";
import { Trash2, Loader2, UserPlus, Phone } from "lucide-react";
import { getFamily, addEmergencyContact, deleteEmergencyContact } from "../../utils/api";
import { useToast, Toast } from "./Toast";

const RELATIONSHIPS = ["Eş", "Anne/Baba", "Kardeş", "Arkadaş", "Komşu", "Diğer"];
const EMPTY = { name: "", phone: "", relationship: "Eş", priority: 0 };

export default function EmergencyContacts() {
  const [contacts, setContacts] = useState([]);
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const { toast, show } = useToast();

  function load() {
    getFamily().then((r) => setContacts(r.data.contacts)).catch(() => {});
  }
  useEffect(load, []);

  async function handleAdd(e) {
    e.preventDefault();
    if (!form.name.trim() || !form.phone.trim()) { show("İsim ve telefon gerekli", "error"); return; }
    setSaving(true);
    try {
      await addEmergencyContact(form);
      show("Kişi eklendi");
      setForm(EMPTY);
      load();
    } catch { show("Eklenemedi", "error"); }
    setSaving(false);
  }

  async function handleDelete(id) {
    try {
      await deleteEmergencyContact(id);
      show("Kişi silindi");
      load();
    } catch { show("Silinemedi", "error"); }
  }

  return (
    <div>
      <Toast toast={toast} />

      {contacts.length > 0 && (
        <div className="space-y-2 mb-6">
          {contacts.map((c, i) => (
            <div
              key={c.id}
              className="card flex items-center gap-3 animate-fade-up"
              style={{ animationDelay: `${i * 75}ms` }}
            >
              <div
                className="w-9 h-9 rounded-full flex items-center justify-center shrink-0"
                style={{ background: "var(--blue-glow)" }}
              >
                <Phone size={14} style={{ color: "var(--blue-info)" }} />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-body font-medium truncate" style={{ color: "var(--text-primary)" }}>{c.name}</p>
                <p className="text-[11px] font-data" style={{ color: "var(--text-muted)" }}>
                  {c.phone} · {c.relationship || "-"}
                </p>
              </div>
              <button
                onClick={() => handleDelete(c.id)}
                className="p-1.5 rounded-lg transition-all duration-200 opacity-60 hover:opacity-100"
                style={{ color: "var(--red-alert)" }}
              >
                <Trash2 size={14} />
              </button>
            </div>
          ))}
        </div>
      )}

      {contacts.length === 0 && (
        <div className="flex flex-col items-center py-8 gap-2 mb-6">
          <Phone size={24} style={{ color: "var(--text-muted)", opacity: 0.3 }} />
          <p className="text-xs font-body" style={{ color: "var(--text-muted)" }}>Henüz acil kişi eklenmemiş</p>
        </div>
      )}

      <form onSubmit={handleAdd} className="card">
        <div className="flex items-center gap-2 mb-4">
          <UserPlus size={16} style={{ color: "var(--text-muted)" }} />
          <h4 className="text-sm font-heading font-medium" style={{ color: "var(--text-primary)" }}>Yeni Acil Kişi Ekle</h4>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-3">
          <input
            placeholder="İsim"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            className="input-field"
          />
          <input
            placeholder="Telefon"
            value={form.phone}
            onChange={(e) => setForm({ ...form, phone: e.target.value })}
            className="input-field"
          />
          <select
            value={form.relationship}
            onChange={(e) => setForm({ ...form, relationship: e.target.value })}
            className="input-field"
          >
            {RELATIONSHIPS.map((r) => (
              <option key={r} value={r}>{r}</option>
            ))}
          </select>
        </div>
        <button type="submit" disabled={saving} className="btn-primary">
          {saving && <Loader2 size={14} className="animate-spin" />}
          Ekle
        </button>
      </form>
    </div>
  );
}
