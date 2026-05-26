import uvicorn
from fastapi import FastAPI, HTTPException
from transform import get_transformed_work_orders

app = FastAPI(
    title="MES Integration API",
    description="Manufacturing Execution System data API",
    version="1.0"
)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "MES API is running"}

@app.get("/work-orders")
def get_work_orders(status: str = None):
    try:
        df = get_transformed_work_orders(status=status)
        return df.to_dict(orient='records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/work-orders/alerts/overdue")
def get_overdue_work_orders():
    try:
        df = get_transformed_work_orders()
        overdue = df[df['is_overdue'] == True]
        return {
            "total_overdue": len(overdue),
            "work_orders": overdue.to_dict(orient='records')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/work-orders/{wo_id}")
def get_work_order(wo_id: int):
    try:
        df = get_transformed_work_orders()
        row = df[df['wo_id'] == wo_id]
        if row.empty:
            raise HTTPException(
                status_code=404,
                detail=f"Work order {wo_id} not found")
        return row.to_dict(orient='records')[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/summary")
def get_summary():
    try:
        df = get_transformed_work_orders()
        return {
            "total_work_orders": len(df),
            "open":              len(df[df['status'] == 'open']),
            "in_progress":       len(df[df['status'] == 'in_progress']),
            "done":              len(df[df['status'] == 'done']),
            "overdue":           int(df['is_overdue'].sum()),
            "avg_completion_pct": round(df['completion_pct'].mean(), 1)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)