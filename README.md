# AIDEA

AIDEA is a full-stack learning companion that helps users capture their learning sessions and maintain a personal profile.

The project is split into a FastAPI backend and a React + Vite frontend styled with TailwindCSS and shadcn/ui components. State management is handled with Zustand. PostgreSQL is used for data persistence and Docker is provided for local development.

## Project structure

```
.
├── backend/          # FastAPI application
├── frontend/         # React application (Vite + TailwindCSS + shadcn/ui)
├── docker-compose.yml
└── README.md
```

## Getting started

### Prerequisites

- Docker and Docker Compose (recommended for local development)
- Alternatively: Python 3.11+ and Node.js 20+ if running services without Docker

### Environment configuration

1. Copy the example environment files and adjust as needed:

   ```bash
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env
   ```

2. Update `backend/.env` with a secure `SECRET_KEY`, a valid `OPENAI_API_KEY`, and any other overrides.

### Run with Docker Compose

```bash
docker-compose up --build
```

- Backend API: http://localhost:8000/docs
- Frontend app: http://localhost:5173
- PostgreSQL: exposed on port 5432 (credentials in `docker-compose.yml`)

The backend container runs with `uvicorn --reload` and mounts the local source directory to support hot reloading during development. The frontend container runs `npm run dev` with Vite.

### Manual backend setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Make sure PostgreSQL is running and the `SECRET_KEY` along with database credentials are available as environment variables.

### Manual frontend setup

```bash
cd frontend
npm install
npm run dev
```

The frontend expects the backend API to be available at the URL defined by `VITE_API_BASE_URL` (default `http://localhost:8000/api/v1`).

## Features

- **Authentication**: Email/password registration and login with JWT tokens.
- **User profiles**: View and update personal details (full name and bio).
- **Learning sessions**: Record new sessions, view summaries, and browse recent activity.
- **Modern UI stack**: TailwindCSS, shadcn/ui component primitives, and Zustand state management.
- **MemoLink SRS**: Convert RubricAI insights into spaced-repetition cards that stay in sync with your study routine.

## API overview

Key routes under `/api/v1`:

- `POST /auth/register` – create a new user
- `POST /auth/login` – obtain a JWT access token
- `GET /users/me` – retrieve the current authenticated user
- `PATCH /users/me` – update profile information
- `POST /sessions` – log a learning session
- `GET /sessions/me` – list personal sessions
- `GET /sessions/summary` – aggregate session statistics
- `POST /memolink/from_rubric` – transform rubric feedback into MemoLink cards for spaced repetition

Interactive API documentation is available at `/docs` when the backend is running.

## Automatic MemoLink creation workflow

1. User submits text → RubricAI generates feedback.
2. Selected feedback items → auto-transformed into MemoLinkCards.
3. SRS schedules future reviews automatically.
4. Learner can review cards via `/srs/today` (powered by the due-card feed).

## Empathy Feedback Integration

RubricAI feedback is further processed by EmpathyGPT to keep guidance motivating without losing clarity. Each `/rubric/generate`
call now returns both the analytical rubric output and an empathetic rewrite, while simultaneously creating MemoLink cards that
store the rubric criterion and empathy notes for future study.
