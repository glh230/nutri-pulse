'use client';

interface Props {
  percent: number;   // 0–100
  actual: number;    // kcal consumed
  target: number;    // kcal target
}

/**
 * SVG donut chart showing calorie progress.
 * Color: green when under target, amber when 90-100%, red when over.
 */
export default function NutritionRing({ percent, actual, target }: Props) {
  const r = 52;
  const circumference = 2 * Math.PI * r;
  const dashOffset = circumference * (1 - Math.min(percent, 100) / 100);

  const color =
    percent >= 110 ? '#ef4444' :
    percent >= 90  ? '#f59e0b' :
    '#22c55e';

  return (
    <div className="flex flex-col items-center gap-1">
      <svg width="140" height="140" viewBox="0 0 140 140">
        {/* Background track */}
        <circle cx="70" cy="70" r={r} fill="none" stroke="#e5e7eb" strokeWidth="14" />
        {/* Progress arc */}
        <circle
          cx="70" cy="70" r={r}
          fill="none"
          stroke={color}
          strokeWidth="14"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={dashOffset}
          transform="rotate(-90 70 70)"
          style={{ transition: 'stroke-dashoffset 0.5s ease' }}
        />
        {/* Center text */}
        <text x="70" y="65" textAnchor="middle" fontSize="22" fontWeight="700" fill={color}>
          {actual}
        </text>
        <text x="70" y="82" textAnchor="middle" fontSize="11" fill="#9ca3af">
          / {target} kcal
        </text>
        <text x="70" y="98" textAnchor="middle" fontSize="11" fill={color}>
          {percent}%
        </text>
      </svg>
      <span className="text-sm text-gray-500 font-medium">Calories</span>
    </div>
  );
}
