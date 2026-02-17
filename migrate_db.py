from app import app, db
from sqlalchemy import text

with app.app_context():
    # create the application table if it doesn't exist
    # Since we use db.create_all() in the main app, it might handle new tables, 
    # but for existing tables (Job), we need to manually alter them if not using Flask-Migrate.
    
    # Try creating new tables first
    db.create_all()
    print("Created new tables (if any).")

    # Manually add columns to Job table if they don't exist
    with db.engine.connect() as conn:
        try:
            conn.execute(text("ALTER TABLE job ADD COLUMN location VARCHAR(100)"))
            print("Added column 'location' to Job table.")
        except Exception as e:
            print(f"Column 'location' might already exist: {e}")

        try:
            conn.execute(text("ALTER TABLE job ADD COLUMN job_type VARCHAR(50)"))
            print("Added column 'job_type' to Job table.")
        except Exception as e:
            print(f"Column 'job_type' might already exist: {e}")

        try:
            conn.execute(text("ALTER TABLE job ADD COLUMN short_description VARCHAR(200)"))
            print("Added column 'short_description' to Job table.")
        except Exception as e:
            print(f"Column 'short_description' might already exist: {e}")
            
    print("Database migration completed.")
