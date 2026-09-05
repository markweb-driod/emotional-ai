import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import EmotionBadge from '../components/chat/EmotionBadge';
import { BarChart3, TrendingUp, Sparkles, Heart, Calendar } from 'lucide-react';

export default function InsightsPage() {
  const [insights, setInsights] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadInsights();
  }, []);

  const loadInsights = async () => {
    try {
      const data = await api.getPersonalInsights();
      setInsights(data);
    } catch (err) {
      console.error('Failed to load insights:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 text-center text-xs text-slate-400">
        Analyzing your emotional trends...
      </div>
    );
  }

  const total = insights?.total_messages || 0;
  const summary = insights?.emotion_summary || [];
  const recent = insights?.recent_moods || [];

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 space-y-8">
      
      {/* Header */}
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight flex items-center gap-2">
          <BarChart3 className="w-6 h-6 text-teal-600" />
          <span>Your Well-Being Insights</span>
        </h1>
        <p className="text-xs text-slate-500 mt-1">
          Track patterns in how you feel over time to gain self-awareness and practice proactive emotional hygiene.
        </p>
      </div>

      {total === 0 ? (
        <div className="bg-white rounded-2xl p-8 border border-slate-200 text-center">
          <div className="w-12 h-12 rounded-xl bg-teal-50 text-teal-600 flex items-center justify-center mx-auto mb-3">
            <Heart className="w-6 h-6" />
          </div>
          <h3 className="font-bold text-sm text-slate-800">No Check-Ins Logged Yet</h3>
          <p className="text-xs text-slate-500 max-w-sm mx-auto mt-1">
            As you chat with SereneMind, your emotional states will be respectfully analyzed and summarized here.
          </p>
        </div>
      ) : (
        <>
          {/* Summary Stat Card */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs">
              <p className="text-xs text-slate-500 font-medium">Logged Reflections</p>
              <p className="text-2xl font-extrabold text-slate-900 mt-1">{total}</p>
            </div>
            <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs">
              <p className="text-xs text-slate-500 font-medium">Primary State</p>
              <p className="text-base font-bold text-teal-700 capitalize mt-2">
                {summary[0]?.emotion || 'Neutral'} ({summary[0]?.count || 0} times)
              </p>
            </div>
            <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs">
              <p className="text-xs text-slate-500 font-medium">Privacy Status</p>
              <p className="text-xs font-semibold text-emerald-700 mt-2 flex items-center gap-1">
                <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                Visible only to your account
              </p>
            </div>
          </div>

          {/* Emotion Distribution Bar Chart */}
          <div className="p-6 rounded-2xl bg-white border border-slate-200 shadow-xs">
            <h3 className="text-sm font-bold text-slate-800 mb-4 flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-teal-600" />
              <span>Emotional Distribution</span>
            </h3>

            <div className="space-y-3">
              {summary.map((item) => {
                const pct = Math.round((item.count / total) * 100);
                return (
                  <div key={item.emotion} className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span className="font-semibold text-slate-700 capitalize">{item.emotion}</span>
                      <span className="text-slate-500 font-mono">{pct}% ({item.count})</span>
                    </div>
                    <div className="w-full h-2.5 rounded-full bg-slate-100 overflow-hidden">
                      <div
                        className="h-full bg-teal-500 rounded-full transition-all duration-500"
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Recent Mood Timeline */}
          <div className="p-6 rounded-2xl bg-white border border-slate-200 shadow-xs">
            <h3 className="text-sm font-bold text-slate-800 mb-4 flex items-center gap-2">
              <Calendar className="w-4 h-4 text-teal-600" />
              <span>Recent Emotional Timeline</span>
            </h3>

            <div className="divide-y divide-slate-100">
              {recent.slice(0, 10).map((r, i) => (
                <div key={i} className="py-2.5 flex items-center justify-between text-xs">
                  <span className="text-slate-500">
                    {new Date(r.timestamp).toLocaleDateString()} at{' '}
                    {new Date(r.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                  <EmotionBadge emotion={r.emotion} confidence={r.confidence} />
                </div>
              ))}
            </div>
          </div>
        </>
      )}

    </div>
  );
}
