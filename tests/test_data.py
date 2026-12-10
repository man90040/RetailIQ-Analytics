import sqlite3, unittest
from pathlib import Path
class DataTests(unittest.TestCase):
    def setUp(self): self.db=sqlite3.connect(Path(__file__).resolve().parents[1]/'data/retailiq.sqlite')
    def tearDown(self): self.db.close()
    def test_keys(self): self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(),[])
    def test_orders(self): self.assertEqual(self.db.execute('SELECT count(*) FROM orders').fetchone()[0],40000)
    def test_revenue(self): self.assertEqual(self.db.execute('SELECT sum(revenue_cents) FROM order_lines').fetchone(),self.db.execute('SELECT sum(revenue_cents) FROM fact_sales').fetchone())
    def test_status(self): self.assertEqual(self.db.execute("SELECT count(*) FROM fact_sales WHERE status!='Delivered' AND (revenue_cents!=0 OR cost_cents!=0)").fetchone()[0],0)
