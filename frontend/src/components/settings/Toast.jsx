import { useState, useCallback } from "react";
import { CheckCircle, XCircle } from "lucide-react";

export function useToast() {
  const [toast, setToast] = useState(null);

  const show = useCallback((message, type = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3000);
  }, []);

  return { toast, show };
}

export function Toast({ toast }) {
  if (!toast) return null;

  const isSuccess = toast.type === "success";
  const Icon = isSuccess ? CheckCircle : XCircle;
  const color = isSuccess ? "var(--green-safe)" : "var(--red-alert)";
  const bg = isSuccess ? "var(--green-glow)" : "var(--red-glow)";

  return (
    <div
      className="fixed top-4 right-4 z-50 flex items-center gap-2 px-4 py-3 rounded-xl text-sm font-body animate-fade-up glass"
      style={{ background: bg, color, borderColor: color }}
    >
      <Icon size={16} />
      {toast.message}
    </div>
  );
}
