import { createContext, useContext, useState, useCallback } from "react";
import { CheckCircle, XCircle, AlertTriangle, Info } from "lucide-react";

const ToastContext = createContext(null);

const STYLES = {
  success: { color: "var(--green-safe)", bg: "var(--green-glow)", Icon: CheckCircle },
  error: { color: "var(--red-alert)", bg: "var(--red-glow)", Icon: XCircle },
  warning: { color: "var(--amber-warn)", bg: "var(--amber-glow)", Icon: AlertTriangle },
  info: { color: "var(--blue-info)", bg: "var(--blue-glow)", Icon: Info },
};

export function ToastProvider({ children }) {
  const [toast, setToast] = useState(null);

  const show = useCallback((message, type = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3000);
  }, []);

  return (
    <ToastContext.Provider value={show}>
      {children}
      {toast && <ToastDisplay toast={toast} />}
    </ToastContext.Provider>
  );
}

export function useGlobalToast() {
  const ctx = useContext(ToastContext);
  if (!ctx) throw new Error("useGlobalToast must be inside ToastProvider");
  return ctx;
}

function ToastDisplay({ toast }) {
  const style = STYLES[toast.type] || STYLES.info;
  const { Icon } = style;

  return (
    <div
      className="fixed top-4 right-4 z-100 flex items-center gap-2.5 px-4 py-3 rounded-xl text-sm font-body glass animate-fade-up"
      style={{ background: style.bg, color: style.color, borderColor: style.color }}
    >
      <Icon size={16} />
      {toast.message}
    </div>
  );
}
