'use client';

interface Props {
  label: string;
  actual: number;
  target: number;
  color: 'blue' | 'yellow' | 'orange' | 'cyan' | 'green';
  unit: string;
}

const COLOR_MAP = {
  blue:   { bar: 'bg-blue-500',   text: 'text-blue-600' },
  yellow: { bar: 'bg-yellow-400', text: 'text-yellow-600' },
  orange: { bar: 'bg-orange-400', text: 'text-orange-600' },
  cyan:   { bar: 'bg-cyan-400',   text: 'text-cyan-600' },
  green:  { bar: 'bg-green-500',  text: 'text-green-600' },
};

export default function MacroBar({ label, actual, target, color, unit }: Props) {
  const pct = target > 0 ? Math.min(100, Math.round((actual / target) * 100)) : 0;
  const { bar, text } = COLOR_MAP[color];

  return (
    <div className="space-y-1">
      <div className="flex justify-between text-sm">
        <span className="font-medium text-gray-700">{label}</span>
        <span className={`font-semibold ${text}`}>
          {Math.round(actual)}{unit} <span className="text-gray-400 font-normal">/ {Math.round(target)}{unit}</span>
        </span>
      </div>
      <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
        <div
          className={`h-full ${bar} rounded-full transition-all duration-500`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}
