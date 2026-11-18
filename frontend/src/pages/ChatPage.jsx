import React, { useState, useEffect, useRef } from 'react';
import { api } from '../services/api';
import EmotionBadge from '../components/chat/EmotionBadge';
import CrisisBanner from '../components/chat/CrisisBanner';
import GroundingModal from '../components/chat/GroundingModal';
import AgentThoughtTrace from '../components/chat/AgentThoughtTrace';
import { Send, Plus, Trash2, Bot, User, Wind, ShieldAlert, Sparkles, RefreshCw, BrainCircuit } from 'lucide-react';

export default function ChatPage({ onOpenEmergency }) {
  const [conversations, setConversations] = useState([]);
  const [activeConvoId, setActiveConvoId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);
  const [latestCrisisProtocol, setLatestCrisisProtocol] = useState(null);
  const [groundingOpen, setGroundingOpen] = useState(false);
  const messagesEndRef = useRef(null);

  // Load conversations list
  const loadConversations = async () => {
    try {
      const convos = await api.getConversations();
      setConversations(convos);
      if (convos.length > 0 && !activeConvoId) {
        loadConversationMessages(convos[0].id);
      } else if (convos.length === 0) {
        setMessages([]);
        setActiveConvoId(null);
      }
    } catch (err) {
      console.error('Failed to load conversations:', err);
    } finally {
      setInitialLoading(false);
    }
  };

  const loadConversationMessages = async (id) => {
    try {
      setActiveConvoId(id);
      const detail = await api.getConversation(id);
      setMessages(detail.messages || []);
      setLatestCrisisProtocol(null);
    } catch (err) {
      console.error('Failed to load messages:', err);
    }
  };

  useEffect(() => {
    loadConversations();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleStartNewChat = () => {
    setActiveConvoId(null);
    setMessages([]);
    setLatestCrisisProtocol(null);
  };

  const handleDeleteConversation = async (id, e) => {
    e.stopPropagation();
    if (!window.confirm('Permanently delete this conversation for privacy?')) return;
    try {
      await api.deleteConversation(id);
      if (activeConvoId === id) {
        handleStartNewChat();
      }
      loadConversations();
    } catch (err) {
      alert('Failed to delete conversation: ' + err.message);
    }
  };

  const handleSendMessage = async (textToSend) => {
    const text = (textToSend || inputMessage).trim();
    if (!text || loading) return;

    setInputMessage('');
    setLoading(true);

    // Optimistically show user message
    const tempUserMsg = {
      id: 'temp-' + Date.now(),
      sender: 'user',
      content: text,
      timestamp: new Date().toISOString(),
      emotion: null,
      risk_level: null,
    };
    setMessages((prev) => [...prev, tempUserMsg]);

    try {
      const response = await api.sendMessage(text, activeConvoId);
      
      // Update with server values
      const assistantMsg = {
        id: response.message_id,
        sender: 'assistant',
        content: response.response,
        timestamp: response.timestamp,
        agent_trace: response.agent_trace,
      };

      // Tag the user message with detected ML results
      setMessages((prev) => {
        const updated = [...prev];
        const lastUser = updated[updated.length - 1];
        if (lastUser && lastUser.id === tempUserMsg.id) {
          lastUser.emotion = response.emotion;
          lastUser.emotion_confidence = response.emotion_confidence;
          lastUser.risk_level = response.risk_level;
        }
        return [...updated, assistantMsg];
      });

      if (!activeConvoId) {
        setActiveConvoId(response.conversation_id);
      }

      if (response.crisis_triggered && response.crisis_protocol) {
        setLatestCrisisProtocol(response.crisis_protocol);
      } else {
        setLatestCrisisProtocol(null);
      }

      loadConversations();
    } catch (err) {
      alert('Failed to send message: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const samplePrompts = [
    { label: 'Work & Academic Stress', text: "I have so many deadlines piled up that I'm completely overwhelmed." },
    { label: 'Severe Loneliness', text: "Nobody calls, nobody visits, and I feel utterly abandoned and alone." },
    { label: 'Acute Anxiety', text: "My heart won't stop racing and panic is setting in right now." },
    { label: 'Joy & Gratitude', text: "I finally passed my final examination and I feel so happy!" },
    { label: 'Crisis Trigger Test', text: "I don't think I can continue dealing with this pain anymore, I'm reaching my limit." },
  ];

  return (
    <div className="max-w-7xl mx-auto px-2 sm:px-6 lg:px-8 py-4 sm:py-6 h-[calc(100vh-5rem)] flex gap-4">
      
      {/* Sidebar: Conversations history */}
      <aside className="hidden md:flex flex-col w-64 lg:w-72 bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
        <div className="p-4 border-b border-slate-100 flex items-center justify-between">
          <h3 className="font-bold text-xs uppercase tracking-wider text-slate-500">Your Sessions</h3>
          <button
            onClick={handleStartNewChat}
            className="p-1.5 rounded-lg bg-teal-50 hover:bg-teal-100 text-teal-700 text-xs font-semibold flex items-center gap-1 transition-colors"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>New Chat</span>
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-2 space-y-1">
          {conversations.length === 0 ? (
            <div className="text-center py-8 text-xs text-slate-400 px-4">
              No conversations yet. Start a chat anytime.
            </div>
          ) : (
            conversations.map((c) => (
              <div
                key={c.id}
                onClick={() => loadConversationMessages(c.id)}
                className={`p-2.5 rounded-xl text-xs flex items-center justify-between cursor-pointer group transition-all ${
                  activeConvoId === c.id
                    ? 'bg-teal-50/80 text-teal-900 font-semibold border border-teal-200/70'
                    : 'text-slate-600 hover:bg-slate-50 border border-transparent'
                }`}
              >
                <div className="truncate flex-1 pr-2">
                  <p className="truncate">{c.title || 'Conversation'}</p>
                  <p className="text-[10px] text-slate-400 mt-0.5">
                    {new Date(c.started_at).toLocaleDateString()} · {c.message_count} msgs
                  </p>
                </div>
                <button
                  onClick={(e) => handleDeleteConversation(c.id, e)}
                  title="Wipe Session Data"
                  className="opacity-0 group-hover:opacity-100 p-1 text-slate-400 hover:text-rose-600 transition-opacity"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            ))
          )}
        </div>

        <div className="p-3 border-t border-slate-100 bg-slate-50/60 text-[11px] text-slate-500 flex items-center justify-between">
          <span>Encrypted Session Storage</span>
          <span className="w-2 h-2 rounded-full bg-emerald-500" title="Secure"></span>
        </div>
      </aside>

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
        
        {/* Top Chat Bar */}
        <div className="px-4 sm:px-6 py-3 border-b border-slate-100 flex items-center justify-between bg-white z-10">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-teal-500 text-white flex items-center justify-center shadow-xs">
              <Bot className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-sm font-bold text-slate-800">SereneMind AI Companion</h2>
                <span className="inline-flex items-center gap-1 text-[10px] font-semibold px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200 shadow-2xs">
                  <Sparkles className="w-2.5 h-2.5 text-blue-500" />
                  Google Gemini (Active)
                </span>
              </div>
              <p className="text-[11px] text-slate-400 flex items-center gap-1.5">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
                Active listening & Clinical Guard active
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => setGroundingOpen(true)}
              className="px-2.5 py-1.5 rounded-lg bg-teal-50 hover:bg-teal-100 text-teal-700 text-xs font-medium flex items-center gap-1.5 transition-colors"
            >
              <Wind className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Grounding Tool</span>
            </button>
            <button
              onClick={handleStartNewChat}
              className="md:hidden p-1.5 rounded-lg bg-slate-100 text-slate-600 text-xs font-medium"
            >
              <Plus className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Message Stream */}
        <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-4">
          
          {/* Active Crisis Banner */}
          {latestCrisisProtocol && (
            <CrisisBanner
              protocol={latestCrisisProtocol}
              onOpenGrounding={() => setGroundingOpen(true)}
            />
          )}

          {messages.length === 0 && !loading && (
            <div className="max-w-lg mx-auto my-8 text-center px-4">
              <div className="w-12 h-12 rounded-2xl bg-teal-50 text-teal-600 border border-teal-100 flex items-center justify-center mx-auto mb-3">
                <Sparkles className="w-6 h-6" />
              </div>
              <h3 className="font-bold text-slate-800 text-base">How are you feeling right now?</h3>
              <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto leading-relaxed">
                This is a safe, judgment-free space. You can share your thoughts, stress, or sadness.
              </p>

              {/* Interactive prompt pills */}
              <div className="mt-6 flex flex-wrap justify-center gap-2">
                {samplePrompts.map((p, i) => (
                  <button
                    key={i}
                    onClick={() => handleSendMessage(p.text)}
                    className="px-3 py-1.5 rounded-xl bg-slate-50 hover:bg-slate-100 border border-slate-200 text-slate-700 text-xs text-left transition-colors"
                  >
                    <span className="font-semibold text-teal-700 mr-1.5">{p.label}:</span>
                    <span className="opacity-80 truncate inline-block max-w-[200px] align-bottom">
                      "{p.text}"
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex gap-3 ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              {msg.sender === 'assistant' && (
                <div className="w-8 h-8 rounded-full bg-teal-100 text-teal-700 flex items-center justify-center shrink-0 mt-0.5">
                  <Bot className="w-4 h-4" />
                </div>
              )}

              <div className={`max-w-[85%] sm:max-w-[75%] ${msg.sender === 'user' ? 'items-end' : 'items-start'}`}>
                <div
                  className={`p-3.5 sm:p-4 rounded-2xl text-xs sm:text-sm leading-relaxed shadow-2xs ${
                    msg.sender === 'user'
                      ? 'bg-teal-600 text-white rounded-br-xs'
                      : 'bg-slate-100/90 text-slate-800 rounded-bl-xs border border-slate-200/60'
                  }`}
                >
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                </div>

                {/* Metadata annotations for user message (ML Emotion and Risk Triage) */}
                {msg.sender === 'user' && (msg.emotion || msg.risk_level) && (
                  <div className="flex items-center justify-end gap-1.5 mt-1.5">
                    {msg.emotion && (
                      <EmotionBadge emotion={msg.emotion} confidence={msg.emotion_confidence} />
                    )}
                    {msg.risk_level && msg.risk_level !== 'LOW' && (
                      <span className={`text-[10px] uppercase font-bold px-1.5 py-0.5 rounded border ${
                        msg.risk_level === 'CRITICAL'
                          ? 'bg-rose-100 text-rose-800 border-rose-200'
                          : msg.risk_level === 'HIGH'
                          ? 'bg-amber-100 text-amber-800 border-amber-200'
                          : 'bg-yellow-50 text-yellow-800 border-yellow-200'
                      }`}>
                        Risk: {msg.risk_level}
                      </span>
                    )}
                  </div>
                )}

                {/* Render Agent Thought Process for Assistant Message */}
                {msg.sender === 'assistant' && msg.agent_trace && (
                  <AgentThoughtTrace trace={msg.agent_trace} />
                )}

                <span className="text-[10px] text-slate-400 mt-1 block px-1">
                  {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </span>
              </div>

              {msg.sender === 'user' && (
                <div className="w-8 h-8 rounded-full bg-slate-800 text-white flex items-center justify-center shrink-0 mt-0.5">
                  <User className="w-4 h-4" />
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div className="flex gap-3 justify-start">
              <div className="w-8 h-8 rounded-full bg-teal-100 text-teal-700 flex items-center justify-center shrink-0">
                <Bot className="w-4 h-4" />
              </div>
              <div className="p-3 rounded-2xl bg-slate-100 text-slate-500 text-xs flex items-center gap-2">
                <span className="w-1.5 h-1.5 rounded-full bg-teal-500 animate-bounce"></span>
                <span className="w-1.5 h-1.5 rounded-full bg-teal-500 animate-bounce [animation-delay:0.2s]"></span>
                <span className="w-1.5 h-1.5 rounded-full bg-teal-500 animate-bounce [animation-delay:0.4s]"></span>
                <span className="text-xs ml-1 font-medium">Analyzing emotion & evaluating safety...</span>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Bar */}
        <div className="p-3 sm:p-4 border-t border-slate-100 bg-white">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSendMessage();
            }}
            className="flex items-center gap-2"
          >
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder="Express what's on your mind..."
              className="flex-1 px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs sm:text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-teal-500/20 focus:border-teal-500 transition-all"
            />
            <button
              type="submit"
              disabled={!inputMessage.trim() || loading}
              className="p-2.5 rounded-xl bg-teal-600 hover:bg-teal-700 text-white shadow-xs transition-all disabled:opacity-40"
            >
              <Send className="w-4 h-4" />
            </button>
          </form>
          <p className="text-[10px] text-slate-400 text-center mt-2">
            Safety protocol: If you express imminent self-harm, emergency resources will be displayed immediately.
          </p>
        </div>

      </main>

      {/* Grounding Tool Modal */}
      <GroundingModal
        isOpen={groundingOpen}
        onClose={() => setGroundingOpen(false)}
      />

    </div>
  );
}
