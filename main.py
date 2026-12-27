import os
from datetime import date
from decimal import Decimal

import mysql.connector
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

app = FastAPI()


def connect():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.environ["DB_PASSWORD"],
        database="freight_db",
    )


@app.get("/")
def home():
    return {"message": "Freight quotation API is running"}


@app.get("/app")
def screen():
    return FileResponse("index.html")


@app.get("/rates")
def get_rate(origin: str, destination: str, container_type: str, shipping_date: date):
    conn = connect()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT * FROM freight_rates
           WHERE origin = %s AND destination = %s AND container_type = %s
           AND %s BETWEEN valid_from AND valid_to""",
        (origin, destination, container_type, shipping_date),
    )
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        raise HTTPException(404, "No valid rate. Contact the pricing team.")
    return rows[0]


class Quote(BaseModel):
    customer_name: str = Field(min_length=1, max_length=100)
    origin: str
    destination: str
    container_type: str
    shipping_date: date
    discount_percent: Decimal = Field(ge=0, le=100, max_digits=5, decimal_places=2)


def save_enquiry(q, status):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO enquiries
           (origin, destination, container_type, shipping_date, status)
           VALUES (%s, %s, %s, %s, %s)""",
        (q.origin, q.destination, q.container_type, q.shipping_date, status),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


@app.post("/quotations")
def create_quotation(q: Quote):
    try:
        rate = get_rate(q.origin, q.destination, q.container_type, q.shipping_date)
    except HTTPException:
        enquiry_id = save_enquiry(q, "With Pricing Analyst")
        raise HTTPException(
            404, f"No valid rate. Enquiry {enquiry_id} is with the pricing analyst."
        )
    save_enquiry(q, "Rate Found")

    discount = rate["base_rate"] * q.discount_percent / 100
    total = round(rate["base_rate"] - discount + rate["fuel_surcharge"] + rate["thc"], 2)
    margin = (total - rate["cost_price"]) / total * 100
    status = "Pending Approval" if q.discount_percent > 10 or margin < 10 else "Approved"

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO quotations
           (customer_name, rate_id, shipping_date, discount_percent, total, status,
            base_rate, fuel_surcharge, thc)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (q.customer_name, rate["id"], q.shipping_date, q.discount_percent, total, status,
         rate["base_rate"], rate["fuel_surcharge"], rate["thc"]),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"id": new_id, "total": float(total), "status": status}


@app.post("/quotations/{quote_id}/{action}")
def decide(quote_id: int, action: str):
    statuses = {"approve": "Approved", "reject": "Rejected"}
    if action not in statuses:
        raise HTTPException(400, "Use approve or reject")

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE quotations SET status = %s WHERE id = %s AND status = 'Pending Approval'",
        (statuses[action], quote_id),
    )
    conn.commit()
    changed = cursor.rowcount
    conn.close()

    if changed == 0:
        raise HTTPException(409, "Quotation is not pending approval")
    return {"id": quote_id, "status": statuses[action]}