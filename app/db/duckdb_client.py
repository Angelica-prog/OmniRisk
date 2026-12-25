from pathlib import Path
import duckdb
import pandas as pd

class AnalyticsStore:
    def __init__(self, path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)

    def save_transactions(self, rows):
        if not rows:
            return 0
        frame = pd.DataFrame(rows)
        con = duckdb.connect(self.path)
        con.register("incoming", frame)
        con.execute("""
            CREATE TABLE IF NOT EXISTS transactions AS
            SELECT * FROM incoming WHERE 1=0
        """)
        con.execute("INSERT INTO transactions SELECT * FROM incoming")
        con.close()
        return len(frame)

    def count(self):
        if not Path(self.path).exists():
            return 0
        con = duckdb.connect(self.path, read_only=True)
        try:
            result = con.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
        except duckdb.CatalogException:
            result = 0
        con.close()
        return result
