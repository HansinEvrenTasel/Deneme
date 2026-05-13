import { Cpu, Wrench, CheckCircle2, Brain } from "lucide-react";

const STEP_CONFIG = {
  intent: { icon: Brain, color: "var(--blue-info)", bg: "var(--blue-glow)", label: "Niyet" },
  tool_call: { icon: Wrench, color: "var(--cyan-accent)", bg: "rgba(6,182,212,0.15)", label: "Araç Çağrısı" },
  tool_result: { icon: CheckCircle2, color: "var(--green-safe)", bg: "var(--green-glow)", label: "Sonuç" },
};

function StepCard({ step, index }) {
  const config = STEP_CONFIG[step.action] || STEP_CONFIG.intent;
  const Icon = config.icon;

  return (
    <div
      className="animate-slide-left flex gap-3"
      style={{ animationDelay: `${index * 100}ms` }}
    >
      <div className="flex flex-col items-center shrink-0">
        <div
          className="w-7 h-7 rounded-full flex items-center justify-center"
          style={{ background: config.bg }}
        >
          <Icon size={14} style={{ color: config.color }} />
        </div>
        <div className="w-px flex-1 mt-1" style={{ background: "var(--border-default)" }} />
      </div>

      <div
        className="flex-1 mb-3 p-3 rounded-lg transition-all duration-200 hover:scale-[1.01]"
        style={{ background: "var(--bg-secondary)", border: "1px solid var(--border-default)" }}
      >
        <div className="flex items-center gap-2 mb-1">
          <span className="text-[10px] font-heading uppercase tracking-wider" style={{ color: config.color }}>
            {config.label}
          </span>
          <span className="text-[10px] font-data" style={{ color: "var(--text-muted)" }}>
            #{step.step || index + 1}
          </span>
        </div>

        {step.action === "intent" && (
          <p className="text-xs font-body" style={{ color: "var(--text-secondary)" }}>
            Niyet: <span className="font-semibold" style={{ color: "var(--text-primary)" }}>{step.intent}</span>
          </p>
        )}

        {step.action === "tool_call" && (
          <>
            <p className="text-xs font-heading font-semibold" style={{ color: "var(--text-primary)" }}>
              {step.tool}
            </p>
            {step.arguments && Object.keys(step.arguments).length > 0 && (
              <pre className="text-[10px] font-data mt-1 p-1.5 rounded" style={{ color: "var(--text-muted)", background: "var(--bg-primary)" }}>
                {JSON.stringify(step.arguments, null, 1)}
              </pre>
            )}
          </>
        )}

        {step.action === "tool_result" && (
          <>
            <p className="text-xs font-heading font-semibold mb-1" style={{ color: "var(--text-primary)" }}>
              {step.tool}
            </p>
            <p className="text-[11px] font-body leading-relaxed" style={{ color: "var(--text-muted)" }}>
              {step.result_preview?.slice(0, 150)}{step.result_preview?.length > 150 ? "..." : ""}
            </p>
          </>
        )}
      </div>
    </div>
  );
}

function EmptyState() {
  return (
    <div className="flex flex-col items-center justify-center h-full gap-4 px-6">
      <svg viewBox="0 0 80 50" className="w-24 opacity-20">
        <polyline
          points="0,25 10,25 15,10 20,40 25,5 30,45 35,20 40,30 45,25 55,25 60,15 65,35 70,10 75,40 80,25"
          fill="none"
          stroke="var(--red-alert)"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
      <p className="text-xs font-body text-center" style={{ color: "var(--text-muted)" }}>
        Ajan düşünce süreci burada görünecek
      </p>
    </div>
  );
}

function LoadingSkeleton() {
  return (
    <div className="space-y-3 p-4">
      {[0, 1, 2].map((i) => (
        <div key={i} className="flex gap-3" style={{ animationDelay: `${i * 150}ms` }}>
          <div className="w-7 h-7 rounded-full skeleton shrink-0" />
          <div className="flex-1 space-y-2">
            <div className="h-3 w-20 rounded skeleton" />
            <div className="h-8 rounded skeleton" />
          </div>
        </div>
      ))}
    </div>
  );
}

export default function ThinkingPanel({ steps, isLoading }) {
  return (
    <div className="flex flex-col h-full" style={{ background: "var(--bg-primary)" }}>
      <div className="shrink-0 px-4 py-3" style={{ borderBottom: "1px solid var(--border-default)" }}>
        <div className="flex items-center gap-2">
          <Cpu size={14} style={{ color: "var(--text-muted)" }} />
          <span className="text-[11px] font-heading uppercase tracking-[2px]" style={{ color: "var(--text-muted)" }}>
            Ajan Süreci
          </span>
          {isLoading && (
            <span className="w-1.5 h-1.5 rounded-full animate-pulse ml-auto" style={{ background: "var(--red-alert)" }} />
          )}
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4">
        {steps.length === 0 && !isLoading && <EmptyState />}
        {steps.length === 0 && isLoading && <LoadingSkeleton />}
        {steps.map((step, i) => (
          <StepCard key={i} step={step} index={i} />
        ))}
      </div>
    </div>
  );
}
