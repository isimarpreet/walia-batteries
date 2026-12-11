# Walia Batteries — Application Documentation

Walia Batteries is an internal admin web application for managing **customers**, **battery sales** (serial numbers, brands, models, warranty periods), and **warranty replacement claims**.

It consists of:
- **Backend (`backend/`)**: A Python **FastAPI** REST API backed by **PostgreSQL** (via SQLAlchemy) and **Supabase Auth**.
- **Frontend (`frontend/`)**: A **Next.js 16 (App Router)** React admin dashboard using **Axios** for API communication and a custom CSS design system.

---

## Table of Contents

1. [System Architecture](#1-system-architecture)
2. [Tech Stack & Project Structure](#2-tech-stack--project-structure)
3. [Database Schema & ER Diagram](#3-database-schema--er-diagram)
4. [Authentication & Authorization Lifecycle](#4-authentication--authorization-lifecycle)
5. [Core Business Workflows](#5-core-business-workflows)
6. [API Reference & Response Convention](#6-api-reference--response-convention)
7. [Frontend Architecture & Pages](#7-frontend-architecture--pages)
8. [Configuration, Setup & Operations](#8-configuration-setup--operations)
9. [Known Quirks & Current Limitations](#9-known-quirks--current-limitations)

---

## 1. System Architecture

The application follows a decoupled client-server architecture. The Next.js frontend runs in the browser, stores Supabase-issued JWTs in `localStorage`, and communicates over HTTP/JSON with the FastAPI backend. The backend delegates credential verification and user creation to Supabase Auth while storing all operational records in PostgreSQL.

```mermaid
flowchart LR
    User["Admin User (Browser)"] --> NextApp["Next.js 16 Frontend (:3000)"]

    subgraph Frontend["frontend/src"]
        AuthCtx["AuthContext + AuthGate"]
        Pages["App Router Pages"]
        Axios["apiClient (Axios + Bearer Interceptor)"]
        AuthCtx --> Pages
        Pages --> Axios
    end

    NextApp --> Frontend
    Axios -->|"HTTP/JSON + Bearer JWT"| FastAPI["FastAPI Backend (:8000)"]

    subgraph Backend["backend/app"]
        Middleware["CORS + Exception Handlers"]
        Routers["Routers (auth, customer, brand, model, battery, claim)"]
        AuthMod["utils/auth.py + In-Memory Token Cache"]
        CRUD["crud/* Business Logic"]
        ORM["SQLAlchemy Engine (pool_pre_ping, pool_recycle=300)"]

        Middleware --> Routers
        Routers --> AuthMod
        Routers --> CRUD
        CRUD --> ORM
        AuthMod --> ORM
    end

    AuthMod -->|"sign_in / get_user / admin.create_user"| SupabaseAuth["Supabase Auth API"]
    ORM -->|"PostgreSQL (psycopg2 / Supabase Pooler)"| Postgres[("PostgreSQL Database")]
```

---

## 2. Tech Stack & Project Structure

### Backend Stack (`backend/requirements.txt`)
- **FastAPI** + **Uvicorn**: ASGI web framework and server.
- **SQLAlchemy**: ORM and connection pooling (`pool_pre_ping=True`, `pool_recycle=300`, `pool_size=5`, `max_overflow=10`).
- **Pydantic** + **email-validator**: Request/response validation and serialization.
- **supabase**: Official Python client for Supabase Auth (`sign_in_with_password`, `get_user`, `auth.admin.create_user`).
- **psycopg2-binary** / **psycopg[binary]**: PostgreSQL database drivers.
- **python-dotenv**: Loads environment variables from `.env`.

### Frontend Stack (`frontend/package.json`)
- **Next.js `16.1.6`** (App Router, Turbopack, `reactStrictMode: true` in `frontend/next.config.js`).
- **React `19.2.3`** & **React DOM `19.2.3`**.
- **Axios `1.15.0`**: HTTP client with request/response interceptors.
- **Lucide React `0.577.0`**: Icon library.
- **next/font/google**: Self-hosted build-time fonts (`Inter`, `Fraunces`, `JetBrains_Mono`).
- **Styling**: Custom CSS design system with CSS variables in `frontend/src/styles/globals.css` (Tailwind v4 PostCSS plugin is installed in `postcss.config.mjs`, though pages rely on custom CSS classes rather than utility classes).

### Repository Layout

```text
walia-batteries/
├── README.md
├── DOCUMENTATION.md
├── backend/
│   ├── requirements.txt
│   ├── scripts/
│   │   ├── add_indexes.sql          # Idempotent PostgreSQL index creation script
│   │   └── create_admin.py          # CLI helper to provision an admin in Supabase + users table
│   └── app/
│       ├── main.py                  # FastAPI app, CORS, exception handlers, router registration
│       ├── config.py                # Env vars: ALLOWED_ORIGINS, SUPABASE_*, DB_*, AUTH_CACHE_TTL
│       ├── dependencies.py          # get_db() SQLAlchemy session dependency
│       ├── exceptions.py            # Custom handlers for validation, HTTP, and generic errors
│       ├── database/
│       │   └── connection.py        # SQLAlchemy URL.create(), engine, SessionLocal
│       ├── models/
│       │   └── models.py            # SQLAlchemy ORM models & create_tables()
│       ├── routers/
│       │   ├── auth.py              # /auth/* endpoints
│       │   ├── customer.py          # /customers/* endpoints
│       │   ├── brand.py             # /brands/* endpoints
│       │   ├── model.py             # /models/* endpoints
│       │   ├── battery.py           # /batteries/* endpoints
│       │   └── claim.py             # /claims/* endpoints
│       ├── schemas/                 # Pydantic request & response schemas per domain
│       ├── crud/                    # Business logic & database queries per domain
│       └── utils/
│           ├── auth.py              # Supabase client helpers, verify_token cache, get_current_user
│           └── response.py          # SuccessResponse, ErrorResponse, AddedByResponse envelopes
└── frontend/
    ├── next.config.js               # Next.js config (reactStrictMode: true)
    ├── package.json
    └── src/
        ├── context/
        │   └── AuthContext.js       # Global auth state (user, isAuthenticated, loading, login, logout)
        ├── services/
        │   └── api.js               # Axios instance, Bearer + 401 interceptors, domain API helpers
        ├── styles/
        │   └── globals.css          # Design tokens, layout grid, drawers, pills, tables, typography
        ├── app/                     # Next.js App Router entry points
        │   ├── layout.js            # RootLayout: self-hosted fonts + AuthProvider
        │   ├── page.js              # / -> AuthGate -> DashboardPage
        │   ├── login/page.js        # /login -> AuthGate(requireAuth=false) -> LoginPage
        │   ├── customers/page.js    # /customers -> AuthGate -> CustomersPage
        │   ├── batteries/page.js    # /batteries -> AuthGate -> BatteriesPage
        │   ├── claims/page.js       # /claims -> AuthGate -> ClaimsPage
        │   ├── claims/create/page.js# /claims/create -> AuthGate -> CreateClaimPage
        │   └── brands/page.js       # /brands -> AuthGate -> BrandsPage
        └── components/
            ├── AuthGate.js          # Client-side auth redirect guard
            ├── DashboardLayout.js   # Shell with Sidebar, mobile scrim, and Topbar
            ├── Sidebar.js           # Primary/secondary navigation and sign-out footer
            └── pages/               # Full page UI implementations
                ├── LoginPage.js
                ├── DashboardPage.js
                ├── CustomersPage.js
                ├── BatteriesPage.js
                ├── ClaimsPage.js
                ├── CreateClaimPage.js
                └── BrandsPage.js
```

---

## 3. Database Schema & ER Diagram

All tables are defined in `backend/app/models/models.py` using SQLAlchemy's `declarative_base()`. Soft deletion / active status is represented across tables with an integer `is_active` column (`1` = active, `0` = inactive/deleted).

```mermaid
erDiagram
    USERS {
        int id PK
        string supabase_uid UK
        string email UK
        int is_active
        datetime created_at
        datetime updated_at
    }

    CUSTOMERS {
        int id PK
        string name
        string phone UK
        string email
        text address
        int is_active
        datetime created_at
        datetime updated_at
    }

    BATTERY_BRANDS {
        int id PK
        string name UK
        int is_active
        datetime created_at
        datetime updated_at
    }

    BATTERY_MODELS {
        int id PK
        int brand_id FK
        string model_name
        int warranty_months
        int is_active
        datetime created_at
        datetime updated_at
    }

    BATTERIES {
        int id PK
        int customer_id FK
        int brand_id FK
        int model_id FK
        string serial_number UK
        date date_of_sale
        string invoice_number
        int is_active
        datetime created_at
        datetime updated_at
    }

    CLAIMS {
        int id PK
        int claim_number UK
        int customer_id FK
        int faulty_battery_id FK
        date actual_dos
        string co_number
        int new_battery_model_id FK
        string new_battery_serial_number
        string stock_status
        text remarks
        string status
        int is_active
        datetime created_at
        datetime updated_at
    }

    BATTERY_BRANDS ||--o{ BATTERY_MODELS : "has models"
    CUSTOMERS ||--o{ BATTERIES : "owns"
    BATTERY_BRANDS ||--o{ BATTERIES : "manufactures"
    BATTERY_MODELS ||--o{ BATTERIES : "instance of"
    CUSTOMERS ||--o{ CLAIMS : "files"
    BATTERIES ||--o{ CLAIMS : "faulty unit"
    BATTERY_MODELS |o--o{ CLAIMS : "replacement model"
```

### Table Details & Indexes

| Table | Key Columns & Constraints | Indexes (`models.py` + `backend/scripts/add_indexes.sql`) |
|---|---|---|
| `users` | `id` (PK), `supabase_uid` (Unique, Not Null), `email` (Unique, Not Null), `is_active` (default `1`) | `id` |
| `customers` | `id` (PK), `name` (Not Null), `phone` (Unique, Not Null), `email`, `address`, `is_active` (default `1`) | `id`, `phone` (unique), `ix_customers_created_at` |
| `battery_brands` | `id` (PK), `name` (Unique, Not Null), `is_active` (default `1`) | `id`, `name` (unique) |
| `battery_models` | `id` (PK), `brand_id` (FK -> `battery_brands.id`), `model_name` (Not Null), `warranty_months` (nullable), `is_active` (default `1`) | `id`, `ix_battery_models_brand_id` |
| `batteries` | `id` (PK), `customer_id` (FK), `brand_id` (FK), `model_id` (FK), `serial_number` (Unique, Not Null), `date_of_sale` (Date, Not Null), `invoice_number`, `is_active` (default `1`) | `id`, `serial_number` (unique), `ix_batteries_customer_id`, `ix_batteries_brand_id`, `ix_batteries_model_id`, `ix_batteries_created_at`, `ix_batteries_serial_lower` (`lower(serial_number)`) |
| `claims` | `id` (PK), `claim_number` (Unique), `customer_id` (FK), `faulty_battery_id` (FK), `actual_dos` (Date), `co_number`, `new_battery_model_id` (FK -> `battery_models.id`, nullable), `new_battery_serial_number`, `stock_status` (`new` / `foc` / `not_in_stock`), `remarks`, `status` (default `pending`), `is_active` (default `1`) | `id`, `claim_number` (unique), `ix_claims_customer_id`, `ix_claims_faulty_battery_id`, `ix_claims_status`, `ix_claims_created_at` |

> **Note:** `Base.metadata.create_all()` in `models.py` is commented out in `main.py` startup (`create_tables()` is called by `create_admin.py`) and does not add new indexes to pre-existing tables. Run `backend/scripts/add_indexes.sql` once against an existing PostgreSQL database to ensure all query/sort indexes exist.

---

## 4. Authentication & Authorization Lifecycle

Authentication combines **Supabase Auth** (identity provider & password/JWT verification) with a local **`users`** table (authorization allowlist + `is_active` flag).

### Provisioning Admins
There is no public sign-up endpoint. Admins are created out-of-band using `backend/scripts/create_admin.py`:
1. Calls `create_tables()` to ensure database tables exist.
2. Checks `users` case-insensitively (`func.lower(User.email)`) for an existing user.
3. Calls `supabase.auth.admin.create_user` (using the `SUPABASE_KEY` service role key) with `email_confirm: True`.
4. Inserts a `User` row into PostgreSQL mapping `supabase_uid` to `email` with `is_active=1`.

### Login & Request Verification Flow

```mermaid
sequenceDiagram
    actor Admin
    participant UI as Next.js (LoginPage / AuthContext)
    participant API as FastAPI (/auth/login & Protected Routes)
    participant Cache as _token_cache (TTL=60s)
    participant Supa as Supabase Auth
    participant DB as PostgreSQL (users)

    Admin->>UI: Submit email & password
    UI->>API: POST /auth/login
    API->>Supa: sign_in_with_password (fresh client)
    Supa-->>API: supabase_user + session (access_token, refresh_token)
    API->>DB: Query users WHERE supabase_uid = user.id
    alt User missing or is_active != 1
        API-->>UI: HTTP 200 { success: false, code: 404/403 }
    else Active local user
        API-->>UI: HTTP 200 { success: true, data: { access_token, refresh_token, ... } }
        UI->>UI: Save access_token & refresh_token to localStorage
    end

    Note over UI,DB: Subsequent API Requests (including page reload GET /auth/me)
    UI->>API: Request with Authorization: Bearer <access_token>
    API->>Cache: Lookup token (thread-safe lock)
    alt Cache hit and expires_at > monotonic()
        Cache-->>API: supabase_uid
    else Cache miss or expired
        API->>Supa: _shared_supabase_client().auth.get_user(token)
        Supa-->>API: user.id (or error -> HTTP 401)
        API->>Cache: Store (uid, now + AUTH_CACHE_TTL), max 1000 entries
    end
    API->>DB: Query users WHERE supabase_uid = uid AND is_active == 1
    alt Found & active
        API-->>UI: Endpoint response (200)
    else Not found / inactive / bad token
        API-->>UI: HTTP 401
        UI->>UI: Axios interceptor clears access_token & redirects to /login
    end
```

### Important Auth Design Details
- **Two Supabase Client Patterns (`backend/app/utils/auth.py`)**:
  - `get_supabase_client()` creates a fresh client for `sign_in_with_password` and `admin.create_user` because sign-in mutates session state on the client instance.
  - `_shared_supabase_client()` is `@lru_cache(maxsize=1)` and reused for stateless `auth.get_user(token)` calls.
- **Token Caching**: `verify_token` caches `token -> (supabase_uid, expires_at)` in `_token_cache` guarded by `_token_cache_lock`, evicting expired (or all, if none expired) entries when reaching `_TOKEN_CACHE_MAX = 1000`. Default TTL is `AUTH_CACHE_TTL=60` seconds. A revoked/deactivated Supabase token remains cached for up to `AUTH_CACHE_TTL` seconds, though `get_current_user` still checks `users.is_active == 1` in PostgreSQL on every request.
- **Route Guarding (`frontend/src/components/AuthGate.js`)**:
  - Every page under `frontend/src/app/` wraps its page component in `<AuthGate>` (or `<AuthGate requireAuth={false}>` on `/login`).
  - On mount, `AuthProvider` checks `localStorage.getItem('access_token')` and calls `GET /auth/me`. While `loading` is `true`, `AuthGate` renders a full-screen `Loading...` placeholder; once resolved, it redirects unauthorized users to `/login` or already-signed-in users away from `/login` to `/`.

---

## 5. Core Business Workflows

### A. Customer Directory & Soft-Delete / Reactivation

Customers are uniquely identified by `phone` (`customers.phone` has a `UNIQUE` database constraint). Because deleting a customer is a **soft delete** (`is_active = 0`), special handling preserves referential integrity with existing batteries and claims while allowing a deleted customer's phone number to be reused.

```mermaid
flowchart TD
    Start["POST /customers/create (name, phone, email, address)"] --> Lookup["Query Customer WHERE phone == payload.phone"]
    Lookup --> ActiveCheck{"Existing row found AND is_active == 1?"}
    ActiveCheck -- Yes --> ErrDup["Return ErrorResponse(400): Customer already exists"]
    ActiveCheck -- No --> SoftCheck{"Existing row found with is_active == 0?"}
    SoftCheck -- Yes --> Restore["Overwrite name, phone, email, address; set is_active = 1"]
    Restore --> ReturnOK["Return SuccessResponse(201)"]
    SoftCheck -- No --> Insert["Insert new Customer (is_active = 1)"]
    Insert --> ReturnOK
```

- **Visibility**: `get_all_customers`, `get_customer_by_phone`, `get_customer_by_id`, `update_customer`, `delete_customer`, and `get_claims_by_phone` all filter by `Customer.is_active == 1`.
- **Update Conflict Guard**: When changing a customer's phone via `PUT /customers/{id}`, if the target phone belongs to *any* other customer row (even a soft-deleted one with `is_active != 1`), the API rejects the update with a descriptive message (`"Phone number ... is already in use by a deleted customer."`).
- **Phone Search**: `GET /customers/search?phone=...` performs an exact match on `Customer.phone == phone.strip()`, enabling direct use of the `customers_phone_key` B-tree index.

### B. Brand & Model Catalogue

1. **Brands (`/brands`)**: Admin adds a manufacturer (`name`). Uniqueness is checked case-insensitively (`func.lower(BatteryBrand.name) == brand.name.lower()`).
2. **Models (`/models`)**: Admin adds a model linked to a `brand_id` with `model_name` and optional `warranty_months`. Uniqueness is checked case-insensitively per brand (`BatteryModel.brand_id == model.brand_id` and `func.lower(BatteryModel.model_name)`).

### C. Battery Registration & Warranty Estimation

1. **Registering a Battery (`POST /batteries/create`)**:
   - In `BatteriesPage.js`, the admin opens the **Register battery** drawer, searches for a customer by phone (`GET /customers/search`), picks a brand and filtered model, and enters `serial_number`, `date_of_sale`, and optional `invoice_number`.
   - The backend verifies that the customer, brand, and model exist, and enforces case-insensitive uniqueness on `serial_number` (`func.lower(Battery.serial_number)` backed by `ix_batteries_serial_lower`).
2. **Client-Side Warranty Indicator (`BatteriesPage.js`)**:
   - The Batteries table displays a remaining-warranty badge computed in the browser:
     - Elapsed months = `Math.floor((new Date() - new Date(b.date_of_sale)) / (1000 * 60 * 60 * 24 * 30))`
     - Warranty period = `model.warranty_months || 24`
     - Remaining = `Math.max(0, wm - mths)` -> green `"{rem} mo left"` pill if `> 0`, otherwise red `"Expired"` pill.

### D. 3-Step Warranty Claim Filing & Status Lifecycle

Filing a warranty claim (`CreateClaimPage.js` at `/claims/create`) is a guided 3-step wizard:

```mermaid
sequenceDiagram
    actor Admin
    participant Wizard as CreateClaimPage (/claims/create)
    participant API as FastAPI Backend
    participant DB as PostgreSQL

    Note over Wizard,API: On page load: GET /models/all?is_active=1
    Admin->>Wizard: Step 1 — Enter customer phone & click Find
    Wizard->>API: GET /customers/search?phone=...
    API-->>Wizard: Customer record
    Wizard->>API: GET /batteries/customer/{customer_id}
    API-->>Wizard: List of customer's batteries + brand & model details

    Admin->>Wizard: Step 2 — Select faulty battery
    Admin->>Wizard: Step 3 — Enter actual_dos, co_number, stock_status, replacement details, remarks
    Wizard->>API: POST /claims/create
    API->>DB: Verify customer exists & faulty_battery belongs to customer
    API->>DB: If new_battery_model_id set, verify BatteryModel exists
    API->>DB: Generate unique 8-digit claim_number (random 10000000..99999999, fallback max+1)
    API->>DB: Insert Claim with status="pending", is_active=1
    API-->>Wizard: ClaimResponse (with claim_number)
    Wizard-->>Admin: Show confirmation screen (e.g. C12345678)
```

#### Claim Stock & Status Values

- **`stock_status`** (validated in `ClaimBase`):
  - `not_in_stock` — Displayed in UI as **"Awaiting stock"** / **"Awaiting"** (default in the create wizard).
  - `new` — Displayed as **"New unit provided"** / **"New unit"**; reveals replacement model & serial fields in the form.
  - `foc` — Displayed as **"Free of cost (FOC)"** / **"FOC"**; reveals replacement model & serial fields in the form.
- **`status`** (validated in `ClaimStatusUpdate`):
  - Initial status on creation is always `"pending"`.
  - Can be updated inline from `ClaimsPage.js` via `PATCH /claims/{id}/status` to any of `"pending"`, `"resolved"`, or `"rejected"`.

```mermaid
stateDiagram-v2
    [*] --> pending : POST /claims/create
    pending --> resolved : PATCH /claims/{id}/status
    pending --> rejected : PATCH /claims/{id}/status
    resolved --> pending : PATCH /claims/{id}/status
    resolved --> rejected : PATCH /claims/{id}/status
    rejected --> pending : PATCH /claims/{id}/status
    rejected --> resolved : PATCH /claims/{id}/status
```

---

## 6. API Reference & Response Convention

### Response Envelope & HTTP Status Behavior

All structured API responses use `SuccessResponse` or `ErrorResponse` (`backend/app/utils/response.py`):

```json
{
  "code": 200,
  "message": "Human-readable message",
  "data": {},
  "success": true
}
```

**Important status-code behavior:**
- **Business/CRUD errors** (e.g., `"Customer not found."`, duplicate phone/serial): CRUD functions return an `ErrorResponse` object directly from FastAPI endpoints. Because the endpoint returns a normal Pydantic model instead of raising `HTTPException`, FastAPI responds with **HTTP `200 OK`**, while the JSON body carries `"success": false` and `"code": 400 | 403 | 404`. The frontend relies on checking `response.data.success`.
- **Pydantic validation errors** (`RequestValidationError`): Handled by `validation_exception_handler` in `backend/app/exceptions.py`, returning **HTTP `400`** with `ErrorResponse(code=400, message=...)`.
- **Auth / HTTP exceptions** (`StarletteHTTPException`, e.g., missing/invalid Bearer token from `HTTPBearer` or `verify_token`): Handled by `custom_http_exception_handler`, returning the HTTP status code (e.g., **HTTP `401`**) with `ErrorResponse`.
- **Unhandled server exceptions**: Handled by `generic_exception_handler`, returning **HTTP `500`** with `"An internal server error occurred."`.

### Endpoints

All endpoints except `/`, `/health`, and `/auth/login` require `Authorization: Bearer <access_token>`.

#### Health & Root (`backend/app/main.py`)
| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/` | No | Returns API name, version (`1.0.0`), and status (`running`). |
| `GET` | `/health` | No | Health check returning `{"status": "healthy"}`. |

#### Authentication (`backend/app/routers/auth.py`)
| Method | Path | Auth | Request / Params | Description |
|---|---|---|---|---|
| `POST` | `/auth/login` | No | Body: `{ email, password }` (password >= 6 chars) | Authenticates via Supabase, verifies active local `User`, returns tokens & user metadata. |
| `GET` | `/auth/me` | Yes | — | Returns full local `User` record (`user_id`, `supabase_uid`, `email`, `is_active`, `created_at`). |
| `GET` | `/auth/protected` | Yes | — | Diagnostic route returning `get_current_user` payload. |

#### Customers (`backend/app/routers/customer.py`)
| Method | Path | Query / Body | Description |
|---|---|---|---|
| `POST` | `/customers/create` | Body: `{ name, phone, email?, address? }` (`phone` >= 10 chars) | Creates a customer, or restores a soft-deleted customer with the same phone. |
| `GET` | `/customers/search` | Query: `phone` | Exact match search for an active customer by phone number. |
| `GET` | `/customers/all` | Query: `page?`, `page_size?` | Lists active customers ordered by `created_at DESC` with pagination metadata (`total_count`, `total_records`, `total_pages`, `customers`). |
| `GET` | `/customers/{id}` | Path: `id` | Fetches an active customer by ID. |
| `PUT` | `/customers/{id}` | Path: `id`; Body: `{ name?, phone?, email?, address? }` | Updates an active customer (checks phone uniqueness across all rows). |
| `DELETE` | `/customers/{id}` | Path: `id` | Soft-deletes a customer (`is_active = 0`). |

#### Battery Brands (`backend/app/routers/brand.py`)
| Method | Path | Query / Body | Description |
|---|---|---|---|
| `POST` | `/brands/create` | Body: `{ name }` | Creates a brand (case-insensitive unique `name`). |
| `GET` | `/brands/all` | Query: `is_active?` | Lists brands ordered alphabetically by `name`. |
| `GET` | `/brands/{id}` | Path: `id` | Fetches a brand by ID. |

#### Battery Models (`backend/app/routers/model.py`)
| Method | Path | Query / Body | Description |
|---|---|---|---|
| `POST` | `/models/create` | Body: `{ brand_id, model_name, warranty_months? }` | Creates a model under an existing brand (case-insensitive unique per brand). |
| `GET` | `/models/all` | Query: `brand_id?`, `is_active?` | Lists models ordered alphabetically by `model_name`, optionally filtered by `brand_id` and `is_active`. |
| `GET` | `/models/{id}` | Path: `id` | Fetches a model by ID. |

#### Batteries (`backend/app/routers/battery.py`)
| Method | Path | Query / Body | Description |
|---|---|---|---|
| `POST` | `/batteries/create` | Body: `{ customer_id, brand_id, model_id, serial_number, date_of_sale, invoice_number? }` | Registers a sold battery (case-insensitive unique `serial_number`). |
| `GET` | `/batteries/customer/{customer_id}` | Path: `customer_id` | Lists all batteries belonging to a customer, enriched with `brand` and `model` objects (bulk-fetched). |
| `GET` | `/batteries/all` | Query: `page?`, `page_size?` | Lists batteries ordered by `created_at DESC` with pagination metadata. |
| `GET` | `/batteries/{id}` | Path: `id` | Fetches a battery by ID with its `brand` and `model` objects. |

#### Claims (`backend/app/routers/claim.py`)
| Method | Path | Query / Body | Description |
|---|---|---|---|
| `POST` | `/claims/create` | Body: `{ customer_id, faulty_battery_id, actual_dos?, co_number?, new_battery_model_id?, new_battery_serial_number?, stock_status, remarks? }` | Files a warranty claim with an auto-generated 8-digit `claim_number` and `status="pending"`. |
| `GET` | `/claims/all` | Query: `page?`, `page_size?`, `status?` | Lists active claims ordered by `created_at DESC`, enriched with `customer_name`, `customer_phone`, `battery_serial`, `new_model_name`. `total_count` reflects all active claims even when `status` filters `total_records`. |
| `GET` | `/claims/search` | Query: `phone` | Finds active customer by exact phone and returns their active claims + customer summary. |
| `PATCH` | `/claims/{id}/status` | Path: `id`; Body: `{ status }` (`pending` / `resolved` / `rejected`) | Updates a claim's status. |
| `GET` | `/claims/customer/{customer_id}` | Path: `customer_id` | Lists active claims for a customer ordered by `created_at DESC`. |
| `GET` | `/claims/{id}` | Path: `id` | Returns detailed claim view including `customer`, `faulty_battery` (with brand/model/warranty), and `new_battery` info. |

---

## 7. Frontend Architecture & Pages

### Shell, Routing & Auth Guarding
- **`RootLayout` (`frontend/src/app/layout.js`)**: Configures self-hosted `Inter`, `Fraunces`, and `JetBrains_Mono` CSS variables via `next/font/google` and wraps the app in `<AuthProvider>`.
- **`AuthGate` (`frontend/src/components/AuthGate.js`)**: Enforces signed-in access (`requireAuth=true`) on all workspace routes and redirects signed-in users away from `/login` (`requireAuth=false`).
- **`DashboardLayout` (`frontend/src/components/DashboardLayout.js`) + `Sidebar` (`frontend/src/components/Sidebar.js`)**: Responsive shell with a fixed left sidebar (`248px` on desktop, slide-over drawer + scrim on mobile) and a sticky topbar with route-aware breadcrumbs and a quick `+` button to `/claims/create`.

### Page-by-Page Breakdown

| Route | Component | Functionality |
|---|---|---|
| `/login` | `LoginPage.js` | Split-screen sign-in page. Calls `useAuth().login(email, password)` and routes to `/` on success. |
| `/` | `DashboardPage.js` | Fires 5 parallel requests via `Promise.allSettled` (`customers`, `batteries`, `claims`, `pending claims`, and `6 recent claims`) to populate 4 KPI stat cards and the Recent Claims table. |
| `/customers` | `CustomersPage.js` | Paginated customer table (`10`/page), exact phone search, slide-over **Customer Detail Drawer** (fetches customer profile, owned batteries, and claim history in parallel), **Add/Edit Drawer**, and **Delete Confirmation Dialog**. |
| `/batteries` | `BatteriesPage.js` | Paginated battery inventory (`10`/page), client-side serial/invoice search & brand dropdown filter on the loaded page, client-side remaining-warranty pill, and **Register Battery Drawer** (phone lookup -> brand/model selection -> battery save). |
| `/claims` | `ClaimsPage.js` | Paginated claims table (`10`/page) with server-side status chips (`All`, `Pending`, `Resolved`, `Rejected`), server-side customer phone search, client-side text filter on claim `#` / customer / model, and inline `StatusChanger` dropdown (`PATCH /claims/{id}/status`). |
| `/claims/create` | `CreateClaimPage.js` | 3-step claim wizard: (1) Find customer by phone, (2) Select faulty battery from customer's registered units, (3) Fill sale/CO/stock/replacement/remarks and submit. Shows generated `C{claim_number}` confirmation screen. |
| `/brands` | `BrandsPage.js` | Two-tab view (**Brands** / **Models**). Allows creating new brands and adding models (linked to a brand with optional warranty in months) alongside summary tables. |

---

## 8. Configuration, Setup & Operations

### Environment Variables

**Backend (`backend/.env`):**
```ini
# Server
HOST=0.0.0.0
PORT=8000

# CORS (comma-separated origins; empty defaults to "*")
ALLOWED_ORIGINS=http://localhost:3000

# Auth token cache TTL in seconds (default 60)
AUTH_CACHE_TTL=60

# Supabase Auth
SUPABASE_URL=https://<project-ref>.supabase.co
SUPABASE_KEY=<service-role-or-api-key>

# PostgreSQL (Supabase Session Pooler or direct Postgres)
DB_HOST=<host>
DB_NAME=postgres
DB_USER=<user>
DB_PASSWORD=<password>
DB_PORT=5432

# JWT Secret
JWT_SECRET=<jwt-secret>
```

> **Note:** `backend/app/database/connection.py` builds `DB_URL` using SQLAlchemy's `URL.create(...)`, so special characters in `DB_PASSWORD` (such as `@` or `/`) are escaped safely.

**Frontend (`frontend/.env.local`):**
```ini
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Running Locally

1. **Backend**:
   ```bash
   cd backend
   python -m venv env
   # Windows: env\Scripts\activate  |  macOS/Linux: source env/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
   Swagger UI is available at `http://localhost:8000/docs` and ReDoc at `http://localhost:8000/redoc`.

2. **Database Indexes (one-time on existing DB)**:
   Run `backend/scripts/add_indexes.sql` against your PostgreSQL / Supabase database. All statements use `CREATE INDEX IF NOT EXISTS`, making the script idempotent.

3. **Create First Admin User**:
   Edit credentials in `backend/scripts/create_admin.py` and run:
   ```bash
   cd backend
   python scripts/create_admin.py
   ```

4. **Frontend**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   Open `http://localhost:3000`.

---

## 9. Known Quirks & Current Limitations

Observed directly in the current codebase:
1. **No Refresh-Token Rotation on Frontend**: `AuthContext.js` stores `refresh_token` in `localStorage` on login, but `frontend/src/services/api.js` does not implement a refresh endpoint call on `401`; any `401` immediately clears `access_token` and `user` and redirects to `/login`.
2. **Non-Wired Topbar Controls (`DashboardLayout.js`)**: The global topbar search bar (`Search customers, batteries, serial… ⌘ K`) and notification bell button are currently UI-only placeholders with no event handlers attached.
3. **Client-Side Filtering on Paginated Lists (`BatteriesPage.js`, `ClaimsPage.js`)**:
   - On `/batteries`, the serial/invoice search and brand filter only filter the currently fetched page (`10` records), not the full database.
   - On `/claims`, the text search box (`q`) filters the currently loaded page/phone-search result; phone search (`phoneQ`) queries the server.
4. **Static Placeholder Column (`BrandsPage.js`)**: The `Units sold` column in the Brands table renders `—`.
5. **Hardcoded Admin Display Labels (`Sidebar.js`, `DashboardPage.js`)**: The sidebar footer displays `AR` / `Admin` / `Walia HQ` and the dashboard greets `Good morning, Admin.` rather than rendering the signed-in user's email from `useAuth()`.
6. **Unused `GET /claims/{id}` UI**: The backend provides a rich `GET /claims/{id}` detail endpoint, while `ClaimsPage.js` currently displays claims inline in the table without a claim-detail drawer.
7. **Tailwind v3/v4 Mismatch**: `frontend/src/styles/globals.css` contains Tailwind v3 `@tailwind` directives while `@tailwindcss/postcss` v4 is configured in `postcss.config.mjs`; pages rely on the custom CSS classes in `globals.css`.
