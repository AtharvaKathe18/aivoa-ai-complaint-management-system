import { useState } from 'react';

export default function Settings() {
  const [showApiKey, setShowApiKey] = useState(false);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Settings</h1>

      <div className="card">
        <h3 className="text-lg font-semibold mb-4">LLM Configuration</h3>
        <p className="text-sm text-gray-600 mb-2">
          The backend is configured via environment variables in backend/.env.
          The application currently uses the <strong>Groq API</strong> with model <code>gemma2-9b-it</code>.
        </p>
        <ul className="text-sm text-gray-600 space-y-1 list-disc list-inside">
          <li>GROQ_API_KEY — API key for the Groq LLM service</li>
          <li>GROQ_MODEL — Model identifier (default: gemma2-9b-it)</li>
          <li>DATABASE_URL — PostgreSQL connection string</li>
        </ul>
        <button
          onClick={() => setShowApiKey(!showApiKey)}
          className="btn btn-outline text-xs mt-3"
        >
          {showApiKey ? 'Hide' : 'Show'} .env.example
        </button>
        {showApiKey && (
          <pre className="mt-2 p-3 bg-gray-50 rounded text-xs overflow-x-auto">
{`DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/aivoa
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=gemma2-9b-it
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
APP_ENV=development
LOG_LEVEL=INFO`}
          </pre>
        )}
      </div>

      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Fallback Mode</h3>
        <p className="text-sm text-gray-600">
          When no Groq API key is configured, the AI workflow automatically falls back to deterministic
          stub responses. This allows the application to run end-to-end without external API access —
          useful for offline demos and testing.
        </p>
      </div>

      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Database Schema</h3>
        <p className="text-sm text-gray-600">
          Tables: <code>users</code>, <code>complaints</code>, <code>complaint_attachments</code>,
          <code> risk_assessments</code>, <code>ai_logs</code>, <code>audit_logs</code>.
        </p>
        <p className="text-sm text-gray-600">
          Migrations managed via Alembic. Run <code>alembic upgrade head</code> from the backend directory.
        </p>
      </div>
    </div>
  );
}
