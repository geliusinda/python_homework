import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

conn = sqlite3.connect('../db/lesson.db')
q = """
SELECT o.order_id AS order_id,
       SUM(p.price * l.quantity) AS total_price
FROM orders o
JOIN line_items l ON o.order_id = l.order_id
JOIN products p ON l.product_id = p.product_id
GROUP BY o.order_id
ORDER BY o.order_id;
"""
df = pd.read_sql_query(q, conn)
conn.close()

df['cumulative'] = df['total_price'].cumsum()

ax = df.plot(x='order_id', y='cumulative', kind='line', marker='o', title='Cumulative Revenue by Order')
ax.set_xlabel('Order ID')
ax.set_ylabel('Cumulative Revenue ($)')
plt.tight_layout()
plt.show()
