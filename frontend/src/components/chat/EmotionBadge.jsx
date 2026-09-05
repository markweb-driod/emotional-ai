import React from 'react';

const EMOTION_CONFIG = {
  joy: { label: 'Joy', bg: 'bg-amber-50 text-amber-700 border-amber-200' },
  sadness: { label: 'Sadness', bg: 'bg-blue-50 text-blue-700 border-blue-200' },
  anger: { label: 'Anger', bg: 'bg-red-50 text-red-700 border-red-200' },
  fear: { label: 'Fear', bg: 'bg-purple-50 text-purple-700 border-purple-200' },
  anxiety: { label: 'Anxiety', bg: 'bg-orange-50 text-orange-700 border-orange-200' },
  stress: { label: 'Stress', bg: 'bg-yellow-50 text-yellow-800 border-yellow-200' },
  loneliness: { label: 'Loneliness', bg: 'bg-indigo-50 text-indigo-700 border-indigo-200' },
  neutral: { label: 'Neutral', bg: 'bg-slate-50 text-slate-700 border-slate-200' },
  distress: { label: 'Distress', bg: 'bg-rose-50 text-rose-700 border-rose-200' },
};

export default function EmotionBadge({ emotion, confidence, showConfidence = true }) {
  const normEmotion = emotion ? emotion.toLowerCase() : 'neutral';
  const config = EMOTION_CONFIG[normEmotion] || EMOTION_CONFIG.neutral;

  return (
    <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-md text-[11px] font-medium border ${config.bg}`}>
      <span>{config.label}</span>
      {showConfidence && confidence && (
        <span className="opacity-70 text-[10px] font-mono">
          {Math.round(confidence * 100)}%
        </span>
      )}
    </span>
  );
}
