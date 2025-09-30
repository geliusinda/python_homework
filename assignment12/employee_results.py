import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

conn = sqlite3.connect('../db/lesson.db')
q = """
SELECT last_name,
       SUM(price * quantity) AS revenue
FROM employees e
JOIN orders o ON e.employee_id = o.employee_id
JOIN line_items l ON o.order_id = l.order_id
JOIN products p ON l.product_id = p.product_id
GROUP BY e.employee_id
ORDER BY revenue DESC;
"""
employee_results = pd.read_sql_query(q, conn)
conn.close()

ax = employee_results.plot(kind='bar', x='last_name', y='revenue', legend=False, color='#4C78A8', title='Revenue by Employee')
ax.set_xlabel('Employee')
ax.set_ylabel('Revenue ($)')
plt.tight_layout()
plt.show()
