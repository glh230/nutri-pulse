/**
 * NutriPulse API client.
 * All requests include the JWT Bearer token from the session.
 */
import axios from 'axios';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const apiClient = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
});

/** Attach Bearer token to every request. Call once after sign-in. */
export function setAuthToken(token: string | null) {
  if (token) {
    apiClient.defaults.headers.common['Authorization'] = `Bearer ${token}`;
  } else {
    delete apiClient.defaults.headers.common['Authorization'];
  }
}

// ── Auth ─────────────────────────────────────────────────────────────────────

export async function register(email: string, password: string, fullName: string) {
  const { data } = await apiClient.post('/api/auth/register', {
    email, password, full_name: fullName,
  });
  return data;
}

export async function login(email: string, password: string) {
  const form = new URLSearchParams({ username: email, password });
  const { data } = await apiClient.post('/api/auth/login', form, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  });
  return data;
}

export async function getMe(token: string) {
  const { data } = await apiClient.get('/api/auth/me', {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
}

// ── Meals ─────────────────────────────────────────────────────────────────────

export async function listMeals(token: string, onDate?: string) {
  const params = onDate ? { on_date: onDate } : {};
  const { data } = await apiClient.get('/api/meals/', {
    headers: { Authorization: `Bearer ${token}` },
    params,
  });
  return data;
}

export async function createMealManual(token: string, payload: object) {
  const { data } = await apiClient.post('/api/meals/', payload, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
}

export async function analyzeFoodPhoto(token: string, file: File) {
  const form = new FormData();
  form.append('file', file);
  const { data } = await apiClient.post('/api/meals/analyze-photo', form, {
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'multipart/form-data',
    },
  });
  return data;
}

export async function deleteMeal(token: string, mealId: number) {
  await apiClient.delete(`/api/meals/${mealId}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
}

// ── Analytics ─────────────────────────────────────────────────────────────────

export async function getTodaySummary(token: string) {
  const { data } = await apiClient.get('/api/analytics/today', {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
}

export async function getWeeklySummary(token: string) {
  const { data } = await apiClient.get('/api/analytics/weekly', {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
}

// ── AI Coach ──────────────────────────────────────────────────────────────────

export async function chatWithCoach(
  token: string,
  message: string,
  history: Array<{ role: string; content: string }> = [],
) {
  const { data } = await apiClient.post('/api/coach/chat', { message, history }, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
}
