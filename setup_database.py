import random
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text

# ── STEP 1: Connect to SQLite database ──────────────────────────────
# SQLite saves everything in a single file called mes.db
# No installation needed — it just creates the file automatically
engine = create_engine('sqlite:///mes.db')

# ── STEP 2: Create the work orders table ────────────────────────────
# A table is like a spreadsheet with columns and rows
# Each row will be one work order
with engine.connect() as conn:
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS work_orders (
            wo_id            INTEGER PRIMARY KEY AUTOINCREMENT,
            product_code     TEXT,
            quantity_planned INTEGER,
            quantity_actual  INTEGER DEFAULT 0,
            status           TEXT DEFAULT 'open',
            machine_id       TEXT,
            created_at       TEXT,
            completed_at     TEXT
        )
    """))

    # ── STEP 3: Fill the table with 50 fake work orders ─────────────
    # We use random to make realistic looking data
    # In a real factory this data would come from SAP or Ignition
    products  = ['PROD-001', 'PROD-002', 'PROD-003',
                 'PROD-004', 'PROD-005']
    machines  = ['M-001', 'M-002', 'M-003']
    statuses  = ['open', 'in_progress', 'done']

    for i in range(50):
        status           = random.choice(statuses)
        quantity_planned = random.randint(100, 500)

        # If status is done, actual quantity is close to planned
        # If in progress, actual is partial
        # If open, actual is 0 (not started yet)
        if status == 'done':
            quantity_actual = random.randint(
                int(quantity_planned * 0.95),
                quantity_planned)
            completed_at = (datetime.now() - 
                          timedelta(hours=random.randint(1, 48))
                          ).strftime('%Y-%m-%d %H:%M:%S')
        elif status == 'in_progress':
            quantity_actual = random.randint(
                0, int(quantity_planned * 0.7))
            completed_at = None
        else:
            quantity_actual = 0
            completed_at    = None

        created_at = (datetime.now() - 
                     timedelta(hours=random.randint(1, 72))
                     ).strftime('%Y-%m-%d %H:%M:%S')

        conn.execute(text("""
            INSERT INTO work_orders
            (product_code, quantity_planned, quantity_actual,
             status, machine_id, created_at, completed_at)
            VALUES
            (:product_code, :quantity_planned, :quantity_actual,
             :status, :machine_id, :created_at, :completed_at)
        """), {
            'product_code':     random.choice(products),
            'quantity_planned': quantity_planned,
            'quantity_actual':  quantity_actual,
            'status':           status,
            'machine_id':       random.choice(machines),
            'created_at':       created_at,
            'completed_at':     completed_at
        })

    conn.commit()

print("Database created successfully!")
print("50 work orders added to mes.db")