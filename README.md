# Walia Batteries (FastAPI + Next.js + Supabase)

Battery sales and warranty claim management platform built with **FastAPI**, **Next.js (App Router)**, **Supabase Auth**, and **PostgreSQL**.  
It manages customers, batteries sold to them, brands/models, and warranty replacement claims.

> 📖 **Full Documentation:** See [DOCUMENTATION.md](./DOCUMENTATION.md) for architecture & ER diagrams, auth lifecycle, workflows, API reference, and frontend overview.

---

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy, Pydantic, Supabase Auth, PostgreSQL, Uvicorn
- **Frontend:** Next.js 16 (App Router), React 19, Axios, Lucide React

---

## Project Setup

1. **Create environment files:**

   - **`backend/.env`**:

     ```plaintext
     # Server Configurations
     HOST=0.0.0.0
     PORT=8000

     # Allowed Origins (comma-separated; empty means "*")
     ALLOWED_ORIGINS=http://localhost:3000

     # Seconds a verified login token is cached before re-checking with Supabase (default 60)
     AUTH_CACHE_TTL=60

     # Supabase & PostgreSQL Configurations
     SUPABASE_URL=
     SUPABASE_KEY=
     DB_HOST=
     DB_NAME=postgres
     DB_USER=
     DB_PASSWORD=
     DB_PORT=5432

     # JWT Secret
     JWT_SECRET=
     ```

   - **`frontend/.env.local`**:

     ```plaintext
     NEXT_PUBLIC_API_URL=http://localhost:8000
     ```

2. **Start the Backend (`backend/`):**

   ```bash
   cd backend
   python -m venv env
   # Ubuntu/Mac: source env/bin/activate
   # Windows:    env\Scripts\activate
   pip install -r requirements.txt
   uvicorn app.main:app --port 8000 --host 0.0.0.0 --reload
   ```

   The backend API runs at `http://localhost:8000` (docs at `/docs`).

3. **Add database indexes (once, on an existing database):**

   Run `backend/scripts/add_indexes.sql` in the Supabase SQL editor. It speeds up customer, battery, and claim lookups/sorting and is safe to run more than once.

4. **Create an admin account:**

   Update the credentials in `backend/scripts/create_admin.py` and run `python scripts/create_admin.py` from `backend/`.

5. **Start the Frontend (`frontend/`):**

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

   The admin dashboard runs at `http://localhost:3000`.
