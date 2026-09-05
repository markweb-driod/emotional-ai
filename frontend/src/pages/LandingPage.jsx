import React from 'react';
import { HeartPulse, Shield, Brain, Activity, Lock, PhoneCall, ArrowRight, CheckCircle } from 'lucide-react';

export default function LandingPage({ onStartChat, onOpenResources, onGoToLogin }) {
  return (
    <div className="space-y-16 pb-20">
      
      {/* Hero Section */}
      <section className="relative overflow-hidden pt-12 pb-16 lg:pt-20 lg:pb-24 bg-gradient-to-b from-teal-50/60 via-slate-50 to-white border-b border-slate-200">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 text-center">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-teal-100/70 border border-teal-200 text-teal-800 text-xs font-semibold mb-6">
            <HeartPulse className="w-4 h-4 text-teal-600" />
            <span>Academic Final-Year Project: 8-Layer Safety Architecture</span>
          </div>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold text-slate-900 tracking-tight leading-tight">
            Conversational AI for <br className="hidden sm:inline" />
            <span className="text-teal-600">Emotional Well-Being</span> & Crisis Intervention
          </h1>

          <p className="mt-6 text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed">
            A responsible, clinically-grounded conversational system equipped with real-time ML emotion classification, 
            high-recall crisis detection, and deterministic safety escalation protocols.
          </p>

          <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
            <button
              onClick={onStartChat}
              className="px-6 py-3 rounded-xl bg-teal-600 hover:bg-teal-700 text-white font-semibold text-sm shadow-md shadow-teal-600/20 flex items-center gap-2 transition-all transform active:scale-98"
            >
              <span>Begin Anonymous Chat</span>
              <ArrowRight className="w-4 h-4" />
            </button>
            <button
              onClick={onOpenResources}
              className="px-6 py-3 rounded-xl bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 font-semibold text-sm shadow-2xs flex items-center gap-2 transition-all"
            >
              <PhoneCall className="w-4 h-4 text-rose-600" />
              <span>Emergency Helplines</span>
            </button>
          </div>

          {/* Core highlights banner */}
          <div className="mt-12 pt-8 border-t border-slate-200/70 grid grid-cols-2 md:grid-cols-4 gap-4 text-left">
            <div className="p-3 bg-white/70 rounded-xl border border-slate-200">
              <p className="text-xs text-slate-500 font-medium">Emotion Analysis</p>
              <p className="text-sm font-bold text-slate-900 mt-0.5">9 Emotional States</p>
            </div>
            <div className="p-3 bg-white/70 rounded-xl border border-slate-200">
              <p className="text-xs text-slate-500 font-medium">Safety Triage</p>
              <p className="text-sm font-bold text-slate-900 mt-0.5">Levels 0 to 3 Escalation</p>
            </div>
            <div className="p-3 bg-white/70 rounded-xl border border-slate-200">
              <p className="text-xs text-slate-500 font-medium">Nigeria & Global Hotlines</p>
              <p className="text-sm font-bold text-slate-900 mt-0.5">Verified Helplines</p>
            </div>
            <div className="p-3 bg-white/70 rounded-xl border border-slate-200">
              <p className="text-xs text-slate-500 font-medium">Privacy Architecture</p>
              <p className="text-sm font-bold text-slate-900 mt-0.5">Zero PII & Data Wipe</p>
            </div>
          </div>
        </div>
      </section>

      {/* 8 Technical Layers Breakdown */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6">
        <div className="text-center max-w-3xl mx-auto mb-12">
          <h2 className="text-2xl sm:text-3xl font-bold text-slate-900 tracking-tight">
            Engineered Across 8 Technical Layers
          </h2>
          <p className="text-slate-600 text-sm sm:text-base mt-2">
            Why this is not just a chatbot: ML detection, rule-based safety, deterministic decision routing, and privacy guardrails.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
          {[
            {
              icon: Brain,
              title: '1. Emotion Detection',
              desc: 'Trained TF-IDF text classifier categorizing 9 states (Joy, Anxiety, Stress, Loneliness, Distress, etc.).',
              color: 'text-indigo-600 bg-indigo-50 border-indigo-200'
            },
            {
              icon: Activity,
              title: '2. High-Recall Crisis Model',
              desc: 'Calibrated classifier with asymmetric loss weighting to ensure zero missed self-harm emergencies.',
              color: 'text-rose-600 bg-rose-50 border-rose-200'
            },
            {
              icon: Shield,
              title: '3. Decision Engine',
              desc: 'Evaluates risk score thresholds (Low, Moderate, High, Critical) and routes to appropriate clinical responses.',
              color: 'text-teal-600 bg-teal-50 border-teal-200'
            },
            {
              icon: Lock,
              title: '4. Privacy & Audit',
              desc: 'Automatic PII redaction, PBKDF2 cryptography, masked admin reporting, and on-demand conversation deletion.',
              color: 'text-amber-600 bg-amber-50 border-amber-200'
            },
          ].map((item, idx) => {
            const Icon = item.icon;
            return (
              <div key={idx} className="p-5 rounded-2xl bg-white border border-slate-200 shadow-2xs hover:shadow-md transition-all">
                <div className={`w-10 h-10 rounded-xl flex items-center justify-center border ${item.color} mb-4`}>
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="text-base font-bold text-slate-800">{item.title}</h3>
                <p className="text-xs text-slate-600 mt-2 leading-relaxed">{item.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Safety Notice Callout */}
      <section className="max-w-4xl mx-auto px-4 sm:px-6">
        <div className="p-6 rounded-2xl bg-slate-900 text-white shadow-xl flex flex-col md:flex-row items-center justify-between gap-6">
          <div>
            <h3 className="text-lg font-bold">Important Clinical Boundary Notice</h3>
            <p className="text-xs text-slate-300 mt-1 max-w-xl leading-relaxed">
              This system is designed as an empathetic AI companion and triage tool. It never pretends to be or replaces a licensed mental-health professional. If you or someone you know is in acute danger, immediate human emergency escalation is prioritized.
            </p>
          </div>
          <button
            onClick={onOpenResources}
            className="px-5 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-700 text-white font-semibold text-xs whitespace-nowrap transition-colors"
          >
            Access Helplines
          </button>
        </div>
      </section>

    </div>
  );
}
