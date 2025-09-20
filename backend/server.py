from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timedelta, timezone
import jwt
from passlib.context import CryptContext
import asyncio

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT and Password encryption setup
SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer(auto_error=False)

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# User Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    full_name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    role: str = "customer"  # "customer" or "admin"
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone: Optional[str] = None
    address: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: User

# Product Models
class Product(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    price: float
    category: str
    sizes: List[str] = []
    colors: List[str] = []
    images: List[str] = []
    stock: int = 0
    featured: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProductCreate(BaseModel):
    name: str
    description: str
    price: float
    category: str
    sizes: List[str] = []
    colors: List[str] = []
    images: List[str] = []
    stock: int = 0
    featured: bool = False

# Order Models
class OrderItem(BaseModel):
    product_id: str
    name: str
    price: float
    quantity: int
    size: Optional[str] = None
    color: Optional[str] = None

class Order(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    items: List[OrderItem]
    total_amount: float
    status: str = "pending"  # pending, confirmed, shipped, delivered, cancelled
    shipping_address: str
    payment_method: str
    payment_status: str = "pending"
    discount_code: Optional[str] = None
    discount_amount: float = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class OrderCreate(BaseModel):
    items: List[OrderItem]
    shipping_address: str
    payment_method: str
    discount_code: Optional[str] = None

# Wishlist Model
class WishlistItem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    product_id: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Chat Models
class ChatMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: Optional[str] = None
    session_id: str
    message: str
    response: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ChatRequest(BaseModel):
    message: str
    session_id: str

# Promotion Models
class Promotion(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    code: str
    description: str
    discount_type: str  # "percentage" or "fixed"
    discount_value: float
    min_order_amount: float = 0
    max_uses: Optional[int] = None
    used_count: int = 0
    is_active: bool = True
    expires_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PromotionCreate(BaseModel):
    code: str
    description: str
    discount_type: str
    discount_value: float
    min_order_amount: float = 0
    max_uses: Optional[int] = None
    expires_at: Optional[datetime] = None

# Utility Functions
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    print(f"DEBUG: Credentials received: {credentials is not None}")
    if not credentials:
        print("DEBUG: No credentials provided")
        return None
    
    try:
        print(f"DEBUG: Decoding token: {credentials.credentials[:20]}...")
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        print(f"DEBUG: User ID from token: {user_id}")
        if user_id is None:
            print("DEBUG: No user ID in token")
            return None
    except jwt.PyJWTError as e:
        print(f"DEBUG: JWT decode error: {e}")
        return None
    
    print(f"DEBUG: Looking up user in database: {user_id}")
    user = await db.users.find_one({"id": user_id})
    print(f"DEBUG: User found in DB: {user is not None}")
    if user is None:
        print("DEBUG: User not found in database")
        return None
    return User(**user)

async def get_admin_user(current_user: User = Depends(get_current_user)):
    if not current_user or current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user

# Initialize admin user
async def init_admin():
    admin_email = "admin@fashionhub.com"
    admin_password = "123"
    
    existing_admin = await db.users.find_one({"email": admin_email})
    if not existing_admin:
        admin_user = User(
            email=admin_email,
            full_name="Administrator",
            role="admin"
        )
        admin_dict = admin_user.dict()
        admin_dict["password"] = get_password_hash(admin_password)
        await db.users.insert_one(admin_dict)
        print("Admin user created: admin@fashionhub.com / 123")

# Authentication Routes
@api_router.post("/auth/register", response_model=Token)
async def register(user: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user
    user_dict = user.dict()
    user_dict["password"] = get_password_hash(user.password)
    new_user = User(**{k: v for k, v in user_dict.items() if k != "password"})
    
    # Insert the new_user dict (which has the correct id) plus password
    insert_dict = new_user.dict()
    insert_dict["password"] = user_dict["password"]
    await db.users.insert_one(insert_dict)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": new_user.id}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer", user=new_user)

@api_router.post("/auth/login", response_model=Token)
async def login(user: UserLogin):
    db_user = await db.users.find_one({"email": user.email})
    if not db_user or not verify_password(user.password, db_user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    user_obj = User(**db_user)
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_obj.id}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer", user=user_obj)

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return current_user

# Product Routes
@api_router.get("/products", response_model=List[Product])
async def get_products(category: Optional[str] = None, featured: Optional[bool] = None):
    filter_dict = {}
    if category:
        filter_dict["category"] = category
    if featured is not None:
        filter_dict["featured"] = featured
    
    products = await db.products.find(filter_dict).to_list(1000)
    return [Product(**product) for product in products]

@api_router.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: str):
    product = await db.products.find_one({"id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return Product(**product)

@api_router.post("/products", response_model=Product)
async def create_product(product: ProductCreate, admin: User = Depends(get_admin_user)):
    product_obj = Product(**product.dict())
    await db.products.insert_one(product_obj.dict())
    return product_obj

@api_router.put("/products/{product_id}", response_model=Product)
async def update_product(product_id: str, product: ProductCreate, admin: User = Depends(get_admin_user)):
    existing_product = await db.products.find_one({"id": product_id})
    if not existing_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    updated_product = Product(id=product_id, **product.dict())
    await db.products.replace_one({"id": product_id}, updated_product.dict())
    return updated_product

@api_router.delete("/products/{product_id}")
async def delete_product(product_id: str, admin: User = Depends(get_admin_user)):
    result = await db.products.delete_one({"id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}

# Wishlist Routes
@api_router.get("/wishlist", response_model=List[Product])
async def get_wishlist(current_user: User = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    wishlist_items = await db.wishlist.find({"user_id": current_user.id}).to_list(1000)
    product_ids = [item["product_id"] for item in wishlist_items]
    
    products = await db.products.find({"id": {"$in": product_ids}}).to_list(1000)
    return [Product(**product) for product in products]

@api_router.post("/wishlist/{product_id}")
async def add_to_wishlist(product_id: str, current_user: User = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # Check if product exists
    product = await db.products.find_one({"id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Check if already in wishlist
    existing = await db.wishlist.find_one({"user_id": current_user.id, "product_id": product_id})
    if existing:
        return {"message": "Product already in wishlist"}
    
    wishlist_item = WishlistItem(user_id=current_user.id, product_id=product_id)
    await db.wishlist.insert_one(wishlist_item.dict())
    return {"message": "Product added to wishlist"}

@api_router.delete("/wishlist/{product_id}")
async def remove_from_wishlist(product_id: str, current_user: User = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    result = await db.wishlist.delete_one({"user_id": current_user.id, "product_id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found in wishlist")
    return {"message": "Product removed from wishlist"}

# Order Routes
@api_router.post("/orders", response_model=Order)
async def create_order(order: OrderCreate, current_user: User = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # Calculate total
    total = sum(item.price * item.quantity for item in order.items)
    
    # Apply discount if code provided
    discount_amount = 0
    if order.discount_code:
        promo = await db.promotions.find_one({"code": order.discount_code, "is_active": True})
        if promo:
            if promo["discount_type"] == "percentage":
                discount_amount = total * (promo["discount_value"] / 100)
            else:
                discount_amount = promo["discount_value"]
            total -= discount_amount
    
    order_obj = Order(
        user_id=current_user.id,
        items=order.items,
        total_amount=total,
        shipping_address=order.shipping_address,
        payment_method=order.payment_method,
        discount_code=order.discount_code,
        discount_amount=discount_amount
    )
    
    await db.orders.insert_one(order_obj.dict())
    return order_obj

@api_router.get("/orders", response_model=List[Order])
async def get_orders(current_user: User = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    if current_user.role == "admin":
        orders = await db.orders.find().to_list(1000)
    else:
        orders = await db.orders.find({"user_id": current_user.id}).to_list(1000)
    
    return [Order(**order) for order in orders]

@api_router.put("/orders/{order_id}/status")
async def update_order_status(order_id: str, status: str, admin: User = Depends(get_admin_user)):
    result = await db.orders.update_one(
        {"id": order_id},
        {"$set": {"status": status}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"message": "Order status updated"}

# Chat Routes (AI Chatbot)
@api_router.post("/chat")
async def chat_with_ai(chat_request: ChatRequest, current_user: Optional[User] = Depends(get_current_user)):
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        # Initialize chat
        api_key = os.environ.get('EMERGENT_LLM_KEY')
        if not api_key:
            raise HTTPException(status_code=500, detail="AI service not configured")
        
        chat = LlmChat(
            api_key=api_key,
            session_id=chat_request.session_id,
            system_message="Bạn là trợ lý AI của cửa hàng thời trang. Hãy giúp khách hàng với các câu hỏi về sản phẩm, đơn hàng, và dịch vụ. Trả lời bằng tiếng Việt một cách thân thiện và chuyên nghiệp."
        ).with_model("openai", "gpt-4o")
        
        user_message = UserMessage(text=chat_request.message)
        response = await chat.send_message(user_message)
        
        # Save chat history
        chat_message = ChatMessage(
            user_id=current_user.id if current_user else None,
            session_id=chat_request.session_id,
            message=chat_request.message,
            response=response
        )
        await db.chat_messages.insert_one(chat_message.dict())
        
        return {"response": response}
    except Exception as e:
        return {"response": "Xin lỗi, tôi đang gặp sự cố kỹ thuật. Vui lòng thử lại sau."}

# Promotion Routes
@api_router.get("/promotions", response_model=List[Promotion])
async def get_promotions(admin: User = Depends(get_admin_user)):
    promotions = await db.promotions.find().to_list(1000)
    return [Promotion(**promo) for promo in promotions]

@api_router.post("/promotions", response_model=Promotion)
async def create_promotion(promotion: PromotionCreate, admin: User = Depends(get_admin_user)):
    promo_obj = Promotion(**promotion.dict())
    await db.promotions.insert_one(promo_obj.dict())
    return promo_obj

@api_router.post("/promotions/validate")
async def validate_promotion(code: str, total_amount: float):
    promo = await db.promotions.find_one({"code": code, "is_active": True})
    if not promo:
        raise HTTPException(status_code=404, detail="Invalid promotion code")
    
    # Check expiry
    if promo.get("expires_at") and datetime.now(timezone.utc) > promo["expires_at"]:
        raise HTTPException(status_code=400, detail="Promotion code expired")
    
    # Check minimum order amount
    if total_amount < promo["min_order_amount"]:
        raise HTTPException(
            status_code=400, 
            detail=f"Minimum order amount is {promo['min_order_amount']}"
        )
    
    # Check usage limit
    if promo.get("max_uses") and promo["used_count"] >= promo["max_uses"]:
        raise HTTPException(status_code=400, detail="Promotion code usage limit reached")
    
    # Calculate discount
    if promo["discount_type"] == "percentage":
        discount = total_amount * (promo["discount_value"] / 100)
    else:
        discount = promo["discount_value"]
    
    return {
        "valid": True,
        "discount_amount": discount,
        "description": promo["description"]
    }

# Admin Statistics
@api_router.get("/admin/stats")
async def get_admin_stats(admin: User = Depends(get_admin_user)):
    total_products = await db.products.count_documents({})
    total_orders = await db.orders.count_documents({})
    total_customers = await db.users.count_documents({"role": "customer"})
    
    # Revenue calculation
    orders = await db.orders.find({"status": {"$ne": "cancelled"}}).to_list(None)
    total_revenue = sum(order["total_amount"] for order in orders)
    
    return {
        "total_products": total_products,
        "total_orders": total_orders,
        "total_customers": total_customers,
        "total_revenue": total_revenue
    }

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    await init_admin()

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()