from app import app, db, User, Candidate
from datetime import datetime

try:
    with app.app_context():
        print("App context created successfully.")
        
        # Test creating a user
        email = f"smoke_test_{datetime.now().strftime('%H%M%S')}@example.com"
        user = User(email=email, role='candidate')
        user.set_password('password')
        db.session.add(user)
        db.session.commit()
        print(f"User created: {user.email}")
        
        # Test creating a candidate profile (without resume)
        candidate = Candidate(
            user_id=user.id,
            name="Smoke Test Candidate",
            dob=datetime(1990, 1, 1),
            gender="Male",
            phone="1234567890"
        )
        db.session.add(candidate)
        db.session.commit()
        print(f"Candidate profile created: {candidate.name}")
        
        print("Smoke test passed!")
except Exception as e:
    print(f"Smoke test FAILED: {e}")
