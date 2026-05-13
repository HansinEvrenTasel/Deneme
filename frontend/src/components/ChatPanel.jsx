import { useState, useRef, useEffect } from "react";
import { Send, Target, Loader2, CheckCircle, XCircle } from "lucide-react";
import QuickActions from "./QuickActions";
import { connectSSE, sendMessage, getRandomDrill, evaluateDrill, generatePlan } from "../utils/api";

const TOOL_LABELS = {
  get_recent_earthquakes: { label: "Deprem", color: "var(--red-alert)", bg: "var(--red-glow)" },
  find_emergency_points: { label: "Harita", color: "var(--cyan-accent)", bg: "rgba(6,182,212,0.15)" },
  calculate_survival_needs: { label: "Hesaplama", color: "var(--amber-warn)", bg: "var(--amber-glow)" },
  generate_emergency_plan: { label: "Belge", color: "var(--green-safe)", bg: "var(--green-glow)" },
  get_safety_info: { label: "Bilgi", color: "var(--blue-info)", bg: "var(--blue-glow)" },
  get_risk_score: { label: "Risk", color: "var(--amber-warn)", bg: "var(--amber-glow)" },
  web_search: { label: "Arama", color: "var(--cyan-accent)", bg: "rgba(6,182,212,0.15)" },
};

function renderMarkdown(text) {
  if (!text) return "";
  return text
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.+?)\*/g, "<em>$1</em>")
    .replace(/`(.+?)`/g, '<code style="background:var(--bg-tertiary);padding:1px 5px;border-radius:4px;font-size:12px;font-family:JetBrains Mono,monospace">$1</code>')
    .replace(/\[(.+?)\]\((.+?)\)/g, '<a href="$2" target="_blank" rel="noopener" style="color:var(--cyan-accent);text-decoration:underline">$1</a>')
    .replace(/\n/g, "<br/>");
}

function TypingIndicator() {
  return (
    <div className="flex justify-start mb-3 animate-message">
      <div className="px-5 py-3 rounded-2xl rounded-bl-sm" style={{ background: "var(--bg-elevated)", border: "1px solid var(--border-default)" }}>
        <div className="flex items-center gap-1.5">
          {[0, 1, 2].map((i) => (
            <span
              key={i}
              className="w-2 h-2 rounded-full"
              style={{
                background: "var(--red-alert)",
                animation: `pulseDot 1.4s ease-in-out ${i * 200}ms infinite`,
              }}
            />
          ))}
        </div>
      </div>
    </div>
  );
}

function MessageBubble({ msg }) {
  const isUser = msg.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-3 animate-message`}>
      <div
        className="max-w-[85%] px-4 py-3 text-sm leading-relaxed relative"
        style={
          isUser
            ? {
                background: "linear-gradient(135deg, #2563EB, #1D4ED8)",
                color: "white",
                borderRadius: "18px 18px 4px 18px",
                boxShadow: "0 2px 10px rgba(37,99,235,0.2)",
              }
            : {
                background: "var(--bg-elevated)",
                color: "var(--text-primary)",
                borderRadius: "18px 18px 18px 4px",
                border: "1px solid var(--border-default)",
                borderLeft: "2px solid var(--red-alert)",
              }
        }
      >
        {isUser ? (
          <span className="whitespace-pre-wrap font-body">{msg.content}</span>
        ) : (
          <span className="font-body" dangerouslySetInnerHTML={{ __html: renderMarkdown(msg.content) }} />
        )}
        {!isUser && msg.tools_used && msg.tools_used.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mt-2.5 pt-2.5" style={{ borderTop: "1px solid var(--border-default)" }}>
            {msg.tools_used.map((tool, i) => {
              const info = TOOL_LABELS[tool] || { label: tool, color: "var(--text-muted)", bg: "var(--bg-tertiary)" };
              return (
                <span
                  key={i}
                  className="text-[10px] px-2 py-0.5 rounded-full font-medium font-body animate-fade-up"
                  style={{ background: info.bg, color: info.color, animationDelay: `${i * 75}ms` }}
                >
                  {info.label}
                </span>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}

function DrillCard({ scenario }) {
  const [answer, setAnswer] = useState("");
  const [evaluating, setEvaluating] = useState(false);
  const [result, setResult] = useState(null);

  async function handleEvaluate() {
    if (!answer.trim()) return;
    setEvaluating(true);
    try {
      const actions = answer.split("\n").map((a) => a.trim()).filter(Boolean);
      const res = await evaluateDrill({ scenario_id: scenario.id, user_actions: actions });
      setResult(res.data);
    } catch {
      setResult({ score: 0, feedback: "Değerlendirme başarısız oldu." });
    }
    setEvaluating(false);
  }

  const scoreColor = result?.score >= 70 ? "var(--green-safe)" : result?.score >= 40 ? "var(--amber-warn)" : "var(--red-alert)";

  return (
    <div className="mb-3 flex justify-start animate-message">
      <div className="max-w-[90%] p-4 rounded-2xl rounded-bl-sm" style={{ background: "var(--bg-elevated)", border: "1px solid rgba(245,158,11,0.3)" }}>
        <div className="flex items-center gap-2 mb-2">
          <Target size={16} style={{ color: "var(--amber-warn)" }} />
          <span className="text-sm font-semibold font-heading" style={{ color: "var(--amber-warn)" }}>
            {scenario.title}
          </span>
        </div>
        <p className="text-sm font-body mb-3" style={{ color: "var(--text-secondary)" }}>{scenario.description}</p>

        {!result ? (
          <>
            <textarea
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
              placeholder="Ne yapardın? Her adımı yeni satıra yaz..."
              rows={4}
              className="input-field w-full resize-none mb-2"
            />
            <button onClick={handleEvaluate} disabled={evaluating || !answer.trim()} className="btn-primary" style={{ background: "var(--amber-warn)" }}>
              {evaluating ? <Loader2 size={14} className="animate-spin" /> : <Target size={14} />}
              Değerlendir
            </button>
          </>
        ) : (
          <div className="space-y-3 animate-fade-up">
            <div className="flex items-center gap-3">
              <span className="text-3xl font-bold font-data animate-count" style={{ color: scoreColor }}>{result.score}</span>
              <span className="text-sm font-body" style={{ color: "var(--text-muted)" }}>/ 100 puan</span>
            </div>
            <p className="text-sm font-body" style={{ color: "var(--text-secondary)" }}>{result.feedback}</p>
            {result.correct_actions && (
              <div>
                <p className="text-xs font-heading mb-1.5" style={{ color: "var(--text-muted)", letterSpacing: "0.5px" }}>DOĞRU AKSİYONLAR</p>
                <div className="space-y-1">
                  {result.correct_actions.map((action, i) => {
                    const userDid = result.user_actions?.some((ua) => ua.toLowerCase().includes(action.toLowerCase().slice(0, 10)));
                    return (
                      <div key={i} className="flex items-start gap-1.5 text-xs font-body">
                        {userDid ? <CheckCircle size={12} className="shrink-0 mt-0.5" style={{ color: "var(--green-safe)" }} /> : <XCircle size={12} className="shrink-0 mt-0.5" style={{ color: "var(--red-alert)" }} />}
                        <span style={{ color: userDid ? "var(--green-safe)" : "var(--red-alert)" }}>{action}</span>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default function ChatPanel({ messages, onNewMessage, isLoading, setIsLoading, thinkingSteps, setThinkingSteps }) {
  const [input, setInput] = useState("");
  const [drills, setDrills] = useState([]);
  const bottomRef = useRef(null);
  const sendingRef = useRef(false);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading, drills]);

  function getLocation() {
    try {
      const s = localStorage.getItem("userLocation");
      if (s) { const loc = JSON.parse(s); return { lat: loc.lat, lon: loc.lon }; }
    } catch {}
    return { lat: null, lon: null };
  }

  async function doSend(text) {
    const trimmed = text.trim();
    if (!trimmed || isLoading || sendingRef.current) return;
    sendingRef.current = true;

    onNewMessage({ role: "user", content: trimmed });
    setInput("");
    setIsLoading(true);
    setThinkingSteps([]);

    const lower = trimmed.toLowerCase();
    if (lower.includes("tatbikat") || lower === "🎯 tatbikat başlat") {
      try {
        const res = await getRandomDrill();
        const drillId = Date.now();
        setDrills((prev) => [...prev, { scenario: res.data, drillId }]);
        onNewMessage({ role: "assistant", content: "Tatbikat senaryosu hazır! Aşağıdaki senaryoyu oku ve ne yapacağını yaz.", tools_used: [], drillId });
      } catch {
        onNewMessage({ role: "assistant", content: "Tatbikat senaryosu yüklenemedi. Lütfen tekrar deneyin.", tools_used: [] });
      }
      setIsLoading(false);
      sendingRef.current = false;
      return;
    }

    if (lower.includes("plan oluştur") || lower === "📋 plan oluştur") {
      const { lat, lon } = getLocation();
      try {
        const res = await generatePlan(lat || 40.694, lon || 30.4358);
        const url = `http://localhost:8000${res.data.download_url}`;
        onNewMessage({
          role: "assistant",
          content: `**Acil durum planınız hazır!**\n\nAile bilgilerinize ve konumunuza göre kişiselleştirilmiş PDF planınız oluşturuldu.\n\n[Planı İndir](${url})`,
          tools_used: ["generate_emergency_plan"],
        });
      } catch (err) {
        const detail = err.response?.data?.detail || "Plan oluşturulamadı.";
        onNewMessage({ role: "assistant", content: `Plan oluşturulurken hata: **${detail}**\n\nLütfen önce Ayarlar'dan aile üyelerinizi ekleyin.`, tools_used: [] });
      }
      setIsLoading(false);
      sendingRef.current = false;
      return;
    }

    const { lat, lon } = getLocation();
    const sse = connectSSE(
      trimmed, lat, lon,
      (step) => setThinkingSteps((prev) => [...prev, step]),
      (data) => { onNewMessage({ role: "assistant", content: data.response, tools_used: data.tools_used || [] }); setIsLoading(false); sendingRef.current = false; },
      () => {
        sendMessage(trimmed, lat, lon)
          .then((res) => { onNewMessage({ role: "assistant", content: res.data.response, tools_used: res.data.tools_used || [] }); })
          .catch(() => { onNewMessage({ role: "assistant", content: "Bağlantı hatası oluştu. Lütfen tekrar deneyin.", tools_used: [] }); })
          .finally(() => { setIsLoading(false); sendingRef.current = false; });
      }
    );
    return () => sse?.close();
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); doSend(input); }
  }

  return (
    <div className="flex flex-col h-full">
      <div className="shrink-0" style={{ borderBottom: "1px solid var(--border-default)" }}>
        <QuickActions onAction={doSend} />
      </div>

      <div className="flex-1 overflow-y-auto px-4 py-4">
        {messages.map((msg, i) => {
          const drill = msg.drillId ? drills.find((d) => d.drillId === msg.drillId) : null;
          return (
            <div key={i}>
              <MessageBubble msg={msg} />
              {drill && <DrillCard key={drill.drillId} scenario={drill.scenario} />}
            </div>
          );
        })}
        {isLoading && <TypingIndicator />}
        <div ref={bottomRef} />
      </div>

      <div className="shrink-0 p-4" style={{ borderTop: "1px solid var(--border-default)" }}>
        <div className="flex items-end gap-3">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={isLoading}
            placeholder="Bir soru sorun veya komut yazın..."
            rows={1}
            className="input-field flex-1 resize-none !rounded-2xl !py-3 !px-4"
          />
          <button
            onClick={() => doSend(input)}
            disabled={isLoading || !input.trim()}
            className="shrink-0 w-11 h-11 flex items-center justify-center rounded-full transition-all duration-200 disabled:opacity-40 disabled:cursor-not-allowed hover:scale-105 active:scale-95"
            style={{ background: "var(--red-alert)" }}
          >
            <Send size={18} className="text-white" />
          </button>
        </div>
      </div>
    </div>
  );
}
