from pathlib import Path
import sqlite3
import pandas as pd

DB_PATH = Path(__file__).parent / ".." / "db" / "lesson.db"
OUT_CSV = Path(__file__).parent / "order_summary.csv"

def main():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"lesson.db not found at {DB_PATH.resolve()}")

    conn = sqlite3.connect(DB_PATH)

    sql = """
        SELECT 
            li.line_item_id,
            li.quantity,
            li.product_id,
            p.product_name,
            p.price
        FROM line_items li
        JOIN products p
          ON li.product_id = p.product_id
    """

    df = pd.read_sql_query(sql, conn)
    print("After JOIN:")
    print(df.head())

    df["total"] = df["quantity"] * df["price"]
    print("\nWith total column:")
    print(df.head())

    grouped = (
        df.groupby("product_id")
          .agg(
              line_item_id=("line_item_id", "count"),
              total=("total", "sum"),
              product_name=("product_name", "first")
          )
          .reset_index()
          .sort_values(by="product_name")
    )

    print("\nGrouped summary:")
    print(grouped.head())

    grouped.to_csv(OUT_CSV, index=False)
    print(f"\nSaved to {OUT_CSV.resolve()}")

    conn.close()

if __name__ == "__main__":
    main()
