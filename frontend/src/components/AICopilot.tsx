import { useState, useRef, useEffect } from 'react';
import { useDispatch } from 'react-redux';
import { AppDispatch } from '../store/store';
import { chatWithCopilot } from '../store/slices/aiSlice';
import type { ComplaintDetail, ChatMessage } from '../types/complaint';

interface AICopilotProps {
  complaint: ComplaintDetail | null;
  onCorrectionsApplied?: (corrections: any[]) => void;
  extractionMessage?: string | null;
  initialText?: string | null;
}

export default function AICopilot({ complaint, onCorrectionsApplied, extractionMessage, initialText }: AICopilotProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [thinking, setThinking] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const dispatch = useDispatch<AppDispatch>();

  // Seed the input area with raw complaint text (only once, before extraction)
  useEffect(() => {
    if (initialText && !input && !complaint?.defect_summary) {
      setInput(initialText);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialText, complaint?.defect_summary]);

  // Show extraction confirmation when message is provided
  useEffect(() => {
    if (extractionMessage) {
      const msg: ChatMessage = { role: 'assistant', content: extractionMessage };
      setMessages((prev) => [...prev, msg]);
    }
  }, [extractionMessage]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || !complaint) return;

    const userMsg: ChatMessage = { role: 'user', content: input };
    setMessages((prev) => [...prev, userMsg]);
    setThinking(true);
    setInput('');

    try {
      const result = await dispatch(chatWithCopilot({
        complaintId: complaint.complaint_id,
        message: input,
      })).unwrap();

      // Show applied corrections if any
      if (result.applied_corrections.length > 0) {
        const correctionMsg: ChatMessage = {
          role: 'assistant',
          content: `✅ Applied ${result.applied_corrections.length} correction(s).`,
        };
        setMessages((prev) => [...prev, correctionMsg]);
        onCorrectionsApplied?.(result.applied_corrections);
      } else {
        // Try to parse structured JSON response
        let displayContent = result.reply;
        try {
          const parsed = JSON.parse(result.reply);
          if (parsed.type === 'risk_explanation') {
            displayContent = `Risk: ${parsed.risk_level}\n${parsed.rationale}`;
          } else if (parsed.type === 'capa_suggestion') {
            displayContent = `CAPA Recommendations:\n• Containment: ${parsed.containment.join(', ')}\n• Corrective: ${parsed.corrective.join(', ')}\n• Preventive: ${parsed.preventive.join(', ')}`;
          } else if (parsed.type === 'summary') {
            displayContent = parsed.narrative;
          } else if (parsed.type === 'root_cause') {
            displayContent = `Root Cause: ${parsed.root_cause}\nContributing Factors: ${parsed.contributing_factors.join(', ')}`;
          } else if (parsed.type === 'message') {
            displayContent = parsed.content;
          }
        } catch {
          // Not JSON, use as-is
        }
        const assistantMsg: ChatMessage = { role: 'assistant', content: displayContent };
        setMessages((prev) => [...prev, assistantMsg]);
      }
    } catch (err) {
      setMessages((prev) => [...prev, {
        role: 'assistant',
        content: 'I apologize, but I was unable to process your request. Please try rephrasing.',
      }]);
    } finally {
      setThinking(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="card flex flex-col h-[500px]">
      <h3 className="text-lg font-semibold mb-3">AI Copilot</h3>
      <p className="text-xs text-gray-500 mb-2">Ask me to fix fields, explain risk, or review data.</p>

      <div className="flex-1 overflow-y-auto space-y-3 mb-3">
        {messages.length === 0 ? (
          <div className="text-center py-6 text-gray-400">
            <span className="text-2xl mb-2">🤖</span>
            <p className="text-xs">Start a conversation about this complaint.</p>
            <p className="text-xs mt-1">Try: "Change batch_lot_number to BMX240602"</p>
          </div>
        ) : (
          messages.map((msg, i) => (
            <div key={i} className={`text-sm ${msg.role === 'user' ? 'text-right' : 'text-left'}`}>
              <div className={`inline-block max-w-[85%] px-3 py-2 rounded-lg ${
                msg.role === 'user'
                  ? 'bg-primary-100 text-primary-900'
                  : 'bg-gray-100 text-gray-800'
              }`}>
                {msg.content}
              </div>
            </div>
          ))
        )}
        {thinking && <ThinkingAnimation />}
        <div ref={bottomRef} />
      </div>

      <div className="flex gap-2">
        <textarea
          className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm resize-none focus:ring-2 focus:ring-primary-200 focus:border-primary-500"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyPress}
          placeholder="Ask the AI copilot..."
          rows={2}
          disabled={thinking || !complaint}
        />
        <button
          onClick={handleSend}
          disabled={thinking || !input.trim() || !complaint}
          className="btn btn-primary px-4"
          aria-label="Send"
        >
          {thinking ? '...' : 'Send'}
        </button>
      </div>
    </div>
  );
}

function ThinkingAnimation() {
  return (
    <div className="flex items-center gap-1 text-xs text-gray-500">
      <span>Thinking</span>
      <span className="dot-animation">.</span>
      <style>{`
        .dot-animation {
          animation: bounce 1.4s ease-in-out infinite both;
        }
        @keyframes bounce {
          0%, 80%, 100% { opacity: 0.25; }
          40% { opacity: 1; }
        }
      `}</style>
    </div>
  );
}
