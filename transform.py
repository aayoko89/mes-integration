import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine

# ── STEP 1: Connect to the MES database ─────────────────────────────
engine = create_engine('sqlite:///mes.db')

def get_transformed_work_orders(status=None):
    """
    Pulls work orders from the MES database,
    cleans them up, and adds useful business metrics.

    status = optional filter. Pass 'open', 'in_progress',
             or 'done' to filter by status.
             Pass nothing to get all work orders.
    """

    # ── STEP 2: Load raw data from database ─────────────────────────
    # pd.read_sql runs a SQL query and gives back a DataFrame
    # SELECT * means give me all columns
    # FROM work_orders means from the work_orders table
    df = pd.read_sql('SELECT * FROM work_orders', engine)

    # ── STEP 3: Calculate completion percentage ──────────────────────
    # How much of the planned quantity has been produced so far?
    # Example: planned 500, actual 350 = 70% complete
    # round(2) keeps only 2 decimal places
    df['completion_pct'] = (
        df['quantity_actual'] / df['quantity_planned'] * 100
    ).round(2)

    # ── STEP 4: Calculate how many hours the work order has been open─
    # We convert created_at from text to a real datetime
    # then subtract from now to get hours elapsed
    df['created_at'] = pd.to_datetime(df['created_at'])
    df['hours_open'] = (
        (datetime.now() - df['created_at'])
        .dt.total_seconds() / 3600
    ).round(1)

    # ── STEP 5: Flag overdue work orders ────────────────────────────
    # A work order is overdue if:
    # - it has been open more than 24 hours AND
    # - it is not done yet
    # The & symbol means AND in pandas
    df['is_overdue'] = (
        (df['hours_open'] > 24) &
        (df['status'] != 'done')
    )

    # ── STEP 6: Filter by status if requested ───────────────────────
    if status:
        df = df[df['status'] == status]

    # ── STEP 7: Return only the columns we need ──────────────────────
    # We don't need to return every column — just the useful ones
    return df[[
        'wo_id', 'product_code', 'machine_id',
        'status', 'quantity_planned', 'quantity_actual',
        'completion_pct', 'hours_open', 'is_overdue'
    ]]

# ── Quick test to make sure it works ────────────────────────────────
if __name__ == '__main__':
    df = get_transformed_work_orders()
    print("Total work orders:", len(df))
    print("Overdue work orders:", df['is_overdue'].sum())
    print("\nSample data:")
    print(df.head(5).to_string())