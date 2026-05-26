# MES Data Integration Simulator 🏭

Simulates a Manufacturing Execution System (MES) with a REST API 
that exposes work order data for downstream systems and dashboards.

## What it does
- Creates a mock MES database with 50 realistic work orders
- Transforms raw data by calculating completion % and overdue flags
- Exposes data through a FastAPI REST API
- Auto-generates interactive API documentation

## API Endpoints
| Endpoint | Description |
|----------|-------------|
| GET / | Health check |
| GET /summary | Factory floor overview |
| GET /work-orders | All work orders (filter by status) |
| GET /work-orders/{id} | Single work order by ID |
| GET /work-orders/alerts/overdue | All overdue work orders |

## Sample Response - /summary
```json
{
  "total_work_orders": 50,
  "open": 21,
  "in_progress": 13,
  "done": 16,
  "overdue": 25,
  "avg_completion_pct": 39.4
}
```

## Tech Stack
- Python
- FastAPI
- SQLAlchemy + SQLite
- pandas
- Uvicorn

## How to run
1. conda activate mes-integration
2. python setup_database.py
3. python api.py
4. Open http://localhost:8000/docs