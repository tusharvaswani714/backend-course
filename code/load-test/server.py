import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from psycopg_pool import ConnectionPool

DSN = os.environ.get("BANK_DSN", "dbname=bank")
pool = ConnectionPool(DSN, min_size=5, max_size=20, open=False)


@asynccontextmanager
async def lifespan(app):
    pool.open()
    yield
    pool.close()


app = FastAPI(lifespan=lifespan)


@app.get("/customers/{customer_id}/balance")
def balance(customer_id: int):
    with pool.connection() as conn:
        rows = conn.execute(
            "SELECT id, account_type, balance FROM accounts WHERE customer_id = %s ORDER BY id",
            (customer_id,),
        ).fetchall()
    if not rows:
        raise HTTPException(status_code=404, detail="customer not found")
    accounts = [{"id": r[0], "type": r[1], "balance": float(r[2])} for r in rows]
    total = round(sum(a["balance"] for a in accounts), 2)
    return {"customer_id": customer_id, "accounts": accounts, "total": total}
