import app.db as db
from sqlalchemy import text

with db.get_conn() as conn:
    conn.execute(text("ALTER USER postgres WITH PASSWORD 'MyNewPassword1234'"))
    conn.commit()
print('Postgres password updated')
