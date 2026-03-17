import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'NutriPulse — AI Nutrition Coach',
  description: 'Privacy-first AI-powered nutrition tracking with food photo analysis and personalized coaching.',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gray-50 text-gray-900 antialiased">
        {children}
      </body>
    </html>
  );
}
