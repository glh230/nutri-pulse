'use client';
import Link from 'next/link';

/**
 * Landing page — marketing / sign-in gateway.
 */
export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-8 bg-gradient-to-br from-green-50 to-emerald-100">
      <div className="max-w-2xl text-center space-y-8">
        {/* Logo */}
        <div className="flex items-center justify-center gap-3">
          <span className="text-6xl">🥗</span>
          <h1 className="text-5xl font-bold text-green-700">NutriPulse</h1>
        </div>

        <p className="text-xl text-gray-600 leading-relaxed">
          Your privacy-first AI nutrition coach. Snap a photo of your meal,
          get instant macros, and chat with an AI coach that actually knows your goals.
        </p>

        {/* Features */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-left">
          {[
            { icon: '📸', title: 'Photo Analysis', desc: 'AI identifies foods and estimates nutrition from any photo.' },
            { icon: '🤖', title: 'AI Coach', desc: 'Ask anything — get evidence-based, personalized guidance.' },
            { icon: '🔒', title: 'Privacy-First', desc: 'Self-host your data. No ads. No data selling.' },
          ].map((f) => (
            <div key={f.title} className="bg-white rounded-xl p-4 shadow-sm border border-green-100">
              <div className="text-3xl mb-2">{f.icon}</div>
              <h3 className="font-semibold text-green-700">{f.title}</h3>
              <p className="text-sm text-gray-500 mt-1">{f.desc}</p>
            </div>
          ))}
        </div>

        {/* CTA */}
        <div className="flex gap-4 justify-center">
          <Link
            href="/dashboard"
            className="px-8 py-3 bg-green-600 text-white rounded-full font-semibold hover:bg-green-700 transition-colors shadow-lg"
          >
            Open Dashboard →
          </Link>
          <a
            href="http://localhost:8000/docs"
            target="_blank"
            rel="noopener"
            className="px-8 py-3 border border-green-600 text-green-700 rounded-full font-semibold hover:bg-green-50 transition-colors"
          >
            API Docs
          </a>
        </div>

        <p className="text-sm text-gray-400">
          Open source · MIT License · Built with Next.js + FastAPI
        </p>
      </div>
    </main>
  );
}
