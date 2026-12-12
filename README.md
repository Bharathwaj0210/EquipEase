# EquipEase – AI Equipment Booking and Reservation Assistant

EquipEase is a Python and Streamlit application that combines a conversational AI assistant (powered by Google Gemini function calling) with a real-time PostgreSQL (Neon) reservation backend and analytics dashboard.

## Key Features
- **AI Assistant**: Natural-language equipment discovery, availability checks, booking creation, modification, cancellation, and alternative suggestions using `google-genai` native function calling (`gemini-flash-latest`).
- **Analytics Dashboard**: Real-time KPIs (Total Equipment, Total Reservations, Active Bookings, Cancelled Bookings), Equipment Utilization bar chart, Reservation Trends line chart, and Recent Reservations table.
- **Equipment Inventory**: Searchable and filterable catalog by category and status (`available`, `maintenance`, `retired`).
- **Reservation Management**: Full CRUD workflow for viewing, creating, modifying, and cancelling reservations with transaction safety.
- **Database-Level Conflict Prevention**: PostgreSQL GiST exclusion constraint (`excl_bookings_no_overlap_active`) prevents overlapping `confirmed` bookings for the same equipment while allowing `cancelled` bookings not to block availability.

## Technology Stack
- **Language**: Python 3.12
- **Frontend**: Streamlit
- **AI / LLM**: Google Gemini API (`google-genai`, `gemini-flash-latest`)
- **Database**: PostgreSQL (Neon)
- **ORM**: SQLAlchemy + `psycopg2-binary`
- **Data & Config**: Pandas, `python-dotenv`

## Project Structure
```text
equipease/
├── app.py                  # Streamlit entry point & navigation
├── requirements.txt        # Python dependencies
├── .env                    # Local secrets (gitignored)
├── .env.example            # Environment variable template
├── .gitignore              # Git exclusions
├── README.md
├── config/
│   └── settings.py         # .env & st.secrets configuration
├── database/
│   ├── connection.py       # SQLAlchemy engine & session management
│   ├── models.py           # Equipment & Booking ORM models + GiST constraint
│   └── init_db.py          # Table creation & idempotent sample equipment seeding
├── services/
│   ├── equipment_service.py # Inventory listing, resolution & alternatives
│   └── booking_service.py   # Transaction-safe booking operations
├── ai/
│   ├── gemini_client.py    # Gemini client & function calling wrapper
│   ├── tools.py            # Six validated Gemini tool functions
│   └── prompts.py          # System prompt instructions
├── ui/
│   ├── chatbot.py          # Conversational AI UI
│   ├── dashboard.py        # Analytics dashboard UI
│   └── components.py       # Shared styling & headers
└── utils/
    └── validators.py       # ISO-8601 date/time & input validators
```

## Local Setup (Windows)

1. **Create and activate a Python 3.12 virtual environment** inside `equipease/`:
   ```powershell
   cd equipease
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```
3. **Configure environment variables**:
   Copy `.env.example` to `.env` and fill in your credentials:
   ```env
   GEMINI_API_KEY=your_gemini_api_key
   DATABASE_URL=your_neon_postgresql_url
   ```
4. **Initialize the database**:
   ```powershell
   python -m database.init_db
   ```
   This creates the `equipment` and `bookings` tables, enables `btree_gist`, and seeds 8 sample equipment items if the table is empty.
5. **Run the Streamlit application**:
   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

## Gemini Integration & Booking Workflow
- User messages in the **AI Assistant** tab are sent to `gemini-flash-latest` with six registered Python tools (`check_availability`, `create_booking`, `get_bookings`, `modify_booking`, `cancel_booking`, `list_equipment`).
- Gemini never accesses PostgreSQL directly; all tool calls execute through `services/booking_service.py` and `services/equipment_service.py` with input validation and transaction management.

## Testing
Run end-to-end verification against Neon PostgreSQL and Gemini:
```powershell
.\.venv\Scripts\python.exe -c "import sys; sys.path.insert(0, '.'); from database.connection import test_db_connection; from ai.gemini_client import test_gemini_connection; print('DB:', test_db_connection()); print('Gemini:', test_gemini_connection())"
```

## Deployment (Streamlit Community Cloud)
1. Push the `equipease` repository to GitHub (ensure `.env` and `.venv` are **not** committed).
2. In [Streamlit Community Cloud](https://share.streamlit.io/), click **New app**, select your repository, branch, and set **Main file path** to `app.py` (or `equipease/app.py` if deployed from the parent directory).
3. Open **Advanced settings → Secrets** and add:
   ```toml
   GEMINI_API_KEY = "your_gemini_api_key"
   DATABASE_URL = "postgresql://username:password@your-neon-host/dbname?sslmode=require"
   ```
4. Deploy. `config/settings.py` automatically reads from `st.secrets` when `.env` is not present.
