import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import {
  ShieldAlert,
  Users,
  MessageSquare,
  Activity,
  AlertTriangle,
  CheckCircle2,
  BookOpen,
  History,
  Plus,
  Trash2,
  RefreshCw,
  Clock,
  ShieldCheck,
  Lock,
  Cpu,
  Key,
  Save,
  Bot
} from 'lucide-react';

export default function AdminDashboardPage() {
  const [activeTab, setActiveTab] = useState('overview'); // 'overview', 'incidents', 'resources', 'audit', 'ai_config'
  const [metrics, setMetrics] = useState(null);
  const [crisisEvents, setCrisisEvents] = useState([]);
  const [resources, setResources] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [aiConfig, setAiConfig] = useState(null);
  const [geminiInput, setGeminiInput] = useState('');
  const [openaiInput, setOpenaiInput] = useState('');
  const [aiSaveMessage, setAiSaveMessage] = useState('');
  const [loading, setLoading] = useState(true);

  // New resource modal state
  const [newResModal, setNewResModal] = useState(false);
  const [newRes, setNewRes] = useState({
    name: '',
    category: 'Helpline',
    phone: '',
    country: 'Nigeria',
    availability: '24/7',
    description: '',
  });

  const loadData = async () => {
    setLoading(true);
    try {
      const [dash, events, resList, logs, ai] = await Promise.all([
        api.getAdminDashboard(),
        api.getAdminCrisisEvents(),
        api.getResources(),
        api.getAuditLogs(30),
        api.getAiConfig().catch(() => null),
      ]);
      setMetrics(dash);
      setCrisisEvents(events);
      setResources(resList);
      setAuditLogs(logs);
      if (ai) setAiConfig(ai);
    } catch (err) {
      console.error('Failed to fetch admin data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleUpdateEventStatus = async (eventId, newStatus) => {
    const notes = prompt(`Enter clinical resolution notes for marking this crisis incident as "${newStatus}":`);
    if (notes === null) return;
    try {
      await api.updateCrisisEvent(eventId, newStatus, notes);
      loadData();
    } catch (err) {
      alert('Error updating status: ' + err.message);
    }
  };

  const handleCreateResource = async (e) => {
    e.preventDefault();
    try {
      await api.createResource(newRes);
      setNewResModal(false);
      setNewRes({
        name: '',
        category: 'Helpline',
        phone: '',
        country: 'Nigeria',
        availability: '24/7',
        description: '',
      });
      loadData();
    } catch (err) {
      alert('Error creating resource: ' + err.message);
    }
  };

  const handleDeleteResource = async (id) => {
    if (!window.confirm('Delete this crisis resource from the active directory?')) return;
    try {
      await api.deleteResource(id);
      loadData();
    } catch (err) {
      alert('Error deleting resource: ' + err.message);
    }
  };

  const handleSaveAiConfig = async (e) => {
    e.preventDefault();
    setAiSaveMessage('');
    try {
      await api.updateAiConfig({
        gemini_api_key: geminiInput,
        openai_api_key: openaiInput,
      });
      setAiSaveMessage('AI Agent credentials updated and activated successfully!');
      setGeminiInput('');
      setOpenaiInput('');
      loadData();
    } catch (err) {
      alert('Failed to update AI config: ' + err.message);
    }
  };

  if (loading) {
    return <div className="max-w-7xl mx-auto px-4 py-16 text-center text-xs text-slate-400">Loading administrative monitoring console...</div>;
  }

  const stats = metrics?.stats || {};
  const emotions = metrics?.emotion_distribution || [];
  const risks = metrics?.risk_distribution || [];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
      
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-md bg-rose-50 text-rose-700 text-xs font-semibold mb-1 border border-rose-200">
            <ShieldAlert className="w-3.5 h-3.5" />
            <span>Admin Surveillance & Crisis Dispatch</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Clinical & System Control Center</h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Privacy safeguard enforced: Conversation text contents are masked. Only controlled clinical telemetry is reported.
          </p>
        </div>

        <button
          onClick={loadData}
          className="self-start sm:self-auto px-3 py-1.5 rounded-xl bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 text-xs font-semibold flex items-center gap-1.5 shadow-2xs transition-colors"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh Telemetry</span>
        </button>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-slate-200 gap-2">
        {[
          { key: 'overview', label: 'Surveillance Overview', icon: Activity },
          { key: 'incidents', label: `Crisis Incidents (${stats.open_crisis_events} Open)`, icon: AlertTriangle },
          { key: 'resources', label: 'Resource Directory', icon: BookOpen },
          { key: 'ai_config', label: 'AI Agent Engine & LLMs', icon: Cpu },
          { key: 'audit', label: 'Security Audit Logs', icon: History },
        ].map((tab) => {
          const Icon = tab.icon;
          return (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`pb-3 px-3 text-xs font-semibold flex items-center gap-2 border-b-2 transition-all ${
                activeTab === tab.key
                  ? 'border-rose-600 text-rose-700'
                  : 'border-transparent text-slate-500 hover:text-slate-900'
              }`}
            >
              <Icon className="w-4 h-4" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* Tab 1: Overview */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          {/* Top Counters */}
          <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
            <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs">
              <span className="text-xs text-slate-500 font-medium flex items-center gap-1.5">
                <Users className="w-3.5 h-3.5 text-slate-400" /> Users
              </span>
              <p className="text-2xl font-bold text-slate-900 mt-1">{stats.total_users}</p>
            </div>
            <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs">
              <span className="text-xs text-slate-500 font-medium flex items-center gap-1.5">
                <MessageSquare className="w-3.5 h-3.5 text-slate-400" /> Sessions
              </span>
              <p className="text-2xl font-bold text-slate-900 mt-1">{stats.total_conversations}</p>
            </div>
            <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs">
              <span className="text-xs text-slate-500 font-medium flex items-center gap-1.5">
                <Activity className="w-3.5 h-3.5 text-slate-400" /> Total Msgs
              </span>
              <p className="text-2xl font-bold text-slate-900 mt-1">{stats.total_messages}</p>
            </div>
            <div className="p-4 rounded-2xl bg-rose-50/70 border border-rose-200 shadow-2xs">
              <span className="text-xs text-rose-700 font-medium flex items-center gap-1.5">
                <ShieldAlert className="w-3.5 h-3.5 text-rose-600" /> Crisis Events
              </span>
              <p className="text-2xl font-bold text-rose-900 mt-1">{stats.total_crisis_events}</p>
            </div>
            <div className="p-4 rounded-2xl bg-amber-50/70 border border-amber-200 shadow-2xs">
              <span className="text-xs text-amber-700 font-medium flex items-center gap-1.5">
                <AlertTriangle className="w-3.5 h-3.5 text-amber-600" /> Pending Open
              </span>
              <p className="text-2xl font-bold text-amber-900 mt-1">{stats.open_crisis_events}</p>
            </div>
          </div>

          {/* Charts Row */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Emotion Distribution */}
            <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-xs">
              <h3 className="text-sm font-bold text-slate-800 mb-4 flex items-center gap-2">
                <span>System Emotion Telemetry Distribution</span>
              </h3>
              <div className="space-y-2.5">
                {emotions.map((em) => (
                  <div key={em.emotion} className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span className="font-semibold text-slate-700 capitalize">{em.emotion}</span>
                      <span className="text-slate-500 font-mono">{em.percentage}% ({em.count})</span>
                    </div>
                    <div className="w-full h-2 rounded-full bg-slate-100 overflow-hidden">
                      <div
                        className="h-full bg-indigo-500 rounded-full"
                        style={{ width: `${em.percentage}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Risk Triage Spectrum */}
            <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-xs">
              <h3 className="text-sm font-bold text-slate-800 mb-4 flex items-center gap-2">
                <span>Risk Triage Classification Spectrum</span>
              </h3>
              <div className="space-y-4">
                {risks.map((r) => {
                  const colors = {
                    LOW: 'bg-emerald-500',
                    MODERATE: 'bg-yellow-500',
                    HIGH: 'bg-orange-500',
                    CRITICAL: 'bg-rose-600',
                  };
                  return (
                    <div key={r.risk_level} className="space-y-1">
                      <div className="flex justify-between text-xs">
                        <span className="font-bold text-slate-700">{r.risk_level} Risk</span>
                        <span className="text-slate-500 font-mono">{r.percentage}% ({r.count})</span>
                      </div>
                      <div className="w-full h-2.5 rounded-full bg-slate-100 overflow-hidden">
                        <div
                          className={`h-full ${colors[r.risk_level] || 'bg-slate-500'} rounded-full`}
                          style={{ width: `${r.percentage}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>

              <div className="mt-6 p-3 rounded-xl bg-slate-50 border border-slate-200 text-[11px] text-slate-600 leading-relaxed">
                <span className="font-semibold text-slate-800">Operational Policy:</span> Messages scoring Level 2 (HIGH) or Level 3 (CRITICAL) bypass conversational chit-chat, deploy helpline resources, and dispatch crisis alerts.
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Tab 2: Crisis Incidents Queue */}
      {activeTab === 'incidents' && (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
          <div className="p-4 border-b border-slate-100 flex items-center justify-between">
            <div>
              <h3 className="text-sm font-bold text-slate-800">Active Crisis Escalation Queue</h3>
              <p className="text-xs text-slate-500">Confidential clinical review queue for high-risk signals</p>
            </div>
          </div>

          {crisisEvents.length === 0 ? (
            <div className="py-12 text-center text-xs text-slate-400">No crisis incidents recorded.</div>
          ) : (
            <div className="divide-y divide-slate-100">
              {crisisEvents.map((ev) => (
                <div key={ev.id} className="p-4 flex flex-col md:flex-row md:items-center justify-between gap-4 hover:bg-slate-50/50">
                  <div className="space-y-1.5 flex-1">
                    <div className="flex items-center gap-2">
                      <span className={`text-[10px] font-bold px-2 py-0.5 rounded uppercase ${
                        ev.risk_level === 'CRITICAL'
                          ? 'bg-rose-100 text-rose-800 border border-rose-200 animate-pulse'
                          : 'bg-amber-100 text-amber-800 border border-amber-200'
                      }`}>
                        {ev.risk_level}
                      </span>
                      <span className="text-xs font-semibold text-slate-800">
                        User: {ev.user_email_masked}
                      </span>
                      <span className="text-[11px] text-slate-400">
                        {new Date(ev.triggered_at).toLocaleString()}
                      </span>
                    </div>

                    <p className="text-xs text-slate-600 bg-slate-50 p-2.5 rounded-lg border border-slate-200 font-mono">
                      Trigger snippet: "{ev.trigger_snippet}"
                    </p>

                    {ev.resolution_notes && (
                      <p className="text-xs text-emerald-700 bg-emerald-50/60 p-2 rounded-lg border border-emerald-200">
                        <span className="font-semibold">Resolution Notes:</span> {ev.resolution_notes}
                      </p>
                    )}
                  </div>

                  <div className="flex items-center gap-2 shrink-0">
                    {ev.status === 'open' ? (
                      <>
                        <button
                          onClick={() => handleUpdateEventStatus(ev.id, 'acknowledged')}
                          className="px-3 py-1.5 rounded-lg bg-amber-50 hover:bg-amber-100 text-amber-800 border border-amber-200 text-xs font-semibold"
                        >
                          Acknowledge
                        </button>
                        <button
                          onClick={() => handleUpdateEventStatus(ev.id, 'resolved')}
                          className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold"
                        >
                          Mark Resolved
                        </button>
                      </>
                    ) : ev.status === 'acknowledged' ? (
                      <button
                        onClick={() => handleUpdateEventStatus(ev.id, 'resolved')}
                        className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold"
                      >
                        Mark Resolved
                      </button>
                    ) : (
                      <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-lg border border-emerald-200">
                        <CheckCircle2 className="w-3.5 h-3.5" />
                        Resolved
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tab 3: Resource Directory Management */}
      {activeTab === 'resources' && (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
          <div className="p-4 border-b border-slate-100 flex items-center justify-between">
            <div>
              <h3 className="text-sm font-bold text-slate-800">Crisis Directory Management</h3>
              <p className="text-xs text-slate-500">Maintain verified emergency hotlines without retraining AI models</p>
            </div>
            <button
              onClick={() => setNewResModal(true)}
              className="px-3 py-1.5 rounded-xl bg-teal-600 hover:bg-teal-700 text-white text-xs font-semibold flex items-center gap-1.5 shadow-2xs"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Add Resource</span>
            </button>
          </div>

          <div className="divide-y divide-slate-100">
            {resources.map((res) => (
              <div key={res.id} className="p-4 flex items-center justify-between gap-4 hover:bg-slate-50/50">
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <h4 className="font-bold text-xs sm:text-sm text-slate-900">{res.name}</h4>
                    <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-slate-100 text-slate-700">
                      {res.category}
                    </span>
                    <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-teal-50 text-teal-700">
                      {res.country}
                    </span>
                  </div>
                  <p className="text-xs text-slate-600">
                    Phone: <span className="font-mono font-medium text-rose-700">{res.phone}</span> · Availability: {res.availability}
                  </p>
                </div>

                <button
                  onClick={() => handleDeleteResource(res.id)}
                  className="p-1.5 text-slate-400 hover:text-rose-600 rounded-lg hover:bg-rose-50 transition-colors"
                  title="Remove from Directory"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Tab 4: Security Audit Trail */}
      {activeTab === 'audit' && (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
          <div className="p-4 border-b border-slate-100">
            <h3 className="text-sm font-bold text-slate-800">Security & Clinical Audit Trail</h3>
            <p className="text-xs text-slate-500">Immutable audit log of authentications, escalations, and administrative modifications</p>
          </div>

          <div className="divide-y divide-slate-100">
            {auditLogs.map((log) => (
              <div key={log.id} className="p-3.5 text-xs flex items-center justify-between">
                <div>
                  <span className="font-bold text-slate-800">{log.event_type}</span>
                  <p className="text-slate-500 text-[11px] mt-0.5">{log.details}</p>
                </div>
                <span className="text-[11px] text-slate-400 font-mono">
                  {new Date(log.timestamp).toLocaleString()}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Tab 5: AI Agent Engine & LLM Configuration */}
      {activeTab === 'ai_config' && (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden p-6 space-y-6">
          <div className="border-b border-slate-100 pb-4">
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Cpu className="w-5 h-5 text-teal-600" />
              <span>Autonomous AI Agent Engine & Model Providers</span>
            </h3>
            <p className="text-xs text-slate-500 mt-1">
              Connect external LLM models (Google Gemini or OpenAI) or use the autonomous offline Clinical ReAct Agent.
            </p>
          </div>

          {aiSaveMessage && (
            <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-medium">
              {aiSaveMessage}
            </div>
          )}

          {/* Active Model Status */}
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Currently Active AI Agent Engine</span>
              <p className="text-sm font-bold text-teal-800 mt-0.5 flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse"></span>
                {aiConfig?.active_provider || 'Autonomous ReAct Agent (Offline)'}
              </p>
            </div>
            <span className="text-xs font-medium px-2.5 py-1 rounded-full bg-white border border-slate-200 text-slate-700 shadow-2xs">
              ReAct Loop: Active
            </span>
          </div>

          {/* Provider Cards */}
          <form onSubmit={handleSaveAiConfig} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              
              {/* Google Gemini */}
              <div className="p-4 rounded-xl border border-slate-200 bg-white space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="w-7 h-7 rounded-lg bg-blue-50 text-blue-700 flex items-center justify-center font-bold text-xs">
                      G
                    </div>
                    <div>
                      <h4 className="font-bold text-xs text-slate-900">Google Gemini</h4>
                      <p className="text-[10px] text-slate-400">gemini-1.5-flash / gemini-2.0-flash</p>
                    </div>
                  </div>
                  <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${
                    aiConfig?.gemini_configured ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-slate-100 text-slate-500'
                  }`}>
                    {aiConfig?.gemini_configured ? 'Active' : 'Unset'}
                  </span>
                </div>

                <div>
                  <label className="text-[11px] font-semibold text-slate-600 block mb-1">
                    Gemini API Key {aiConfig?.gemini_configured && `(${aiConfig.gemini_masked_key})`}
                  </label>
                  <input
                    type="password"
                    value={geminiInput}
                    onChange={(e) => setGeminiInput(e.target.value)}
                    placeholder="Enter new Gemini API key..."
                    className="w-full p-2 bg-slate-50 border border-slate-200 rounded-lg text-xs"
                  />
                </div>
              </div>

              {/* OpenAI */}
              <div className="p-4 rounded-xl border border-slate-200 bg-white space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="w-7 h-7 rounded-lg bg-emerald-50 text-emerald-700 flex items-center justify-center font-bold text-xs">
                      O
                    </div>
                    <div>
                      <h4 className="font-bold text-xs text-slate-900">OpenAI</h4>
                      <p className="text-[10px] text-slate-400">gpt-4o-mini / gpt-4o</p>
                    </div>
                  </div>
                  <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${
                    aiConfig?.openai_configured ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-slate-100 text-slate-500'
                  }`}>
                    {aiConfig?.openai_configured ? 'Active' : 'Unset'}
                  </span>
                </div>

                <div>
                  <label className="text-[11px] font-semibold text-slate-600 block mb-1">
                    OpenAI API Key {aiConfig?.openai_configured && `(${aiConfig.openai_masked_key})`}
                  </label>
                  <input
                    type="password"
                    value={openaiInput}
                    onChange={(e) => setOpenaiInput(e.target.value)}
                    placeholder="Enter new OpenAI API key..."
                    className="w-full p-2 bg-slate-50 border border-slate-200 rounded-lg text-xs"
                  />
                </div>
              </div>

            </div>

            <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs text-slate-600 flex items-center justify-between">
              <span>Local Ollama Support: http://localhost:11434/api/chat</span>
              <span className="font-semibold text-teal-700">Zero-Token Offline Mode Ready</span>
            </div>

            <div className="flex justify-end pt-2">
              <button
                type="submit"
                className="px-4 py-2 bg-teal-600 hover:bg-teal-700 text-white font-semibold text-xs rounded-xl shadow-xs flex items-center gap-1.5 transition-colors"
              >
                <Save className="w-4 h-4" />
                <span>Save & Activate Provider Credentials</span>
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Add Resource Modal */}
      {newResModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="font-bold text-base text-slate-900 mb-4">Add Crisis Resource</h3>
            <form onSubmit={handleCreateResource} className="space-y-3 text-xs">
              <div>
                <label className="font-semibold text-slate-700 block mb-1">Organization / Line Name</label>
                <input
                  type="text"
                  required
                  value={newRes.name}
                  onChange={(e) => setNewRes({ ...newRes, name: e.target.value })}
                  placeholder="e.g. National Psych Emergency Line"
                  className="w-full p-2 bg-slate-50 border border-slate-200 rounded-lg text-xs"
                />
              </div>
              <div>
                <label className="font-semibold text-slate-700 block mb-1">Category</label>
                <select
                  value={newRes.category}
                  onChange={(e) => setNewRes({ ...newRes, category: e.target.value })}
                  className="w-full p-2 bg-slate-50 border border-slate-200 rounded-lg text-xs"
                >
                  <option value="Helpline">Helpline</option>
                  <option value="Emergency">Emergency</option>
                  <option value="Hospital">Hospital</option>
                  <option value="Counseling">Counseling</option>
                </select>
              </div>
              <div>
                <label className="font-semibold text-slate-700 block mb-1">Phone Number</label>
                <input
                  type="text"
                  required
                  value={newRes.phone}
                  onChange={(e) => setNewRes({ ...newRes, phone: e.target.value })}
                  placeholder="e.g. +234 800 123 4567"
                  className="w-full p-2 bg-slate-50 border border-slate-200 rounded-lg text-xs"
                />
              </div>
              <div>
                <label className="font-semibold text-slate-700 block mb-1">Country</label>
                <input
                  type="text"
                  required
                  value={newRes.country}
                  onChange={(e) => setNewRes({ ...newRes, country: e.target.value })}
                  placeholder="e.g. Nigeria"
                  className="w-full p-2 bg-slate-50 border border-slate-200 rounded-lg text-xs"
                />
              </div>
              <div>
                <label className="font-semibold text-slate-700 block mb-1">Description</label>
                <textarea
                  rows={2}
                  value={newRes.description}
                  onChange={(e) => setNewRes({ ...newRes, description: e.target.value })}
                  placeholder="Emergency psychosocial first aid..."
                  className="w-full p-2 bg-slate-50 border border-slate-200 rounded-lg text-xs"
                />
              </div>
              <div className="flex justify-end gap-2 pt-3">
                <button
                  type="button"
                  onClick={() => setNewResModal(false)}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 text-slate-600 text-xs"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-3 py-1.5 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-xs font-semibold"
                >
                  Save Resource
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
}
