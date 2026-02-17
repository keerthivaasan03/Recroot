from app import app, db
from sqlalchemy import text

with app.app_context():
    print("Migrating Application table for AI fields...")
    with db.engine.connect() as conn:
        columns = [
            ("ai_status", "VARCHAR(50)"),
            ("ai_explanation", "TEXT"),
            ("match_score", "INTEGER")
        ]
        
        for col_name, col_type in columns:
            try:
                conn.execute(text(f"ALTER TABLE application ADD COLUMN {col_name} {col_type}"))
                print(f"Added column '{col_name}' to Application table.")
            except Exception as e:
                print(f"Column '{col_name}' might already exist or error: {e}")
                
    print("Migration completed.")
