# AIVOA Frontend

React + Vite frontend for the AI-Powered Customer Complaint Management System.

## Prerequisites
- Node.js 20+
- The backend API must be running on `http://localhost:8000`

## Quick Start

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

## Project Structure

```
frontend/
├── src/
│   ├── api/           # Axios client + typed API service layer
│   ├── components/    # Reusable UI components (cards, forms, copilot chat)
│   ├── hooks/         # Custom hooks (useAppDispatch, useAppSelector, useFileUpload)
│   ├── pages/         # Route-level pages (Dashboard, CustomerComplaint, History, Settings)
│   ├── store/         # Redux Toolkit slices + store
│   ├── types/         # TypeScript type definitions (mirrors backend schemas)
│   ├── App.tsx        # Routes & app shell
│   ├── main.tsx       # React entry point (Redux Provider, BrowserRouter)
│   └── index.css      # Tailwind directives
├── package.json
├── tsconfig.json
├── vite.config.ts
├── tailwind.config.cjs
└── postcss.config.cjs
```

## UI Features

| Page | Route | Description |
|------|-------|-------------|
| Dashboard | `/dashboard` | List all complaints, create new from text |
| Complaint Detail | `/complaint/:id` | Form view, AI tabs, risk, summary, CAPA, root cause |
| Complaint History | `/history` | Audit trail and AI execution trace |
| Settings | `/settings` | LLM config and documentation |

### Complaint Workflow UI (CustomerComplaint page)

The customer complaint detail page uses a two-column layout:

- **Left column (Form / AI Copilot tab)**: Editable complaint form with all QMS fields, action buttons
  for running each AI agent (Extraction, Risk, Summary, CAPA, Root Cause, Save), and a
  conversational AI Copilot chat for natural-language corrections.

- **Right column**: Risk assessment card and file upload widget.

### AI Copilot
The AI Copilot chat allows reviewers to:
- Correct extracted fields by saying e.g. "Change batch_lot_number to BMX240602"
- Ask questions about the analysis
- Trigger downstream regenerations (risk, summary, CAPA, root cause)

### Technologies
- **React 19** with TypeScript
- **Vite** for fast dev server
- **Redux Toolkit** for state management
- **React Router v6** for routing
- **Tailwind CSS 3** for styling
- **Axios** for API communication
