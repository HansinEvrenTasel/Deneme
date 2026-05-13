import { useState } from "react";
import { Brain, X } from "lucide-react";
import ChatPanel from "../components/ChatPanel";
import ThinkingPanel from "../components/ThinkingPanel";

const WELCOME_MESSAGE = {
  role: "assistant",
  content:
    "Merhaba! Ben **AfetHazır AI**. Aileniz için kişiselleştirilmiş deprem hazırlık planı oluşturmamı ister misiniz?\n\nBaşlamak için aile bilgilerinizi girebilir veya herhangi bir soru sorabilirsiniz.",
  tools_used: [],
};

export default function ChatPage() {
  const [messages, setMessages] = useState([WELCOME_MESSAGE]);
  const [thinkingSteps, setThinkingSteps] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [showThinking, setShowThinking] = useState(false);

  function handleNewMessage(msg) {
    setMessages((prev) => [...prev, msg]);
  }

  return (
    <div className="flex h-full">
      <div className="flex-[3] min-w-0 flex flex-col" style={{ borderRight: "1px solid var(--border-default)" }}>
        <ChatPanel
          messages={messages}
          onNewMessage={handleNewMessage}
          isLoading={isLoading}
          setIsLoading={setIsLoading}
          thinkingSteps={thinkingSteps}
          setThinkingSteps={setThinkingSteps}
        />
      </div>

      <div
        className={`${
          showThinking ? "fixed inset-0 z-40" : "hidden"
        } md:static md:flex md:flex-[2] md:min-w-0`}
        style={showThinking ? { background: "var(--bg-primary)" } : {}}
      >
        <div className="flex flex-col w-full h-full">
          <button
            onClick={() => setShowThinking(false)}
            className="md:hidden self-end m-3 p-1.5 rounded-lg transition-colors"
            style={{ background: "var(--bg-elevated)", color: "var(--text-secondary)" }}
          >
            <X size={16} />
          </button>
          <ThinkingPanel steps={thinkingSteps} isLoading={isLoading} />
        </div>
      </div>

      <button
        onClick={() => setShowThinking(true)}
        className="md:hidden fixed top-3 right-3 z-30 flex items-center gap-1.5 px-3 py-2 rounded-xl glass text-xs font-body transition-all duration-200"
        style={{ color: "var(--text-secondary)" }}
      >
        <Brain size={14} />
        {thinkingSteps.length > 0 && (
          <span className="w-4 h-4 rounded-full text-[10px] flex items-center justify-center font-bold"
            style={{ background: "var(--red-alert)", color: "white" }}>
            {thinkingSteps.length}
          </span>
        )}
      </button>
    </div>
  );
}
