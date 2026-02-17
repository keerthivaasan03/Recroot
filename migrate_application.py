from app import app, db
from sqlalchemy import text

with app.app_context():
    print("Migrating Application table...")
    with db.engine.connect() as conn:
        columns = [
            ("full_name", "VARCHAR(100)"),
            ("email", "VARCHAR(100)"),
            ("phone", "VARCHAR(20)"),
            ("resume_path", "VARCHAR(200)"),
            ("experience", "TEXT"),
            ("skills", "TEXT"),
            ("cover_letter", "TEXT")
        ]
        
        for col_name, col_type in columns:
            try:
                conn.execute(text(f"ALTER TABLE application ADD COLUMN {col_name} {col_type}"))
                print(f"Added column '{col_name}' to Application table.")
            except Exception as e:
                print(f"Column '{col_name}' might already exist or error: {e}")
                
    print("Migration completed.")
