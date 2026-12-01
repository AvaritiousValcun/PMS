import React, { useEffect, useRef, useState } from 'react';
import { apiClient, extractErrorMessage } from '@/api/client';
import AppShell from '@/layouts/AppShell';

interface Msg {
  role: 'user' | 'assistant';
  content: string;
  label?: string;
}

const CHAR_LIMIT = 1000;

const AssistantPage: React.FC = () => {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Msg[]>([
    { role: 'assistant', content: "Hi, I'm the pension assistant. Ask me about your account, how contributions work, or run a quick simulation — I only read your own records and never move money." },
  ]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [messages]);

  const send = async () => {
    const text = input.trim();
    if (!text || sending) return;
    setMessages((m) => [...m, { role: 'user', content: text }]);
    setInput('');
    setSending(true);
    setError(null);
    try {
      const { data } = await apiClient.post('/ai/chat', { message: text, session_id: sessionId ?? undefined });
      setSessionId(data.session_id);
      setMessages((m) => [...m, { role: 'assistant', content: data.reply, label: data.label }]);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSending(false);
    }
  };

  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  };

  return (
    <AppShell title="AI Assistant">
      <div className="settings-card flex h-[65vh] flex-col overflow-hidden p-0">
        <div className="flex-1 space-y-4 overflow-y-auto p-6">
          {messages.map((m, i) => (
            <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div
                className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm ${
                  m.role === 'user'
                    ? 'bg-[#F3E308] text-[#142229]'
                    : 'border border-[#243C47] bg-[#0D161A] text-[#E8F2F6]'
                }`}
              >
                {m.label && <p className="mb-1 text-[10px] uppercase tracking-wide text-[#6C8494]">{m.label}</p>}
                <p className="whitespace-pre-wrap">{m.content}</p>
              </div>
            </div>
          ))}
          {sending && <p className="text-xs text-[#6C8494]">Thinking…</p>}
          <div ref={bottomRef} />
        </div>

        {error && <div className="mx-6 mb-2 rounded-xl border border-red-800 bg-red-900/20 p-3 text-xs text-red-300">{error}</div>}

        <div className="flex items-end gap-3 border-t border-[#243C47] p-4">
          <textarea
            className="min-h-[44px] flex-1 resize-none rounded-xl border border-[#243C47] bg-[#0D161A] px-3.5 py-2.5 text-sm text-white outline-none focus:border-[#F3E308]"
            placeholder="Ask about your pension, contributions, or how projections work…"
            value={input}
            maxLength={CHAR_LIMIT}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={onKeyDown}
            rows={1}
          />
          <button
            type="button"
            onClick={send}
            disabled={sending || !input.trim()}
            className="h-[44px] rounded-xl bg-[#F3E308] px-5 text-sm font-semibold text-[#142229] hover:opacity-90 disabled:opacity-50"
          >
            Send
          </button>
        </div>
      </div>
      <p className="mt-3 text-xs text-[#6C8494]">
        Answers draw only on your own account data or general information — the assistant cannot change
        balances and simulated projections are clearly labelled.
      </p>
    </AppShell>
  );
};

export default AssistantPage;
