# OpsPulse AI: Agentic AI Control Tower for Warehouse Operations

**A multi-agent AI dashboard that monitors warehouse KPIs, detects operational risks, explains root causes, and recommends supervisor actions.**

## 1. What this project does

OpsPulse AI is a full-stack warehouse control tower demo built for portfolio and architecture storytelling. It simulates a modern warehouse supervisor cockpit where operational metrics, execution problems, and AI-guided recommendations come together in one place.

The application answers a core operations question:

> What is going wrong in the warehouse today, why is it happening, and what should we do next?

## 2. Why this project matters

Warehouse leaders often juggle fragmented data across receiving, picking, packing, shipping, labor, and inventory. OpsPulse AI shows how an AI-native control tower can unify those signals, detect operational risks early, explain likely causes, and suggest concrete next steps.

This project is especially useful as a portfolio example for:

- enterprise AI product design
- warehouse and supply chain operations analytics
- agentic AI orchestration with multi-step reasoning
- full-stack product delivery with FastAPI and Vue

## 3. Architecture diagram

```mermaid
flowchart TD
    A["Vue 3 Dashboard"] --> B["FastAPI Backend"]
    B --> C["SQLite Demo Warehouse DB"]
    C --> D["KPI Calculation Service"]
    D --> E["CrewAI Multi-Agent Layer"]
    E --> F["AI Insights + Recommendations"]
```

High-level flow:

1. The Vue dashboard calls FastAPI endpoints.
2. FastAPI reads current operational data from the SQLite demo warehouse database.
3. KPI services calculate health score, charts, and operational summaries.
4. CrewAI agents analyze the warehouse context using the OpenAI ChatGPT API.
5. The frontend renders metrics, risk boards, AI summaries, and command-center chat.

## 4. Tech stack

### Backend

- Python 3.11+
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- CrewAI
- OpenAI ChatGPT API
- python-dotenv
- Pandas
- Uvicorn

### Frontend

- Vue 3
- Vite
- Tailwind CSS
- Axios
- Chart.js
- Markdown-it

## 5. Features

- Warehouse health score with status banding
- KPI cards for backlog, labor, task failure, and accuracy
- Mock warehouse database with intentionally imperfect data
- AI risk board seeded with realistic operational issues
- CrewAI multi-agent warehouse analysis workflow
- Control tower Q&A chat powered by live warehouse context
- Dashboard charts for tasks, labor, inventory, risk timing, and dock-to-stock trend
- Responsive dark mission-control interface
- Graceful fallback when `OPENAI_API_KEY` is missing

## 6. Database design

The SQLite demo database lives at:

`backend/data/opspulse_demo.db`

Core tables:

- `warehouses`
- `storage_bins`
- `products`
- `inventory_stock`
- `inbound_deliveries`
- `outbound_orders`
- `warehouse_tasks`
- `queue_exceptions`
- `labor_resources`
- `kpi_snapshots`
- `ai_insights`

The seeded data intentionally includes:

- too many failed `PICK` tasks in `ZONE_A`
- inbound unloading delays at `Dock Door 3`
- low stock on several SKUs
- blocked stock on selected SKUs
- outbound orders marked `AT_RISK` and `DELAYED`
- labor with high idle time
- queue exceptions with `retry_count > 3`
- putaway delays for part of the inbound flow

## 7. AI agent design

Agents are defined in YAML:

- `backend/src/opspulse_ai/config/agents.yaml`
- `backend/src/opspulse_ai/config/tasks.yaml`

Included agents:

1. KPI Monitoring Agent
2. Inbound Risk Agent
3. Outbound Risk Agent
4. Inventory Health Agent
5. Labor Productivity Agent
6. Exception Root Cause Agent
7. Executive Summary Agent

These agents work together to:

- analyze abnormal KPIs
- detect inbound and outbound risks
- identify low stock and blocked stock exposure
- evaluate labor imbalance and idle time
- connect exceptions into a likely root cause
- produce a leadership-ready markdown summary

## 8. API endpoints

Core endpoints:

- `GET /health`
- `POST /api/demo/reset`
- `GET /api/dashboard/summary`
- `GET /api/dashboard/kpis`
- `GET /api/dashboard/charts`
- `GET /api/risks`
- `GET /api/inbound/delays`
- `GET /api/outbound/at-risk`
- `GET /api/inventory/health`
- `GET /api/labor/productivity`
- `GET /api/tasks/exceptions`
- `POST /api/ai/analyze-warehouse`
- `POST /api/ai/ask-control-tower`

## 9. Frontend pages

### Dashboard

- health score ring
- KPI cards
- operational charts
- AI insight cards
- on-demand AI warehouse analysis

### Risk Board

- severity-badged table of warehouse issues

### AI Command Center

- question-and-answer chat using current warehouse context
- markdown answers
- sample prompt chips

### Warehouse Flow

- demo-friendly stage visualization from inbound to shipping
- risk counts, status colors, and short explanations by stage

## 10. Setup backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python scripts/init_db.py
python scripts/generate_mock_data.py
uvicorn opspulse_ai.api:app --reload
```

Backend URL:

- [http://localhost:8000](http://localhost:8000)

## 11. Setup frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Frontend URL:

- [http://localhost:5173](http://localhost:5173)

## 12. How to generate demo data

Use the seed script:

```bash
cd backend
source .venv/bin/activate
python scripts/generate_mock_data.py
```

Or from the API:

```bash
curl -X POST http://localhost:8000/api/demo/reset
```

## 13. How to run the app

1. Start the backend from `backend/`.
2. Start the frontend from `frontend/`.
3. Open [http://localhost:5173](http://localhost:5173).
4. Use the Dashboard to inspect KPI health.
5. Use Risk Board to review seeded operational issues.
6. Use AI Command Center to ask operational questions.

## 14. Example AI questions

- Why are shipments delayed today?
- Which zone is causing the most delay?
- What should the supervisor do next?
- Summarize warehouse health for leadership.
- Which SKUs need replenishment?
- Why is dock-to-stock above target?
- What is driving failed pick tasks in Zone A?

## 15. Screenshots placeholder

Add screenshots here after running locally:

- `docs/screenshots/dashboard.png`
- `docs/screenshots/risk-board.png`
- `docs/screenshots/ai-command-center.png`
- `docs/screenshots/warehouse-flow.png`

## 16. Future enhancements

- Real WMS integration
- SAP EWM integration
- Kafka streaming
- AWS deployment
- Bedrock support
- RAG over SOP documents
- Slack bot integration
- Alert notifications
- Predictive labor planning
- Computer vision for dock congestion

## 17. Portfolio talking points

- Enterprise AI
- Agentic AI
- Multi-agent orchestration
- Warehouse operations
- Control tower analytics
- Root cause analysis
- AI decision support
- Full-stack AI application

## OpenAI key location

Update your OpenAI credentials in:

- `backend/.env`

Example:

```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

If the key is missing, the dashboard and seeded data still work. Only the AI analysis endpoints will return a friendly message prompting you to add the key.
