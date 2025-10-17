#!/usr/bin/env python3
"""
ETL: JSON -> normalized MySQL
- Reads: fake_property_data.json
- Uses: Field Config.xlsx to decide destination table for top-level columns
- Loads: property, leads, taxes, valuation, hoa, rehab
"""

import os, re, json, argparse
import pandas as pd
import mysql.connector as mysql

# ---------- helpers ----------
def env(name, default=None, required=False):
    v = os.getenv(name, default)
    if required and (v is None or str(v).strip() == ""):
        raise SystemExit(f"Missing required env: {name}")
    return v

def clean_int(x):
    if x is None or x == "":
        return None
    if isinstance(x, (int, float)): return int(x)
    # strip " sqft", commas, etc.
    m = re.search(r"[-+]?\d[\d,]*", str(x))
    return int(m.group(0).replace(",", "")) if m else None

def clean_float(x):
    if x is None or x == "":
        return None
    try:
        return float(x)
    except Exception:
        m = re.search(r"[-+]?\d+(\.\d+)?", str(x))
        return float(m.group(0)) if m else None

def read_field_config(xlsx_path):
    df = pd.read_excel(xlsx_path)
    df.columns = [c.strip() for c in df.columns]
    df["Target Table"] = df["Target Table"].str.strip().str.lower()
    return df

def connect_mysql():
    conn = mysql.connect(
        host=env("MYSQL_HOST", "127.0.0.1"),
        port=int(env("MYSQL_PORT", "3306")),
        user=env("MYSQL_USER", required=True),
        password=env("MYSQL_PASSWORD", required=True),
        database=env("MYSQL_DATABASE", required=True),
    )
    conn.autocommit = False
    return conn

# ---------- inserts ----------
def insert_property(cur, row):
    sql = """
    INSERT INTO property (
      property_title,address,street_address,city,state,zip,property_type,highway,train,
      tax_rate,sqft_basement,htw,pool,commercial,water,sewage,year_built,sqft_mu,
      sqft_total,parking,bed,bath,basement_yes_no,layout,net_yield,irr,rent_restricted,
      neighborhood_rating,latitude,longitude,subdivision,school_average,market,source
    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """
    vals = (
        row.get("Property_Title"),
        row.get("Address"),
        row.get("Street_Address"),
        row.get("City"),
        row.get("State"),
        row.get("Zip"),
        row.get("Property_Type"),
        row.get("Highway"),
        row.get("Train"),
        clean_float(row.get("Tax_Rate")),
        clean_int(row.get("SQFT_Basement")),
        row.get("HTW"),
        row.get("Pool"),
        row.get("Commercial"),
        row.get("Water"),
        row.get("Sewage"),
        clean_int(row.get("Year_Built")),
        clean_int(row.get("SQFT_MU")),
        clean_int(row.get("SQFT_Total")),
        row.get("Parking"),
        clean_int(row.get("Bed")),
        clean_int(row.get("Bath")),
        row.get("BasementYesNo"),
        row.get("Layout"),
        clean_float(row.get("Net_Yield")),
        clean_float(row.get("IRR")),
        row.get("Rent_Restricted"),
        clean_int(row.get("Neighborhood_Rating")),
        clean_float(row.get("Latitude")),
        clean_float(row.get("Longitude")),
        row.get("Subdivision"),
        clean_float(row.get("School_Average")),
        row.get("Market"),
        row.get("Source"),
    )
    cur.execute(sql, vals)
    return cur.lastrowid

def insert_leads(cur, prop_id, row):
    sql = """
    INSERT INTO leads (property_id, reviewed_status, most_recent_status, selling_reason,
                       seller_retained_broker, final_reviewer)
    VALUES (%s,%s,%s,%s,%s,%s)
    """
    cur.execute(sql, (
        prop_id,
        (row.get("Reviewed_Status") or "").strip() or None,
        row.get("Most_Recent_Status"),
        row.get("Selling_Reason"),
        row.get("Seller_Retained_Broker"),
        row.get("Final_Reviewer"),
    ))

def insert_taxes(cur, prop_id, row):
    amt = clean_float(row.get("Taxes"))
    if amt is None: return
    cur.execute("INSERT INTO taxes (property_id, amount) VALUES (%s,%s)", (prop_id, amt))

def insert_valuation(cur, prop_id, items):
    if not items: return
    for it in items:
        cur.execute("""
        INSERT INTO valuation
        (property_id, list_price, previous_rent, arv, zestimate, expected_rent,
         rent_zestimate, low_fmr, high_fmr, redfin_value)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            prop_id,
            clean_float(it.get("List_Price")),
            clean_float(it.get("Previous_Rent")),
            clean_float(it.get("ARV")),
            clean_float(it.get("Zestimate")),
            clean_float(it.get("Expected_Rent")),
            clean_float(it.get("Rent_Zestimate")),
            clean_float(it.get("Low_FMR")),
            clean_float(it.get("High_FMR")),
            clean_float(it.get("Redfin_Value")),
        ))

def insert_hoa(cur, prop_id, items):
    if not items: return
    for it in items:
        cur.execute("""
        INSERT INTO hoa (property_id, hoa_amount, hoa_flag) VALUES (%s,%s,%s)
        """, (prop_id, clean_float(it.get("HOA")), it.get("HOA_Flag")))

def insert_rehab(cur, prop_id, items):
    if not items: return
    for it in items:
        cur.execute("""
        INSERT INTO rehab
        (property_id, underwriting_rehab, rehab_calculation, paint, flooring_flag,
         foundation_flag, roof_flag, hvac_flag, kitchen_flag, bathroom_flag,
         appliances_flag, windows_flag, landscaping_flag, trashout_flag)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            prop_id,
            clean_float(it.get("Underwriting_Rehab")),
            clean_float(it.get("Rehab_Calculation")),
            it.get("Paint"),
            it.get("Flooring_Flag"),
            it.get("Foundation_Flag"),
            it.get("Roof_Flag"),
            it.get("HVAC_Flag"),
            it.get("Kitchen_Flag"),
            it.get("Bathroom_Flag"),
            it.get("Appliances_Flag"),
            it.get("Windows_Flag"),
            it.get("Landscaping_Flag"),
            it.get("Trashout_Flag"),
        ))

# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=os.getenv("INPUT_JSON", "./data/fake_property_data_new.json"))
    ap.add_argument("--field_config", default=os.getenv("FIELD_CONFIG", "./data/Field Config.xlsx"))
    ap.add_argument("--init_schema", action="store_true",
                    help="Also execute sql/001_schema.sql before loading")
    ap.add_argument("--schema_sql", default=os.getenv("SCHEMA_SQL", "sql/001_schema.sql"))
    args = ap.parse_args()

    # Read config (used for validation/mapping visibility if needed later)
    cfg = read_field_config(args.field_config)

    # Connect DB
    conn = connect_mysql()
    cur = conn.cursor()

    if args.init_schema:
        # execute DDL with minimal variable substitution by MySQL itself
        with open(args.schema_sql, "r", encoding="utf-8") as f:
            ddl = f.read()
        # split on semicolons carefully; easiest is run multi=True
        for _ in cur.execute(ddl, multi=True): pass
        conn.commit()

    # Load JSON
    with open(args.json, "r", encoding="utf-8") as f:
        records = json.load(f)

    # Load all rows
    for row in records:
        prop_id = insert_property(cur, row)
        insert_leads(cur, prop_id, row)
        insert_taxes(cur, prop_id, row)
        insert_valuation(cur, prop_id, row.get("Valuation"))
        insert_hoa(cur, prop_id, row.get("HOA"))
        insert_rehab(cur, prop_id, row.get("Rehab"))

    conn.commit()
    cur.close(); conn.close()
    print(f"Loaded {len(records)} properties.")

if __name__ == "__main__":
    main()
