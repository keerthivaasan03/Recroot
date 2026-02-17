from app import app, db, User

with app.app_context():
    users = User.query.all()
    print(f"Total Users: {len(users)}")
    for u in users:
        print(f"ID: {u.id}, Email: {u.email}, Role: {u.role}, Verified: {u.is_verified}, Hash: {u.password_hash[:10]}...")
