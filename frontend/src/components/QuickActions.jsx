import { MessageSquare, Backpack, Globe, FileText, Hospital, Target } from "lucide-react";

const ACTIONS = [
  { icon: MessageSquare, label: "Aile bilgisi gir", text: "🏠 Aile bilgisi gir" },
  { icon: Backpack, label: "Çanta kontrol", text: "🎒 Çanta kontrol" },
  { icon: Globe, label: "Son depremler", text: "🌍 Son depremler" },
  { icon: FileText, label: "Plan oluştur", text: "📋 Plan oluştur" },
  { icon: Hospital, label: "Yakın hastaneler", text: "🏥 Yakın hastaneler" },
  { icon: Target, label: "Tatbikat başlat", text: "🎯 Tatbikat başlat" },
];

export default function QuickActions({ onAction }) {
  return (
    <div className="flex gap-2 px-4 py-3 overflow-x-auto scrollbar-none">
      {ACTIONS.map(({ icon: Icon, label, text }) => (
        <button
          key={label}
          onClick={() => onAction(text)}
          className="glass shrink-0 flex items-center gap-2 px-3.5 py-2 rounded-xl text-[13px] font-body text-[var(--text-secondary)] hover:text-[var(--red-alert)] hover:border-[var(--red-alert)] active:scale-[0.98] transition-all duration-200 hover:-translate-y-px"
        >
          <Icon size={14} />
          {label}
        </button>
      ))}
    </div>
  );
}
