# QloudX Analytics Frontend

React + TypeScript chatbot interface for natural language data queries.

## Features

- 🔐 Cognito authentication
- 💬 Chat interface with query history
- 📊 Auto-generated visualizations (Plotly)
- 📈 Data tables with results
- 🔍 SQL query display
- 💡 Query suggestions

## Setup

```bash
npm install
cp .env.example .env
# Edit .env with your API URL
npm run dev
```

## Build

```bash
npm run build
# Output: dist/
```

## Deploy to S3

```bash
aws s3 sync dist/ s3://your-frontend-bucket/ --delete
aws cloudfront create-invalidation --distribution-id YOUR_ID --paths "/*"
```

## Structure

```
src/
├── components/
│   ├── Login.tsx          # Authentication
│   ├── Chatbot.tsx        # Main chat interface
│   └── ChatMessage.tsx    # Message rendering
├── services/
│   └── api.ts             # API client
├── types/
│   └── index.ts           # TypeScript types
└── styles/
    └── App.css            # Styles
```

## API Integration

Connects to:
- POST /auth/login
- POST /query/execute
- GET /query/suggestions
- GET /query/history

## Environment Variables

- `VITE_API_URL` - API Gateway endpoint
