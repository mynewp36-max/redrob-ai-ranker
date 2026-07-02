# Redrob AI Recruiter — Frontend

Separate React/Vite frontend application that communicates with the backend via REST API.

## Structure

```
frontend/
├── public/            # Static assets
├── src/
│   ├── api/           # API client (axios/fetch wrappers)
│   ├── components/    # Reusable UI components
│   ├── pages/         # Page-level components (Dashboard, Results, Analytics…)
│   ├── hooks/         # Custom React hooks
│   ├── store/         # Global state (Zustand / React context)
│   ├── styles/        # Global CSS / design tokens
│   └── main.tsx       # Entry point
├── index.html
├── package.json
└── vite.config.ts
```

## API Base URL

Backend runs on `http://localhost:8000`.
Set `VITE_API_BASE_URL=http://localhost:8000` in `.env.local`.

## Development

```bash
npm install
npm run dev
```

## Production Build

```bash
npm run build
```
