import React, { useState, useEffect } from 'react';
import { X, Wind, Eye, CheckCircle2, RefreshCw } from 'lucide-react';

export default function GroundingModal({ isOpen, onClose }) {
  const [activeTab, setActiveTab] = useState('breathing'); // 'breathing' or 'sensory'
  
  // Box breathing states
  const [phase, setPhase] = useState('Inhale'); // Inhale (4s), Hold (4s), Exhale (4s), Hold (4s)
  const [seconds, setSeconds] = useState(4);
  const [cycleCount, setCycleCount] = useState(0);

  // 5-4-3-2-1 Sensory checklist state
  const [sensoryChecked, setSensoryChecked] = useState({
    see: false,
    touch: false,
    hear: false,
    smell: false,
    affirm: false,
  });

  useEffect(() => {
    if (!isOpen || activeTab !== 'breathing') return;

    const interval = setInterval(() => {
      setSeconds((prev) => {
        if (prev > 1) return prev - 1;

        // Transition phase
        setPhase((currentPhase) => {
          if (currentPhase === 'Inhale') return 'Hold (Top)';
          if (currentPhase === 'Hold (Top)') return 'Exhale';
          if (currentPhase === 'Exhale') return 'Hold (Empty)';
          setCycleCount((c) => c + 1);
          return 'Inhale';
        });
        return 4;
      });
    }, 1000);

    return () => clearInterval(interval);
  }, [isOpen, activeTab]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl max-w-lg w-full shadow-2xl border border-slate-200 overflow-hidden animate-in fade-in zoom-in-95 duration-150">
        
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-teal-100 text-teal-700 flex items-center justify-center">
              <Wind className="w-5 h-5" />
            </div>
            <h3 className="font-bold text-slate-800 text-base">De-escalation & Grounding Tools</h3>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-600 p-1.5 rounded-lg hover:bg-slate-100 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Tab switcher */}
        <div className="flex border-b border-slate-100 bg-slate-50/50 p-1">
          <button
            onClick={() => setActiveTab('breathing')}
            className={`flex-1 py-2 text-xs font-semibold rounded-lg transition-all ${
              activeTab === 'breathing'
                ? 'bg-white text-teal-700 shadow-xs'
                : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            Box Breathing Visualizer
          </button>
          <button
            onClick={() => setActiveTab('sensory')}
            className={`flex-1 py-2 text-xs font-semibold rounded-lg transition-all ${
              activeTab === 'sensory'
                ? 'bg-white text-teal-700 shadow-xs'
                : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            5-4-3-2-1 Sensory Grounding
          </button>
        </div>

        {/* Content */}
        <div className="p-6">
          {activeTab === 'breathing' ? (
            <div className="flex flex-col items-center justify-center py-4 text-center">
              {/* Animated circle */}
              <div className="relative flex items-center justify-center w-48 h-48 my-4">
                <div
                  className={`absolute rounded-full border-4 border-teal-400 bg-teal-50 transition-all duration-1000 ${
                    phase === 'Inhale'
                      ? 'w-44 h-44 opacity-90 scale-105 shadow-lg shadow-teal-100'
                      : phase.startsWith('Hold')
                      ? 'w-44 h-44 opacity-100 scale-100'
                      : 'w-24 h-24 opacity-60 scale-90'
                  }`}
                />
                <div className="relative z-10 flex flex-col items-center">
                  <span className="text-3xl font-extrabold text-teal-800">{seconds}s</span>
                  <span className="text-sm font-semibold uppercase tracking-wider text-teal-700 mt-1">
                    {phase}
                  </span>
                </div>
              </div>

              <p className="text-xs text-slate-500 max-w-xs mt-2">
                Deep paced breathing stimulates the vagus nerve and activates the parasympathetic nervous system to lower heart rate and reduce acute stress.
              </p>
              <div className="mt-4 inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-100 text-[11px] text-slate-600 font-medium">
                <RefreshCw className="w-3 h-3" />
                Completed Cycles: {cycleCount}
              </div>
            </div>
          ) : (
            <div className="space-y-3">
              <p className="text-xs text-slate-500 mb-4">
                Use your five senses to ground your mind in the present physical moment and disrupt spiral thoughts:
              </p>

              {[
                { key: 'see', count: 5, label: 'Look around and notice 5 things you can SEE' },
                { key: 'touch', count: 4, label: 'Feel 4 physical sensations you can TOUCH' },
                { key: 'hear', count: 3, label: 'Listen carefully for 3 sounds you can HEAR' },
                { key: 'smell', count: 2, label: 'Identify 2 distinct things you can SMELL' },
                { key: 'affirm', count: 1, label: 'Say 1 kind truth about yourself: "I am safe right now"' },
              ].map((step) => {
                const checked = sensoryChecked[step.key];
                return (
                  <div
                    key={step.key}
                    onClick={() => setSensoryChecked((prev) => ({ ...prev, [step.key]: !prev[step.key] }))}
                    className={`p-3 rounded-xl border flex items-center justify-between cursor-pointer transition-all ${
                      checked
                        ? 'bg-teal-50/70 border-teal-300 text-teal-900'
                        : 'bg-slate-50 border-slate-200 text-slate-700 hover:border-slate-300'
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <span className={`w-7 h-7 rounded-lg flex items-center justify-center font-bold text-xs ${
                        checked ? 'bg-teal-600 text-white' : 'bg-slate-200 text-slate-700'
                      }`}>
                        {step.count}
                      </span>
                      <span className={`text-xs font-medium ${checked ? 'line-through opacity-80' : ''}`}>
                        {step.label}
                      </span>
                    </div>
                    <CheckCircle2 className={`w-5 h-5 ${checked ? 'text-teal-600' : 'text-slate-300'}`} />
                  </div>
                );
              })}

              <button
                onClick={() => setSensoryChecked({ see: false, touch: false, hear: false, smell: false, affirm: false })}
                className="text-[11px] text-slate-500 hover:text-slate-800 underline block text-center pt-2 w-full"
              >
                Reset Exercise
              </button>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-3.5 bg-slate-50 border-t border-slate-100 flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-900 text-white text-xs font-semibold transition-colors"
          >
            I Feel Calmer, Return to Chat
          </button>
        </div>

      </div>
    </div>
  );
}
