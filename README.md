# Wexa Analytics

A real-time analytics and reporting platform. You can ingest events from your app, build dashboards with charts, set up alerts, and watch events come in live.

---

## What's inside

- **Backend** — Python / FastAPI with PostgreSQL and Redis
- **Frontend** — Next.js 14 with Tailwind CSS
- **Background jobs** — Celery workers + Celery Beat for alert evaluation
- **Real-time** — WebSockets for live event stream and dashboard updates

---

## Requirements

Make sure you have these installed before starting:

- Python 3.11+
- Node.js 18+
- PostgreSQL (running on port 5433 or 5432)
- Redis (running on port 6379)

---

## Setup — Backend

**1. Create a PostgreSQL database**

```sql
CREATE DATABASE wexa_dev;
```

**2. Copy the env file and fill in your values**

```bash
cd backend
cp .env.example .env
```

Open `.env` and set at minimum:

```
DATABASE_URL=postgresql+asyncpg://postgres:yourpassword@localhost:5433/wexa_dev
SECRET_KEY=any-long-random-string-here
```

**3. Install Python dependencies**

```bash
pip install -r requirements.txt
```

**4. Run database migrations**

```bash
alembic upgrade head
```

**5. Start the API server**

```bash
uvicorn app.main:app --port 8000 --reload
```

The API will be available at `http://localhost:8000`. You can see all endpoints at `http://localhost:8000/docs`.

---

## Setup — Frontend

```bash
cd frontend
npm install
npm run dev
```

The app will be at `http://localhost:3000`.

---

## Setup — Background workers (for alerts)

You need Redis running first. Then open two extra terminal windows in the `backend` folder:

**Terminal 1 — Celery worker:**
```bash
celery -A app.tasks.celery_app worker --loglevel=info --pool=solo
```

**Terminal 2 — Celery Beat (scheduler):**
```bash
celery -A app.tasks.celery_app beat --loglevel=info
```

Celery Beat checks all active alerts every 60 seconds and fires notifications if thresholds are crossed.

---

## How to use it

### 1. Create your account

Go to `http://localhost:3000/signup` and fill in:
- Your name
- Email and password
- A name for your organization (e.g. "My Company")

This creates your account and your organization in one step. You'll be logged in automatically.

### 2. Get sample data on your dashboards

When you first sign up there's no data yet. The quickest way to get charts working:

1. Go to **Dashboards** and click **New dashboard**
2. Open the dashboard you just created
3. Click **"Load sample data"** — this inserts 30 days of fake events (page views, sign-ups, purchases, errors, etc.)
4. Click **"+ Add widget"**, pick a type (line, bar, pie, KPI), select an event like `page_view`, and click **Add**
5. Your chart will show up with real data from the last 7 days

### 3. Ingest real events from your app

First create an API key:

1. Go to **Settings → API Keys**
2. Click **Generate**, give it a name like "production"
3. Copy the key — it's only shown once

Then send events from anywhere using a plain HTTP request:

```bash
curl -X POST http://localhost:8000/api/v1/ingest/events \
  -H "X-Api-Key: YOUR_API_KEY_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "page_view",
    "distinct_id": "user_123",
    "properties": { "page": "/home", "browser": "Chrome" }
  }'
```

You can also send a batch of events at once:

```bash
curl -X POST http://localhost:8000/api/v1/ingest/events/batch \
  -H "X-Api-Key: YOUR_API_KEY_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "events": [
      { "name": "purchase", "distinct_id": "user_456", "properties": { "amount": 49.99 } },
      { "name": "sign_up", "distinct_id": "user_789" }
    ]
  }'
```

### 4. Upload a CSV file

If you have historical data in a spreadsheet, export it as CSV and upload it at **Settings → CSV Upload**.

The CSV needs at least a `name` column. Other columns are optional:

```
name,timestamp,distinct_id
page_view,2024-01-15T10:30:00Z,user_123
purchase,2024-01-15T11:00:00Z,user_456
sign_up,,user_789
```

You'll need your API key to upload.

### 5. Watch events come in live

Go to **Event Stream**. New events show up in real time as they're ingested. You can filter by event type using the pills at the top, and pause the stream if you want to look at something without it moving.

### 6. Set up an alert

Go to **Alerts** and click **+ New alert**.

Example: get notified when more than 10 errors happen in 5 minutes:
- Alert name: `High error rate`
- Event to watch: `error`
- Condition: `> greater than`
- Threshold: `10`
- Duration: `5` minutes

Once Celery Beat is running, it checks this every 60 seconds. If the condition is met, the alert flips to **triggered**. When it recovers, it goes back to **resolved**. You can also mute alerts temporarily.

### 7. Share a dashboard publicly

Open any dashboard and click **Share publicly**. This generates a read-only link that anyone can view without logging in — useful for sharing metrics with stakeholders. Click **Copy link** to get the URL.

### 8. Invite teammates

Go to **Settings → Team** and invite people by email. They'll need to create an account with that email and then accept the invite token. Roles are:

- **Owner** — full access, can't be removed
- **Admin** — manage members and API keys
- **Analyst** — create dashboards, alerts, widgets
- **Viewer** — read-only

---

## Environment variables

| Variable | Description | Example |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://postgres:pass@localhost:5433/wexa_dev` |
| `SECRET_KEY` | Random secret for JWT signing | any long random string |
| `REDIS_URL` | Redis connection | `redis://localhost:6379/0` |
| `CELERY_BROKER_URL` | Celery broker | `redis://localhost:6379/1` |
| `CELERY_RESULT_BACKEND` | Celery results | `redis://localhost:6379/2` |
| `DEBUG` | Show API docs at /docs | `true` |
| `MAIL_SERVER` | SMTP host for email alerts | optional |
| `MAIL_PORT` | SMTP port | `587` |
| `MAIL_USERNAME` | SMTP username | optional |
| `MAIL_PASSWORD` | SMTP password | optional |
| `MAIL_FROM` | From address for alerts | optional |

---

## Running tests

```bash
cd backend
pytest
```

---

## Project structure

```
backend/
  app/
    api/v1/        # all HTTP endpoints
    core/          # config, database, auth dependencies
    models/        # SQLAlchemy ORM models
    schemas/       # Pydantic request/response models
    services/      # business logic
    tasks/         # Celery tasks (alerts, events)
  alembic/         # database migrations
  tests/

frontend/
  src/
    app/           # Next.js pages (app router)
    components/    # shared UI components
    lib/           # API client, hooks
    store/         # Zustand auth store
    types/         # TypeScript types
```
