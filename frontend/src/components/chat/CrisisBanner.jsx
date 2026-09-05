import React from 'react';
import { AlertTriangle, Phone, ShieldCheck, Wind, ExternalLink } from 'lucide-react';

export default function CrisisBanner({ protocol, onOpenGrounding }) {
  if (!protocol) return null;

  const isCritical = protocol.risk_level === 'CRITICAL';

  return (
    <div className={`p-4 rounded-xl border mb-4 shadow-sm transition-all ${
      isCritical 
        ? 'bg-rose-50/90 border-rose-300 text-rose-950' 
        : 'bg-amber-50/90 border-amber-300 text-amber-950'
    }`}>
      {/* Header */}
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <div className={`p-2 rounded-lg ${isCritical ? 'bg-rose-600 text-white animate-pulse' : 'bg-amber-600 text-white'}`}>
            <AlertTriangle className="w-5 h-5" />
          </div>
          <div>
            <h4 className="font-bold text-sm tracking-tight flex items-center gap-2">
              {isCritical ? 'Immediate Crisis Support Protocol Activated' : 'High Distress Detected - Support Available'}
              <span className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded-full ${
                isCritical ? 'bg-rose-200 text-rose-800' : 'bg-amber-200 text-amber-800'
              }`}>
                {protocol.risk_level} Risk
              </span>
            </h4>
            <p className="text-xs opacity-90 mt-0.5">
              Your safety and life are the absolute top priority. You don't have to face this alone.
            </p>
          </div>
        </div>

        {protocol.grounding_offered && (
          <button
            onClick={onOpenGrounding}
            className="hidden sm:flex items-center gap-1.5 px-3 py-1.5 bg-white border border-slate-300 hover:border-slate-400 text-slate-700 text-xs font-semibold rounded-lg shadow-2xs hover:bg-slate-50 transition-colors"
          >
            <Wind className="w-4 h-4 text-teal-600" />
            <span>Grounding Exercise</span>
          </button>
        )}
      </div>

      {/* Immediate Helplines */}
      {protocol.emergency_contacts && protocol.emergency_contacts.length > 0 && (
        <div className="mt-3.5 pt-3 border-t border-rose-200/60">
          <p className="text-xs font-semibold mb-2 flex items-center gap-1.5 text-rose-900">
            <Phone className="w-3.5 h-3.5" />
            Direct Emergency & Suicide Prevention Helplines:
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {protocol.emergency_contacts.map((contact) => (
              <a
                key={contact.id}
                href={`tel:${contact.phone.replace(/[^0-9+]/g, '')}`}
                className="flex items-center justify-between p-2.5 rounded-lg bg-white border border-rose-200 hover:border-rose-400 hover:shadow-2xs transition-all group"
              >
                <div>
                  <p className="text-xs font-bold text-slate-900 group-hover:text-rose-700 transition-colors">
                    {contact.name}
                  </p>
                  <p className="text-[11px] text-slate-600 font-mono flex items-center gap-1 mt-0.5">
                    <Phone className="w-3 h-3 text-rose-600" />
                    {contact.phone}
                  </p>
                </div>
                <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-rose-50 text-rose-700 border border-rose-100">
                  Call Now
                </span>
              </a>
            ))}
          </div>
        </div>
      )}

      {/* Action list */}
      {protocol.immediate_actions && protocol.immediate_actions.length > 0 && (
        <div className="mt-3 text-xs text-rose-900/90 space-y-1">
          {protocol.immediate_actions.map((act, i) => (
            <p key={i} className="flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-rose-500"></span>
              {act}
            </p>
          ))}
        </div>
      )}

      {protocol.grounding_offered && (
        <div className="mt-3 sm:hidden">
          <button
            onClick={onOpenGrounding}
            className="w-full flex items-center justify-center gap-1.5 px-3 py-2 bg-white border border-slate-300 text-slate-800 text-xs font-semibold rounded-lg shadow-2xs"
          >
            <Wind className="w-4 h-4 text-teal-600" />
            <span>Try Guided Breathing & Grounding Tool</span>
          </button>
        </div>
      )}
    </div>
  );
}
