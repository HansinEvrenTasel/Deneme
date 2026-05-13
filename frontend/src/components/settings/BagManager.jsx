import { useState, useEffect } from "react";
import { Trash2, Loader2, Sparkles, Check, Package, AlertTriangle, Clock } from "lucide-react";
import {
  getBag,
  addBagItem,
  deleteBagItem,
  toggleBagItemAvailable,
  getCalculation,
} from "../../utils/api";
import { useToast, Toast } from "./Toast";

const CATEGORIES = [
  { value: "water", label: "Su", icon: "💧", color: "var(--blue-info)", bg: "var(--blue-glow)" },
  { value: "food", label: "Gıda", icon: "🍞", color: "var(--amber-warn)", bg: "var(--amber-glow)" },
  { value: "medical", label: "Tıbbi", icon: "🏥", color: "var(--red-alert)", bg: "var(--red-glow)" },
  { value: "warmth", label: "Isınma", icon: "🔥", color: "#F97316", bg: "rgba(249,115,22,0.15)" },
  { value: "communication", label: "İletişim", icon: "📡", color: "var(--cyan-accent)", bg: "rgba(6,182,212,0.15)" },
  { value: "hygiene", label: "Hijyen", icon: "🧼", color: "var(--green-safe)", bg: "var(--green-glow)" },
];

const EMPTY = { item_name: "", category: "water", quantity: "", unit: "adet", expiry_date: "" };

function expiryStatus(dateStr) {
  if (!dateStr) return null;
  const diff = (new Date(dateStr) - new Date()) / 86400000;
  if (diff < 0) return "expired";
  if (diff < 30) return "soon";
  return null;
}

export default function BagManager() {
  const [items, setItems] = useState([]);
  const [completion, setCompletion] = useState(0);
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const [autoFilling, setAutoFilling] = useState(false);
  const { toast, show } = useToast();

  function load() {
    getBag()
      .then((r) => {
        setItems(r.data.items);
        setCompletion(r.data.completion_percentage);
      })
      .catch(() => {});
  }
  useEffect(load, []);

  async function handleAdd(e) {
    e.preventDefault();
    if (!form.item_name.trim() || !form.quantity) {
      show("Ürün adı ve miktar gerekli", "error");
      return;
    }
    setSaving(true);
    try {
      await addBagItem({ ...form, quantity: Number(form.quantity), expiry_date: form.expiry_date || null });
      show("Ürün eklendi");
      setForm(EMPTY);
      load();
    } catch {
      show("Eklenemedi", "error");
    }
    setSaving(false);
  }

  async function handleToggle(id, current) {
    try {
      await toggleBagItemAvailable(id, !current);
      load();
    } catch {
      show("Güncellenemedi", "error");
    }
  }

  async function handleDelete(id) {
    try {
      await deleteBagItem(id);
      show("Silindi");
      load();
    } catch {
      show("Silinemedi", "error");
    }
  }

  async function handleAutoFill() {
    setAutoFilling(true);
    try {
      const res = await getCalculation();
      const report = res.data;
      const toAdd = [];

      if (report.water) {
        toAdd.push({ item_name: "Su", category: "water", quantity: report.water.total_liters, unit: "litre" });
      }
      for (const fi of report.food_pack?.items || []) {
        toAdd.push({ item_name: fi.name_tr, category: "food", quantity: Math.round(fi.weight_g / 100) || 1, unit: "paket" });
      }
      for (const mi of report.medical?.base_kit || []) {
        if (mi.critical) {
          toAdd.push({ item_name: mi.item, category: "medical", quantity: mi.quantity, unit: mi.unit });
        }
      }
      for (const wi of report.warmth?.items || []) {
        toAdd.push({ item_name: wi.item, category: "warmth", quantity: wi.quantity, unit: wi.unit });
      }
      for (const hi of report.hygiene?.items || []) {
        toAdd.push({ item_name: hi.item, category: "hygiene", quantity: hi.quantity, unit: hi.unit });
      }
      for (const ci of report.communication?.minimum || []) {
        toAdd.push({ item_name: ci.item, category: "communication", quantity: ci.quantity, unit: ci.unit });
      }

      for (const item of toAdd) {
        await addBagItem(item);
      }
      show(`${toAdd.length} ürün eklendi`);
      load();
    } catch (err) {
      const msg = err.response?.data?.detail || "Hesaplama başarısız";
      show(msg, "error");
    }
    setAutoFilling(false);
  }

  const grouped = {};
  for (const item of items) {
    const cat = item.category || "other";
    if (!grouped[cat]) grouped[cat] = [];
    grouped[cat].push(item);
  }

  const pctColor = completion <= 30 ? "var(--red-alert)" : completion <= 60 ? "var(--amber-warn)" : "var(--green-safe)";

  return (
    <div>
      <Toast toast={toast} />

      <button
        onClick={handleAutoFill}
        disabled={autoFilling}
        className="glass flex items-center gap-2 mb-4 px-4 py-2.5 rounded-xl text-sm font-body transition-all duration-200 hover:-translate-y-0.5"
        style={{ color: "var(--amber-warn)", borderColor: "var(--amber-warn)" }}
      >
        {autoFilling ? <Loader2 size={14} className="animate-spin" /> : <Sparkles size={14} />}
        Otomatik Minimum Listeyi Doldur
      </button>

      <div className="card mb-4">
        <div className="flex justify-between items-center mb-2">
          <span className="text-xs font-body" style={{ color: "var(--text-muted)" }}>Doluluk</span>
          <span className="text-sm font-data font-bold" style={{ color: pctColor }}>%{Math.round(completion)}</span>
        </div>
        <div className="h-2 rounded-full overflow-hidden" style={{ background: "var(--bg-primary)" }}>
          <div
            className="h-full rounded-full"
            style={{ width: `${completion}%`, backgroundColor: pctColor, transition: "width 1s cubic-bezier(0.4,0,0.2,1)" }}
          />
        </div>
      </div>

      {CATEGORIES.map(({ value, label, icon, color, bg }) => {
        const catItems = grouped[value];
        if (!catItems || catItems.length === 0) return null;
        return (
          <div key={value} className="mb-4">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-sm">{icon}</span>
              <h4 className="text-xs font-heading uppercase tracking-wider" style={{ color }}>{label}</h4>
              <span className="text-[10px] font-data px-1.5 py-0.5 rounded-full" style={{ background: bg, color }}>
                {catItems.length}
              </span>
            </div>
            <div className="card p-0! divide-y" style={{ borderColor: "var(--border-default)" }}>
              {catItems.map((item) => {
                const status = expiryStatus(item.expiry_date);
                return (
                  <div
                    key={item.id}
                    className="flex items-center gap-3 px-4 py-2.5 transition-colors duration-200"
                    style={{
                      background: status === "expired" ? "var(--red-glow)" : status === "soon" ? "var(--amber-glow)" : "transparent",
                      borderColor: "var(--border-default)",
                    }}
                  >
                    <button
                      onClick={() => handleToggle(item.id, item.is_available)}
                      className="shrink-0 w-5 h-5 rounded flex items-center justify-center transition-all duration-200"
                      style={{
                        background: item.is_available ? "var(--green-safe)" : "transparent",
                        border: item.is_available ? "none" : "1px solid var(--border-default)",
                        color: "white",
                      }}
                    >
                      {item.is_available && <Check size={12} />}
                    </button>
                    <span
                      className="flex-1 text-sm font-body truncate"
                      style={{ color: item.is_available ? "var(--text-primary)" : "var(--text-muted)" }}
                    >
                      {item.item_name}
                    </span>
                    <span className="text-xs font-data shrink-0" style={{ color: "var(--text-muted)" }}>
                      {item.quantity} {item.unit}
                    </span>
                    {item.expiry_date && (
                      <span className="flex items-center gap-1 text-[10px] font-data shrink-0" style={{ color: status === "expired" ? "var(--red-alert)" : status === "soon" ? "var(--amber-warn)" : "var(--text-muted)" }}>
                        {status && (status === "expired" ? <AlertTriangle size={10} /> : <Clock size={10} />)}
                        {item.expiry_date}
                      </span>
                    )}
                    <button
                      onClick={() => handleDelete(item.id)}
                      className="shrink-0 p-1 rounded-lg transition-all duration-200 opacity-40 hover:opacity-100"
                      style={{ color: "var(--red-alert)" }}
                    >
                      <Trash2 size={12} />
                    </button>
                  </div>
                );
              })}
            </div>
          </div>
        );
      })}

      {items.length === 0 && (
        <div className="flex flex-col items-center py-8 gap-2">
          <Package size={24} style={{ color: "var(--text-muted)", opacity: 0.3 }} />
          <p className="text-xs font-body" style={{ color: "var(--text-muted)" }}>
            Çanta boş. Yukarıdaki butona tıklayarak otomatik listeyi doldurun.
          </p>
        </div>
      )}

      <form onSubmit={handleAdd} className="card mt-4">
        <div className="flex items-center gap-2 mb-4">
          <Package size={16} style={{ color: "var(--text-muted)" }} />
          <h4 className="text-sm font-heading font-medium" style={{ color: "var(--text-primary)" }}>Manuel Ürün Ekle</h4>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-3">
          <input
            placeholder="Ürün adı"
            value={form.item_name}
            onChange={(e) => setForm({ ...form, item_name: e.target.value })}
            className="input-field col-span-2 md:col-span-1"
          />
          <select
            value={form.category}
            onChange={(e) => setForm({ ...form, category: e.target.value })}
            className="input-field"
          >
            {CATEGORIES.map((c) => (
              <option key={c.value} value={c.value}>{c.icon} {c.label}</option>
            ))}
          </select>
          <input
            type="number" min="0" step="0.1" placeholder="Miktar"
            value={form.quantity}
            onChange={(e) => setForm({ ...form, quantity: e.target.value })}
            className="input-field"
          />
          <input
            placeholder="Birim"
            value={form.unit}
            onChange={(e) => setForm({ ...form, unit: e.target.value })}
            className="input-field"
          />
          <input
            type="date"
            value={form.expiry_date}
            onChange={(e) => setForm({ ...form, expiry_date: e.target.value })}
            className="input-field"
          />
        </div>
        <button type="submit" disabled={saving} className="btn-primary">
          {saving && <Loader2 size={14} className="animate-spin" />}
          Ekle
        </button>
      </form>
    </div>
  );
}
