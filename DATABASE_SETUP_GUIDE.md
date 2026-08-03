# Database Setup Guide — AIVOA Backend

This guide provides the exact commands needed to set up PostgreSQL for the AIVOA backend.

## PostgreSQL Installation Requirements

- **PostgreSQL version:** 14 or higher
- **Service status:** PostgreSQL must be running before starting the backend
- **Client tools:** `psql`, `createdb`, `createuser` (installed with PostgreSQL)

### Verify PostgreSQL Installation

```bash
# Check if PostgreSQL is installed
psql --version

# Check if PostgreSQL service is running (Windows)
# Open Services (services.msc) and look for "postgresql-x64-14" or similar

# Or check via command line
pg_isready -h localhost -p 5432
```

### Install PostgreSQL (if needed)

**Windows:**
1. Download installer from https://www.postgresql.org/download/windows/
2. During installation, set a password for the `postgres` superuser (remember it)
3. Default port: 5432
4. After install, open "pgAdmin 4" or use command line

**macOS:**
```bash
brew install postgresql@14
brew services start postgresql@14
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql-14
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

---

## Default Database Credentials

The backend expects these credentials by default. If your PostgreSQL uses different credentials, update `backend/.env`.

| Parameter  | Value      |
|------------|------------|
| **Username** | `postgres` |
| **Password** | `postgres` |
| **Host**     | `localhost` |
| **Port**     | `5432` |
| **Database** | `aivoa` |

**DATABASE_URL format:**
```
postgresql+psycopg2://postgres:postgres@localhost:5432/aivoa
```

---

## Database Setup Commands

Run these commands in order. On Windows, use Command Prompt or PowerShell. On macOS/Linux, use Terminal.

### 1. Create the Database

```bash
psql -U postgres -c "CREATE DATABASE aivoa;"
```

If the database already exists and you want to reset it:
```bash
psql -U postgres -c "DROP DATABASE IF EXISTS aivoa;"
psql -U postgres -c "CREATE DATABASE aivoa;"
```

### 2. Create or Reset the PostgreSQL User/Password

```bash
psql -U postgres -c "CREATE USER postgres WITH PASSWORD 'postgres';"
```

If the user already exists and you need to reset the password:
```bash
psql -U postgres -c "ALTER USER postgres WITH PASSWORD 'postgres';"
```

### 3. Grant Privileges

```bash
psql -U postgres -d aivoa -c "GRANT ALL PRIVILEGES ON SCHEMA public TO postgres;"
psql -U postgres -d aivoa -c "GRANT ALL PRIVILEGES ON DATABASE aivoa TO postgres;"
```

---

## Verify the Credentials

Test the connection using `psql`:

```bash
psql -U postgres -h localhost -p 5432 -d aivoa -c "SELECT version();"
```

Expected output: PostgreSQL version information.

If this fails, check:
- PostgreSQL service is running
- Password is correct
- `pg_hba.conf` allows local connections (usually `trust` or `md5` for localhost)

---

## Configure the Backend

```bash
cd backend
cp .env.example .env
```

If your PostgreSQL credentials differ from the defaults, edit `backend/.env`:

```bash
# Example: if your PostgreSQL password is 'MySecret123'
DATABASE_URL=postgresql+psycopg2://postgres:MySecret123@localhost:5432/aivoa
```

---

## Alembic Migration Commands

From the `backend` directory:

```bash
# Activate virtual environment (Windows)
.venv\Scripts\activate

# Activate virtual environment (macOS/Linux)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Optional: view migration history
alembic current
alembic history
```

**Note:** The Alembic configuration reads `DATABASE_URL` from the `.env` file via `app.config.get_settings()`.

---

## Start the Backend

```bash
# From backend directory with venv activated
uvicorn app.main:app --reload --port 8000
```

The backend will:
- Start FastAPI on http://localhost:8000
- Attempt to auto-create tables on startup (dev mode)
- Serve API docs at http://localhost:8000/docs

---

## Verify the Database Connection

### Check Health Endpoint

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "ok"}
```

### Check API Docs

Open in browser: http://localhost:8000/docs

### Test Database Connection via Python

```bash
python -c "from app.database import engine; engine.connect(); print('DB connection OK')"
```

---

## Troubleshooting

### Error: `connection to server at "localhost" failed`

**Cause:** PostgreSQL is not running.

**Fix:**
```bash
# Windows
# Start PostgreSQL service via Services (services.msc)

# macOS
brew services start postgresql@14

# Ubuntu
sudo systemctl start postgresql
```

---

### Error: `password authentication failed for user "postgres"`

**Cause:** The password in `.env` does not match the PostgreSQL user password.

**Fix:**
1. Reset the password:
   ```bash
   psql -U postgres -c "ALTER USER postgres WITH PASSWORD 'postgres';"
   ```
2. Update `backend/.env` if your password differs

---

### Error: `database "aivoa" does not exist`

**Cause:** Database was not created.

**Fix:**
```bash
psql -U postgres -c "CREATE DATABASE aivoa;"
```

---

### Error: `FATAL: no pg_hba.conf entry for host "localhost"`

**Cause:** PostgreSQL is rejecting the connection due to authentication rules.

**Fix:**
Edit `pg_hba.conf` (location varies by OS) and ensure `localhost` has `trust` or `md5`:
```
# TYPE  DATABASE  USER  ADDRESS  METHOD
host    all       all   127.0.0.1/32    md5
host    all       all   ::1/128         md5
```
Then restart PostgreSQL.

---

### Error: `psycopg2` or `SQLAlchemy` import errors

**Cause:** Python dependencies not installed.

**Fix:**
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

---

### Alembic Fails with `No module named 'app'`

**Cause:** Alembic cannot find the `app` module.

**Fix:** Ensure you run Alembic from the `backend` directory and the `app` package is importable:
```bash
cd backend
alembic upgrade head
```

---

## Summary

Once the above steps are complete, the backend should start successfully and connect to PostgreSQL. The frontend (running on `localhost:5173`) will be able to communicate with the backend via the CORS-configured API.

For additional issues, check:
- PostgreSQL logs: `pg_log` directory or `journalctl -u postgresql`
- Backend logs: console output from `uvicorn`
- Alembic logs: run with `--verbose` flag