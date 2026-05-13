import { useState, useEffect } from "react";
import { Trash2, Loader2, UserPlus, Heart } from "lucide-react";
import { getFamily, addFamilyMember, deleteFamilyMember } from "../../utils/api";
import { useToast, Toast } from "./Toast";

const CATEGORIES = [
  { value: "adult", label: "Yetişkin" },
  { value: "elderly", label: "Yaşlı (60+)" },
  { value: "child", label: "Çocuk (4-17)" },
  { value: "baby", label: "Bebek (0-3)" },
  { value: "pregnant", label: "Hamile" },
];

const HEALTH_OPTIONS = [
  "Diyabet", "Tansiyon", "Astım", "Alerji", "Epilepsi", "Kalp Hastalığı",
];

const CAT_COLORS = {
  adult: { color: "var(--blue-info)", bg: "var(--blue-glow)" },
  elderly: { color: "var(--amber-warn)", bg: "var(--amber-glow)" },
  child: { color: "var(--green-safe)", bg: "var(--green-glow)" },
  baby: { color: "var(--cyan-accent)", bg: "rgba(6,182,212,0.15)" },
  pregnant: { color: "var(--red-alert)", bg: "var(--red-glow)" },
};

const EMPTY = { name: "", age: "", category: "adult", health_conditions: [], special_needs: "" };

export default function FamilyMembers() {
  const [members, setMembers] = useState([]);
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const [deleteId, setDeleteId] = useState(null);
  const { toast, show } = useToast();

  function load() {
    getFamily().then((r) => setMembers(r.data.members)).catch(() => {});
  }
  useEffect(load, []);

  async function handleAdd(e) {
    e.preventDefault();
    if (!form.name.trim() || !form.age) { show("İsim ve yaş gerekli", "error"); return; }
    setSaving(true);
    try {
      await addFamilyMember({ ...form, age: Number(form.age) });
      show("Üye eklendi");
      setForm(EMPTY);
      load();
    } catch { show("Eklenemedi", "error"); }
    setSaving(false);
  }

  async function handleDelete(id) {
    try {
      await deleteFamilyMember(id);
      show("Üye silindi");
      setDeleteId(null);
      load();
    } catch { show("Silinemedi", "error"); }
  }

  function toggleHealth(h) {
    setForm((f) => ({
      ...f,
      health_conditions: f.health_conditions.includes(h)
        ? f.health_conditions.filter((x) => x !== h)
        : [...f.health_conditions, h],
    }));
  }

  return (
    <div>
      <Toast toast={toast} />

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 mb-6">
        {members.map((m, i) => {
          const cat = CAT_COLORS[m.category] || CAT_COLORS.adult;
          const initial = (m.name || "?")[0].toUpperCase();
          return (
            <div
              key={m.id}
              className="card relative group animate-fade-up"
              style={{ animationDelay: `${i * 75}ms` }}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-3">
                  <div
                    className="w-9 h-9 rounded-full flex items-center justify-center text-sm font-heading font-bold"
                    style={{ background: cat.bg, color: cat.color }}
                  >
                    {initial}
                  </div>
                  <div>
                    <p className="text-sm font-body font-medium" style={{ color: "var(--text-primary)" }}>{m.name}</p>
                    <p className="text-[11px] font-data" style={{ color: "var(--text-muted)" }}>{m.age} yaş</p>
                  </div>
                </div>
                <button
                  onClick={() => setDeleteId(m.id)}
                  className="opacity-0 group-hover:opacity-100 p-1.5 rounded-lg transition-all duration-200"
                  style={{ color: "var(--red-alert)" }}
                >
                  <Trash2 size={14} />
                </button>
              </div>
              <span
                className="inline-block mt-2 text-[10px] px-2.5 py-0.5 rounded-full font-body"
                style={{ background: cat.bg, color: cat.color }}
              >
                {CATEGORIES.find((c) => c.value === m.category)?.label || m.category}
              </span>
              {m.health_conditions?.length > 0 && (
                <div className="flex flex-wrap gap-1 mt-2">
                  {m.health_conditions.map((h) => (
                    <span key={h} className="flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-full font-body" style={{ background: "var(--amber-glow)", color: "var(--amber-warn)" }}>
                      <Heart size={8} />
                      {h}
                    </span>
                  ))}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {deleteId && (
        <div className="fixed inset-0 z-50 flex items-center justify-center" style={{ background: "rgba(0,0,0,0.6)", backdropFilter: "blur(4px)" }}>
          <div className="card max-w-sm w-full mx-4 animate-fade-up">
            <p className="text-sm font-body mb-4" style={{ color: "var(--text-primary)" }}>Bu üyeyi silmek istediğinize emin misiniz?</p>
            <div className="flex gap-2 justify-end">
              <button onClick={() => setDeleteId(null)} className="btn-secondary text-xs">İptal</button>
              <button onClick={() => handleDelete(deleteId)} className="btn-primary text-xs">Sil</button>
            </div>
          </div>
        </div>
      )}

      <form onSubmit={handleAdd} className="card">
        <div className="flex items-center gap-2 mb-4">
          <UserPlus size={16} style={{ color: "var(--text-muted)" }} />
          <h4 className="text-sm font-heading font-medium" style={{ color: "var(--text-primary)" }}>Yeni Üye Ekle</h4>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-3">
          <input
            placeholder="İsim"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            className="input-field"
          />
          <input
            type="number" min="0" max="120" placeholder="Yaş"
            value={form.age}
            onChange={(e) => setForm({ ...form, age: e.target.value })}
            className="input-field"
          />
          <select
            value={form.category}
            onChange={(e) => setForm({ ...form, category: e.target.value })}
            className="input-field"
          >
            {CATEGORIES.map((c) => (
              <option key={c.value} value={c.value}>{c.label}</option>
            ))}
          </select>
        </div>

        <p className="text-xs font-body mb-2" style={{ color: "var(--text-muted)" }}>Sağlık Durumları</p>
        <div className="flex flex-wrap gap-2 mb-3">
          {HEALTH_OPTIONS.map((h) => {
            const checked = form.health_conditions.includes(h);
            return (
              <button
                key={h}
                type="button"
                onClick={() => toggleHealth(h)}
                className="text-xs px-3 py-1.5 rounded-full font-body transition-all duration-200"
                style={{
                  background: checked ? "var(--red-glow)" : "var(--bg-primary)",
                  color: checked ? "var(--red-alert)" : "var(--text-muted)",
                  border: `1px solid ${checked ? "var(--red-alert)" : "var(--border-default)"}`,
                }}
              >
                {h}
              </button>
            );
          })}
        </div>

        <textarea
          placeholder="Özel ihtiyaçlar (opsiyonel)"
          value={form.special_needs}
          onChange={(e) => setForm({ ...form, special_needs: e.target.value })}
          rows={2}
          className="input-field w-full resize-none mb-3"
        />

        <button type="submit" disabled={saving} className="btn-primary">
          {saving && <Loader2 size={14} className="animate-spin" />}
          Ekle
        </button>
      </form>
    </div>
  );
}
