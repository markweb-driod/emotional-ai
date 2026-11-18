import React, { useState } from 'react';
import { ChevronDown, ChevronUp, Cpu, Wrench, BrainCircuit, Sparkles } from 'lucide-react';

export default function AgentThoughtTrace({ trace }) {
  const [expanded, setExpanded] = useState(false);

  if (!trace) return null;

  return (
    <div className="mt-2 text-xs border border-slate-200/80 rounded-xl bg-slate-50/70 overflow-hidden shadow-2xs">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full px-3 py-2 flex items-center justify-between text-slate-600 hover:text-slate-900 hover:bg-slate-100/60 transition-colors"
      >
        <div className="flex items-center gap-1.5 font-semibold text-[11px] text-teal-800">
          <BrainCircuit className="w-3.5 h-3.5 text-teal-600" />
          <span>Agent Deliberation & Thought Process</span>
          {trace.provider_used === 'Google Gemini' ? (
            <span className="ml-1 text-[10px] font-medium px-2 py-0.5 rounded-full bg-blue-100 text-blue-800 border border-blue-200 flex items-center gap-1">
              <Sparkles className="w-2.5 h-2.5 text-blue-600" />
              Google Gemini ({trace.model_name || 'gemini-2.5-flash'})
            </span>
          ) : (
            <span className="ml-1 text-[10px] font-normal px-2 py-0.5 rounded-full bg-slate-200/70 text-slate-700">
              {trace.model_name || trace.provider_used}
            </span>
          )}
        </div>
        {expanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
      </button>

      {expanded && (
        <div className="p-3 border-t border-slate-200/60 space-y-2.5 bg-white text-slate-700 animate-in fade-in duration-100">
          
          {/* Clinical Deliberation Reasoning */}
          <div>
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block mb-1">
              Clinical Thought Chain
            </span>
            <p className="text-[11px] bg-slate-50 p-2 rounded-lg border border-slate-100 leading-relaxed font-mono text-slate-700">
              {trace.thought_process}
            </p>
          </div>

          {/* Tools Executed */}
          {trace.tools_invoked && trace.tools_invoked.length > 0 && (
            <div>
              <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block mb-1 flex items-center gap-1">
                <Wrench className="w-3 h-3 text-slate-400" />
                Tools Invoked by Agent
              </span>
              <div className="flex flex-wrap gap-1.5">
                {trace.tools_invoked.map((t, idx) => (
                  <span
                    key={idx}
                    className="inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 border border-slate-200 font-medium"
                  >
                    <span className="w-1.5 h-1.5 rounded-full bg-teal-500"></span>
                    {t.tool}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Cognitive Distortions Identified */}
          {trace.cognitive_distortions && trace.cognitive_distortions.length > 0 && (
            <div>
              <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block mb-1 flex items-center gap-1">
                <Sparkles className="w-3 h-3 text-amber-500" />
                CBT Cognitive Patterns Noted
              </span>
              <div className="flex flex-wrap gap-1.5">
                {trace.cognitive_distortions.map((d, idx) => (
                  <span
                    key={idx}
                    className="text-[10px] px-2 py-0.5 rounded-md bg-amber-50 text-amber-800 border border-amber-200 font-semibold"
                  >
                    {d}
                  </span>
                ))}
              </div>
            </div>
          )}

        </div>
      )}
    </div>
  );
}
