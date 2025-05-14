from app import app, db
from models import User
from werkzeug.security import generate_password_hash

def create_admin_user():
    with app.app_context():
        # Cek apakah admin sudah ada
        admin = User.query.filter_by(username='admin').first()
        if admin:
            print("Admin user already exists")
            return
        
        # Buat admin baru
        admin = User(
            username='admin',
            email='admin@jajanan-nusantara.com',
            is_admin=True
        )
        admin.password_hash = generate_password_hash('admin123')
        
        # Simpan ke database
        db.session.add(admin)
        db.session.commit()
        print("Admin user created successfully")
        print("Username: admin")
        print("Password: admin123")

if __name__ == '__main__':
    create_admin_user()