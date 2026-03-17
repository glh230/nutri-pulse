'use client';
import { useState } from 'react';
import { Meal } from '@/lib/types';
import { deleteMeal } from '@/lib/api';

interface Props {
  meal: Meal;
  token: string;
  onDelete: () => void;
}

const MEAL_EMOJIS: Record<string, string> = {
  breakfast: '🌅',
  lunch: '☀️',
  dinner: '🌙',
  snack: '🍎',
};

export default function MealCard({ meal, token, onDelete }: Props) {
  const [expanded, setExpanded] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const handleDelete = async () => {
    if (!confirm('Delete this meal?')) return;
    setDeleting(true);
    try {
      await deleteMeal(token, meal.id);
      onDelete();
    } catch {
      alert('Failed to delete meal.');
      setDeleting(false);
    }
  };

  const time = new Date(meal.eaten_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
      <div
        className="flex items-center justify-between p-4 cursor-pointer hover:bg-gray-50 transition-colors"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="flex items-center gap-3">
          <span className="text-2xl">{MEAL_EMOJIS[meal.meal_type] || '🍽️'}</span>
          <div>
            <p className="font-semibold text-gray-800 capitalize">
              {meal.name || meal.meal_type}
            </p>
            <p className="text-sm text-gray-400">{time}</p>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <div className="text-right">
            <p className="font-bold text-green-600">{Math.round(meal.total_calories)} kcal</p>
            <p className="text-xs text-gray-400">
              P:{Math.round(meal.total_protein_g)}g · C:{Math.round(meal.total_carbs_g)}g · F:{Math.round(meal.total_fat_g)}g
            </p>
          </div>
          <button
            onClick={(e) => { e.stopPropagation(); handleDelete(); }}
            disabled={deleting}
            className="text-red-400 hover:text-red-600 text-sm transition-colors disabled:opacity-40"
            aria-label="Delete meal"
          >
            {deleting ? '⏳' : '🗑️'}
          </button>
        </div>
      </div>

      {/* Expandable items */}
      {expanded && meal.items.length > 0 && (
        <div className="border-t border-gray-100 px-4 py-3 bg-gray-50">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-gray-400 text-xs uppercase">
                <th className="text-left pb-2">Food</th>
                <th className="text-right pb-2">Amount</th>
                <th className="text-right pb-2">Kcal</th>
                <th className="text-right pb-2">Protein</th>
                <th className="text-right pb-2">Carbs</th>
              </tr>
            </thead>
            <tbody>
              {meal.items.map(item => (
                <tr key={item.id} className="border-t border-gray-100">
                  <td className="py-1 text-gray-700">{item.food_name}</td>
                  <td className="py-1 text-right text-gray-500">{item.quantity}{item.unit}</td>
                  <td className="py-1 text-right text-gray-700">{Math.round(item.calories)}</td>
                  <td className="py-1 text-right text-blue-500">{Math.round(item.protein_g)}g</td>
                  <td className="py-1 text-right text-yellow-500">{Math.round(item.carbs_g)}g</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
