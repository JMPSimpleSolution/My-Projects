# Self-Hosted Control App

A full non-Docker self-hosted web app scaffold.

## Stack

- Backend: Python FastAPI
- Database: SQLite
- Frontend: React + Vite
- Auth: local JWT auth
- Deployment: native Linux services with systemd
- Reverse proxy: Nginx example included

## Local development

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m app.seed
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Default login:

```text
admin@example.com
ChangeMe123!
```

### Frontend

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0
```

Open:

```text
http://localhost:5173
```

## Production build

```bash
./scripts/install_prod.sh
```

Edit these before production:

- `/opt/selfhosted-app/backend/.env`
- `/etc/nginx/sites-available/selfhosted-app`

## Features

- Login/logout
- JWT authentication
- Dashboard metrics
- CRUD for assets
- CRUD for tasks
- Audit log
- SQLite persistence
- Native Linux service files
- Nginx reverse proxy config
