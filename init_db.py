from app import app, db

# Inisialisasi database
with app.app_context():
    db.create_all()
    print("Database initialized successfully!")