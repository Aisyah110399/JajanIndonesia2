from app import app, db
from models import Category, Product
from random import randint

def create_sample_data():
    with app.app_context():
        # Cek apakah data sudah ada
        if Category.query.count() > 0:
            print("Sample data already exists")
            return
        
        # Buat kategori
        categories = [
            {"name": "Keripik", "description": "Berbagai macam keripik dari bahan dasar yang berbeda"},
            {"name": "Kerupuk", "description": "Berbagai jenis kerupuk tradisional Indonesia"},
            {"name": "Makaroni", "description": "Jenis-jenis makaroni dengan berbagai macam varian's"},
            {"name": "Kacang", "description": "Macam-macam kacang-kacangan dengan cita rasa berbeda"},
            {"name": "Kue Basah", "description": "Macam-macam kue basah seperti brownies dan sejenisnya"}
        ]
        
        # Simpan kategori ke database
        category_objects = []
        for cat in categories:
            category = Category(name=cat["name"], description=cat["description"])
            db.session.add(category)
            category_objects.append(category)
        
        db.session.commit()
        print(f"Added {len(categories)} categories")
        
        # Buat produk
        products = [
            # Keripik
            {"name": "Keripik Singkong Balado", "description": "Keripik singkong dengan bumbu balado pedas", "price": 15000, "stock": 50, "category_id": 1, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/keripik.jpg"},
            {"name": "Keripik Pisang Coklat", "description": "Keripik pisang dengan lapisan coklat yang manis", "price": 18000, "stock": 30, "category_id": 1, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/keripikpisang.jpg"},
            {"name": "Keripik Tempe", "description": "Keripik tempe gurih dengan rasa original", "price": 12000, "stock": 40, "category_id": 1, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/keripiktempe.jpg"},
            
            # Kerupuk
            {"name": "Kerupuk Udang", "description": "Kerupuk udang besar dengan rasa udang yang kuat", "price": 20000, "stock": 25, "category_id": 2, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/kerupuk.jpg"},
            {"name": "Kerupuk Kulit", "description": "Kerupuk kulit renyah dengan bumbu rempah", "price": 22000, "stock": 20, "category_id": 2, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/kerupukkulit.jpg"},
            {"name": "Kerupuk Seblak", "description": "Kerupuk dengan bumbu seblak pedas khas Bandung", "price": 15000, "stock": 35, "category_id": 2, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/kerupukseblak.jpg"},
            
            # Makaroni
            {"name": "Manisan Salak", "description": "Manisan buah salak manis dengan sedikit asam", "price": 25000, "stock": 15, "category_id": 3, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/manisansalak.jpg"},
            {"name": "Manisan Mangga", "description": "Irisan mangga manis yang dikeringkan", "price": 23000, "stock": 18, "category_id": 3, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/manisanmangga.jpg"},
            {"name": "Dodol Garut", "description": "Dodol khas Garut dengan tekstur kenyal dan manis", "price": 28000, "stock": 22, "category_id": 3, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/dodol.jpg"},
            
            # Kacang
            {"name": "Nastar", "description": "Kue nastar dengan isi selai nanas homemade", "price": 35000, "stock": 20, "category_id": 4, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/nastar.jpg"},
            {"name": "Kastengel", "description": "Kue kering keju yang gurih dan lezat", "price": 40000, "stock": 15, "category_id": 4, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/kastengel.jpg"},
            {"name": "Putri Salju", "description": "Kue putri salju dengan taburan gula halus", "price": 32000, "stock": 25, "category_id": 4, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/putrisalju.jpg"},
            
            # Kue Basah
            {"name": "Bandrek Sachet", "description": "Minuman bandrek hangat dalam kemasan sachet", "price": 15000, "stock": 40, "category_id": 5, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/bandrek.jpg"},
            {"name": "Wedang Jahe", "description": "Minuman jahe instan untuk menghangatkan tubuh", "price": 18000, "stock": 30, "category_id": 5, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/wedangjahe.jpg"},
            {"name": "Bajigur", "description": "Minuman tradisional bajigur dalam kemasan siap seduh", "price": 20000, "stock": 25, "category_id": 5, "image_url": "https://assets.jumpseller.com/store/warungbebas/themescw/theme1/themes/bajigur.jpg"}
        ]
        
        # Simpan produk ke database
        for prod in products:
            product = Product(
                name=prod["name"],
                description=prod["description"],
                price=prod["price"],
                stock=prod["stock"],
                category_id=prod["category_id"],
                image_url=prod["image_url"]
            )
            db.session.add(product)
        
        db.session.commit()
        print(f"Added {len(products)} products")
        
        print("Sample data created successfully")

if __name__ == '__main__':
    create_sample_data()