'use client';
import { useState, useRef, useEffect } from 'react';
import { CoachMessage } from '@/lib/types';

interface Props {
  history: CoachMessage[];
  onSendMessage: (msg: string) => void;
}

const SUGGESTED_PROMPTS = [
  "What should I eat for dinner to hit my protein goal?",
  "Am I on track today?",
  "Suggest a high-protein breakfast under 400 calories.",
  "Why is fiber important?",
];

/**
 * AICoach — chat interface for the NutriPulse AI nutrition coach.
 */
export default function AICoach({ history, onSendMessage }: Props) {
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [history]);

  const handleSend = async () => {
    if (!input.trim() || sending) return;
    const msg = input.trim();
    setInput('');
    setSending(true);
    await onSendMessage(msg);
    setSending(false);
  };

  const handleKey = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-gray-100 flex flex-col" style={{ height: '520px' }}>
      {/* Header */}
      <div className="border-b border-gray-100 px-5 py-3 flex items-center gap-2">
        <span className="text-xl">🤖</span>
        <div>
          <p className="font-semibold text-gray-700 text-sm">NutriPulse Coach</p>
          <p className="text-xs text-green-500">● Online</p>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto chat-scroll p-4 space-y-3">
        {history.length === 0 ? (
          <div className="space-y-3">
            <div className="flex gap-2">
              <span className="text-xl">🤖</span>
              <div className="bg-green-50 rounded-xl rounded-tl-none px-4 py-3 max-w-[80%]">
                <p className="text-sm text-gray-700">
                  Hi! I'm your NutriPulse coach. Ask me anything about nutrition, your daily goals, or what to eat next. 🥦
                </p>
              </div>
            </div>
            {/* Suggested prompts */}
            <div className="pl-9 space-y-1">
              {SUGGESTED_PROMPTS.map(p => (
                <button
                  key={p}
                  onClick={() => { setInput(p); }}
                  className="block text-left text-xs text-green-600 bg-green-50 hover:bg-green-100 rounded-lg px-3 py-1.5 transition-colors"
                >
                  {p}
                </button>
              ))}
            </div>
          </div>
        ) : (
          history.map((msg, i) => (
            <div
              key={i}
              className={`flex gap-2 ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}
            >
              <span className="text-xl self-end">{msg.role === 'user' ? '🧑' : '🤖'}</span>
              <div
                className={`rounded-xl px-4 py-3 max-w-[80%] text-sm leading-relaxed ${
                  msg.role === 'user'
                    ? 'bg-green-600 text-white rounded-tr-none'
                    : 'bg-gray-100 text-gray-700 rounded-tl-none'
                }`}
              >
                {msg.content}
              </div>
            </div>
          ))
        )}
        {sending && (
          <div className="flex gap-2">
            <span className="text-xl">🤖</span>
            <div className="bg-gray-100 rounded-xl rounded-tl-none px-4 py-3">
              <div className="flex gap-1 items-center">
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
              </div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="border-t border-gray-100 p-3 flex gap-2">
        <textarea
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKey}
          placeholder="Ask your coach anything…"
          rows={1}
          className="flex-1 resize-none border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-green-300"
        />
        <button
          onClick={handleSend}
          disabled={!input.trim() || sending}
          className="px-4 py-2 bg-green-600 text-white rounded-xl text-sm font-semibold hover:bg-green-700 transition-colors disabled:opacity-40"
        >
          Send
        </button>
      </div>
    </div>
  );
}
