'use client';

import { useEffect, useState } from 'react';
import { DailySummary, Meal, CoachMessage } from '@/lib/types';
import { getTodaySummary, listMeals, chatWithCoach } from '@/lib/api';
import NutritionRing from '@/components/NutritionRing';
import MacroBar from '@/components/MacroBar';
import MealCard from '@/components/MealCard';
import FoodScanner from '@/components/FoodScanner';
import AICoach from '@/components/AICoach';

// ── Mock token for demo (replace with real auth session) ─────────────────────
// In production, use next-auth session token
const DEMO_TOKEN = process.env.NEXT_PUBLIC_DEMO_TOKEN || '';

export default function DashboardPage() {
  const [summary, setSummary] = useState<DailySummary | null>(null);
  const [meals, setMeals] = useState<Meal[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'today' | 'scan' | 'coach'>('today');
  const [chatHistory, setChatHistory] = useState<CoachMessage[]>([]);

  const fetchData = async () => {
    try {
      const [s, m] = await Promise.all([
        getTodaySummary(DEMO_TOKEN),
        listMeals(DEMO_TOKEN),
      ]);
      setSummary(s);
      setMeals(m);
    } catch (err) {
      console.error('Failed to load dashboard data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleMealAdded = () => fetchData();

  const handleCoachMessage = async (msg: string) => {
    const userMsg: CoachMessage = { role: 'user', content: msg };
    setChatHistory(h => [...h, userMsg]);
    try {
      const { reply } = await chatWithCoach(DEMO_TOKEN, msg, chatHistory);
      setChatHistory(h => [...h, { role: 'assistant', content: reply }]);
    } catch {
      setChatHistory(h => [...h, { role: 'assistant', content: 'Sorry, I could not connect right now.' }]);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin text-4xl">🥗</div>
      </div>
    );
  }

  const caloriePercent = summary
    ? Math.min(100, Math.round((summary.calorie_actual / summary.calorie_target) * 100))
    : 0;

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-2xl">🥗</span>
          <span className="text-xl font-bold text-green-700">NutriPulse</span>
        </div>
        <div className="text-sm text-gray-500">
          {new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })}
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 py-6 space-y-6">
        {/* Tab nav */}
        <div className="flex gap-2 bg-gray-100 p-1 rounded-xl w-fit">
          {(['today', 'scan', 'coach'] as const).map(tab => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors capitalize ${
                activeTab === tab
                  ? 'bg-white text-green-700 shadow-sm'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              {tab === 'today' ? '📊 Today' : tab === 'scan' ? '📸 Scan Meal' : '🤖 Coach'}
            </button>
          ))}
        </div>

        {/* Today tab */}
        {activeTab === 'today' && summary && (
          <div className="space-y-6">
            {/* Calorie ring + macros */}
            <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
              <h2 className="text-lg font-semibold mb-4 text-gray-700">Today's Progress</h2>
              <div className="flex flex-col sm:flex-row items-center gap-6">
                <NutritionRing
                  percent={caloriePercent}
                  actual={Math.round(summary.calorie_actual)}
                  target={Math.round(summary.calorie_target)}
                />
                <div className="flex-1 space-y-3 w-full">
                  <MacroBar label="Protein" actual={summary.protein_actual_g} target={summary.protein_target_g} color="blue" unit="g" />
                  <MacroBar label="Carbs"   actual={summary.carbs_actual_g}   target={summary.carbs_target_g}   color="yellow" unit="g" />
                  <MacroBar label="Fat"     actual={summary.fat_actual_g}     target={summary.fat_target_g}     color="orange" unit="g" />
                  <MacroBar label="Water"   actual={summary.water_actual_ml}  target={summary.water_target_ml}  color="cyan" unit="ml" />
                </div>
              </div>
            </div>

            {/* Meals list */}
            <div className="space-y-3">
              <h2 className="text-lg font-semibold text-gray-700">Today's Meals</h2>
              {meals.length === 0 ? (
                <div className="bg-white rounded-2xl p-8 text-center text-gray-400 border border-dashed border-gray-200">
                  No meals logged yet. Use the <strong>Scan Meal</strong> tab to get started!
                </div>
              ) : (
                meals.map(meal => <MealCard key={meal.id} meal={meal} onDelete={fetchData} token={DEMO_TOKEN} />)
              )}
            </div>
          </div>
        )}

        {/* Scan tab */}
        {activeTab === 'scan' && (
          <FoodScanner token={DEMO_TOKEN} onMealAdded={handleMealAdded} />
        )}

        {/* Coach tab */}
        {activeTab === 'coach' && (
          <AICoach history={chatHistory} onSendMessage={handleCoachMessage} />
        )}
      </main>
    </div>
  );
}
