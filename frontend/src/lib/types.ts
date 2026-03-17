export interface User {
  id: number;
  email: string;
  full_name: string;
  goal: string | null;
  activity_level: string | null;
}

export interface MealItem {
  id: number;
  food_name: string;
  quantity: number;
  unit: string;
  calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
  fiber_g: number;
  sugar_g: number;
  data_source: string;
}

export interface Meal {
  id: number;
  name: string | null;
  meal_type: string;
  photo_url: string | null;
  notes: string | null;
  total_calories: number;
  total_protein_g: number;
  total_carbs_g: number;
  total_fat_g: number;
  total_fiber_g: number;
  total_sugar_g: number;
  eaten_at: string;
  items: MealItem[];
}

export interface DailySummary {
  goal_date: string;
  calorie_target: number;
  calorie_actual: number;
  protein_target_g: number;
  protein_actual_g: number;
  carbs_target_g: number;
  carbs_actual_g: number;
  fat_target_g: number;
  fat_actual_g: number;
  water_target_ml: number;
  water_actual_ml: number;
}

export interface CoachMessage {
  role: 'user' | 'assistant';
  content: string;
}
