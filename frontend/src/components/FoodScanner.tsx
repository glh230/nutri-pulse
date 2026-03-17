'use client';
import { useState, useRef } from 'react';
import { analyzeFoodPhoto, createMealManual } from '@/lib/api';

interface Props {
  token: string;
  onMealAdded: () => void;
}

interface FoodItem {
  name: string;
  quantity: number;
  unit: string;
  calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
  fiber_g: number;
  sugar_g: number;
}

/**
 * FoodScanner — allows user to upload a photo, preview AI analysis, and save the meal.
 */
export default function FoodScanner({ token, onMealAdded }: Props) {
  const fileRef = useRef<HTMLInputElement>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [foods, setFoods] = useState<FoodItem[]>([]);
  const [confidence, setConfidence] = useState<number | null>(null);
  const [notes, setNotes] = useState('');
  const [mealType, setMealType] = useState('snack');
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState('');

  const handleFile = async (file: File) => {
    setPreview(URL.createObjectURL(file));
    setFoods([]);
    setConfidence(null);
    setError('');
    setSaved(false);
    setAnalyzing(true);

    try {
      const { analysis } = await analyzeFoodPhoto(token, file);
      setFoods(analysis.foods || []);
      setConfidence(analysis.confidence);
    } catch (err: unknown) {
      setError('Analysis failed. Please try again or add foods manually.');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) handleFile(file);
  };

  const updateFood = (index: number, field: keyof FoodItem, value: string | number) => {
    setFoods(f => f.map((item, i) => i === index ? { ...item, [field]: value } : item));
  };

  const removeFood = (index: number) => {
    setFoods(f => f.filter((_, i) => i !== index));
  };

  const totalCalories = foods.reduce((s, f) => s + f.calories, 0);

  const handleSave = async () => {
    if (foods.length === 0) { setError('Add at least one food item.'); return; }
    setSaving(true);
    try {
      await createMealManual(token, {
        meal_type: mealType,
        notes,
        items: foods.map(f => ({
          food_name: f.name,
          quantity: f.quantity,
          unit: f.unit,
          calories: f.calories,
          protein_g: f.protein_g,
          carbs_g: f.carbs_g,
          fat_g: f.fat_g,
          fiber_g: f.fiber_g,
          sugar_g: f.sugar_g,
        })),
      });
      setSaved(true);
      onMealAdded();
      // Reset after 2s
      setTimeout(() => {
        setPreview(null);
        setFoods([]);
        setSaved(false);
      }, 2000);
    } catch {
      setError('Failed to save meal. Please try again.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-4">
      {/* Drop zone */}
      <div
        className={`bg-white border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition-colors ${
          preview ? 'border-green-300' : 'border-gray-200 hover:border-green-300'
        }`}
        onDrop={handleDrop}
        onDragOver={e => e.preventDefault()}
        onClick={() => fileRef.current?.click()}
      >
        {preview ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={preview} alt="Food preview" className="max-h-48 mx-auto rounded-xl object-cover" />
        ) : (
          <div className="space-y-2">
            <div className="text-5xl">📸</div>
            <p className="font-semibold text-gray-600">Drop a food photo here or click to browse</p>
            <p className="text-sm text-gray-400">JPG, PNG, WebP · Max 10 MB</p>
          </div>
        )}
        <input
          ref={fileRef}
          type="file"
          accept="image/jpeg,image/png,image/webp"
          className="hidden"
          onChange={e => { const f = e.target.files?.[0]; if (f) handleFile(f); }}
        />
      </div>

      {analyzing && (
        <div className="flex items-center gap-3 text-green-600 bg-green-50 rounded-xl p-4">
          <span className="animate-spin text-xl">⚙️</span>
          <span>Analyzing your meal with AI…</span>
        </div>
      )}

      {error && (
        <div className="bg-red-50 text-red-600 rounded-xl p-3 text-sm">{error}</div>
      )}

      {foods.length > 0 && (
        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-4 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-gray-700">
              Detected Foods
              {confidence !== null && (
                <span className="ml-2 text-sm text-gray-400">
                  ({Math.round((confidence || 0) * 100)}% confidence)
                </span>
              )}
            </h3>
            <span className="font-bold text-green-600">{Math.round(totalCalories)} kcal total</span>
          </div>

          {/* Foods table */}
          <div className="space-y-2">
            {foods.map((food, i) => (
              <div key={i} className="flex items-center gap-2 text-sm bg-gray-50 rounded-lg p-2">
                <input
                  className="flex-1 bg-transparent font-medium text-gray-700 min-w-0"
                  value={food.name}
                  onChange={e => updateFood(i, 'name', e.target.value)}
                />
                <input
                  type="number"
                  className="w-16 text-right bg-white border border-gray-200 rounded px-1"
                  value={food.quantity}
                  onChange={e => updateFood(i, 'quantity', +e.target.value)}
                />
                <span className="text-gray-400 w-6">{food.unit}</span>
                <span className="text-green-600 w-14 text-right">{Math.round(food.calories)}kcal</span>
                <button onClick={() => removeFood(i)} className="text-red-400 hover:text-red-600">✕</button>
              </div>
            ))}
          </div>

          {/* Meal meta */}
          <div className="flex gap-3 items-center pt-2">
            <select
              value={mealType}
              onChange={e => setMealType(e.target.value)}
              className="border border-gray-200 rounded-lg px-3 py-1.5 text-sm"
            >
              {['breakfast', 'lunch', 'dinner', 'snack'].map(t => (
                <option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>
              ))}
            </select>
            <input
              placeholder="Notes (optional)"
              value={notes}
              onChange={e => setNotes(e.target.value)}
              className="flex-1 border border-gray-200 rounded-lg px-3 py-1.5 text-sm"
            />
            <button
              onClick={handleSave}
              disabled={saving || saved}
              className={`px-4 py-1.5 rounded-lg text-sm font-semibold transition-colors ${
                saved
                  ? 'bg-green-500 text-white'
                  : 'bg-green-600 hover:bg-green-700 text-white disabled:opacity-60'
              }`}
            >
              {saved ? '✓ Saved!' : saving ? 'Saving…' : 'Save Meal'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
