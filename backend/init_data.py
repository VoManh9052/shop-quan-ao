import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

async def init_sample_data():
    # MongoDB connection
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    
    # Sample products data
    sample_products = [
        {
            "id": "1",
            "name": "Áo sơ mi nam cao cấp",
            "description": "Áo sơ mi nam chất liệu cotton cao cấp, thiết kế hiện đại, phù hợp cho môi trường công sở và dạo phố",
            "price": 450000,
            "category": "nam",
            "sizes": ["S", "M", "L", "XL"],
            "colors": ["Trắng", "Xanh Navy", "Đen"],
            "images": [
                "https://images.unsplash.com/photo-1562157873-818bc0726f68?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2Mzl8MHwxfHNlYXJjaHwzfHxjbG90aGluZ3xlbnwwfHx8fDE3NTgzMTMxNjZ8MA&ixlib=rb-4.1.0&q=85",
                "https://images.unsplash.com/photo-1489987707025-afc232f7ea0f?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2Mzl8MHwxfHNlYXJjaHw0fHxjbG90aGluZ3xlbnwwfHx8fDE3NTgzMTMxNjZ8MA&ixlib=rb-4.1.0&q=85"
            ],
            "stock": 50,
            "featured": True,
            "created_at": "2024-01-01T00:00:00"
        },
        {
            "id": "2",
            "name": "Váy maxi nữ thanh lịch",
            "description": "Váy maxi nữ chất liệu voan mềm mại, thiết kế thanh lịch phù hợp cho các buổi tiệc và dự sự kiện",
            "price": 680000,
            "category": "nu",
            "sizes": ["S", "M", "L"],
            "colors": ["Đỏ", "Xanh", "Đen", "Hồng"],
            "images": [
                "https://images.unsplash.com/photo-1525507119028-ed4c629a60a3?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2Mzl8MHwxfHNlYXJjaHwxfHxjbG90aGluZ3xlbnwwfHx8fDE3NTgzMTMxNjZ8MA&ixlib=rb-4.1.0&q=85",
                "https://images.pexels.com/photos/322207/pexels-photo-322207.jpeg"
            ],
            "stock": 30,
            "featured": True,
            "created_at": "2024-01-02T00:00:00"
        },
        {
            "id": "3",
            "name": "Quần jeans nam slim fit",
            "description": "Quần jeans nam form slim fit, chất liệu denim cao cấp, phù hợp với nhiều phong cách thời trang",
            "price": 550000,
            "category": "nam",
            "sizes": ["28", "30", "32", "34", "36"],
            "colors": ["Xanh đậm", "Xanh nhạt", "Đen"],
            "images": [
                "https://images.unsplash.com/photo-1532453288672-3a27e9be9efd?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2NDJ8MHwxfHNlYXJjaHw0fHxmYXNoaW9uJTIwc3RvcmV8ZW58MHx8fHwxNzU4NDAzNDU4fDA&ixlib=rb-4.1.0&q=85"
            ],
            "stock": 40,
            "featured": True,
            "created_at": "2024-01-03T00:00:00"
        },
        {
            "id": "4",
            "name": "Áo thun nữ basic",
            "description": "Áo thun nữ chất liệu cotton thoáng mát, thiết kế basic dễ phối đồ, thích hợp cho mọi hoạt động",
            "price": 250000,
            "category": "nu",
            "sizes": ["S", "M", "L", "XL"],
            "colors": ["Trắng", "Đen", "Hồng", "Xanh", "Vàng"],
            "images": [
                "https://images.unsplash.com/photo-1546213290-e1b492ab3eee?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2NDJ8MHwxfHNlYXJjaHwyfHxmYXNoaW9uJTIwc3RvcmV8ZW58MHx8fHwxNzU4NDAzNDU4fDA&ixlib=rb-4.1.0&q=85"
            ],
            "stock": 80,
            "featured": False,
            "created_at": "2024-01-04T00:00:00"
        },
        {
            "id": "5",
            "name": "Blazer nam công sở",
            "description": "Blazer nam thiết kế lịch lãm, chất liệu wool blend cao cấp, hoàn hảo cho môi trường công sở",
            "price": 890000,
            "category": "nam",
            "sizes": ["M", "L", "XL", "XXL"],
            "colors": ["Xám", "Đen", "Navy"],
            "images": [
                "https://images.unsplash.com/photo-1441986300917-64674bd600d8?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2NDJ8MHwxfHNlYXJjaHwzfHxmYXNoaW9uJTIwc3RvcmV8ZW58MHx8fHwxNzU4NDAzNDU4fDA&ixlib=rb-4.1.0&q=85"
            ],
            "stock": 25,
            "featured": True,
            "created_at": "2024-01-05T00:00:00"
        },
        {
            "id": "6",
            "name": "Chân váy chữ A nữ",
            "description": "Chân váy chữ A thiết kế trẻ trung, chất liệu cotton pha, dễ dàng mix match với nhiều trang phục",
            "price": 380000,
            "category": "nu",
            "sizes": ["S", "M", "L"],
            "colors": ["Đen", "Be", "Xanh rêu"],
            "images": [
                "https://images.pexels.com/photos/1488463/pexels-photo-1488463.jpeg"
            ],
            "stock": 35,
            "featured": False,
            "created_at": "2024-01-06T00:00:00"
        },
        {
            "id": "7",
            "name": "Hoodie unisex streetwear",
            "description": "Hoodie unisex phong cách streetwear, chất liệu fleece ấm áp, phù hợp cho cả nam và nữ",
            "price": 520000,
            "category": "ao",
            "sizes": ["S", "M", "L", "XL", "XXL"],
            "colors": ["Đen", "Trắng", "Xám", "Đỏ"],
            "images": [
                "https://images.unsplash.com/photo-1562157873-818bc0726f68?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2Mzl8MHwxfHNlYXJjaHwzfHxjbG90aGluZ3xlbnwwfHx8fDE3NTgzMTMxNjZ8MA&ixlib=rb-4.1.0&q=85"
            ],
            "stock": 60,
            "featured": True,
            "created_at": "2024-01-07T00:00:00"
        },
        {
            "id": "8",
            "name": "Đầm cocktail nữ sang trọng",
            "description": "Đầm cocktail thiết kế sang trọng, chất liệu satin cao cấp, hoàn hảo cho các bữa tiệc tối",
            "price": 1200000,
            "category": "nu",
            "sizes": ["S", "M", "L"],
            "colors": ["Đen", "Đỏ rượu vang", "Xanh navy"],
            "images": [
                "https://images.unsplash.com/photo-1525507119028-ed4c629a60a3?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2Mzl8MHwxfHNlYXJjaHwxfHxjbG90aGluZ3xlbnwwfHx8fDE3NTgzMTMxNjZ8MA&ixlib=rb-4.1.0&q=85"
            ],
            "stock": 15,
            "featured": True,
            "created_at": "2024-01-08T00:00:00"
        }
    ]

    # Sample promotions
    sample_promotions = [
        {
            "id": "promo1",
            "code": "WELCOME10",
            "description": "Giảm 10% cho khách hàng mới",
            "discount_type": "percentage",
            "discount_value": 10,
            "min_order_amount": 300000,
            "max_uses": 100,
            "used_count": 5,
            "is_active": True,
            "expires_at": None,
            "created_at": "2024-01-01T00:00:00"
        },
        {
            "id": "promo2",
            "code": "SALE50",
            "description": "Giảm 50.000đ cho đơn hàng từ 500.000đ",
            "discount_type": "fixed",
            "discount_value": 50000,
            "min_order_amount": 500000,
            "max_uses": 50,
            "used_count": 12,
            "is_active": True,
            "expires_at": None,
            "created_at": "2024-01-01T00:00:00"
        }
    ]

    try:
        # Clear existing data
        await db.products.delete_many({})
        await db.promotions.delete_many({})
        
        # Insert sample products
        if sample_products:
            await db.products.insert_many(sample_products)
            print(f"✅ Đã thêm {len(sample_products)} sản phẩm mẫu")

        # Insert sample promotions
        if sample_promotions:
            await db.promotions.insert_many(sample_promotions)
            print(f"✅ Đã thêm {len(sample_promotions)} khuyến mãi mẫu")

        print("🎉 Khởi tạo dữ liệu mẫu thành công!")
        
    except Exception as e:
        print(f"❌ Lỗi khi khởi tạo dữ liệu: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(init_sample_data())