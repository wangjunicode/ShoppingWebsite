"""Database configuration and initialization"""
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from config import settings

# Ensure database directory exists
workspace_dir = Path(__file__).parent.parent.parent
db_path = workspace_dir / settings.database_path
db_path.parent.mkdir(parents=True, exist_ok=True)

# Create engine
DATABASE_URL = f"sqlite:///{db_path}"
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=settings.debug
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables and seed data"""
    from models import user, category, product, cart, order, address
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Seed initial data
    db = SessionLocal()
    try:
        _seed_admin(db)
        _seed_categories(db)
        _seed_products(db)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()


def _seed_admin(db):
    """Create default admin user"""
    from models.user import User
    from utils.security import get_password_hash
    
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin:
        admin = User(
            username="admin",
            email="admin@shop.com",
            password_hash=get_password_hash("admin123"),
            nickname="Administrator",
            role="admin",
            is_active=True
        )
        db.add(admin)
        print("Created default admin user (admin/admin123)")


def _seed_categories(db):
    """Create sample categories"""
    from models.category import Category
    
    if db.query(Category).count() > 0:
        return
    
    categories_data = [
        {"name": "电子产品", "icon": "Monitor", "sort_order": 1, "children": [
            {"name": "手机", "icon": "Iphone", "sort_order": 1},
            {"name": "电脑", "icon": "Monitor", "sort_order": 2},
            {"name": "平板", "icon": "Iphone", "sort_order": 3},
            {"name": "配件", "icon": "Headset", "sort_order": 4},
        ]},
        {"name": "服装鞋帽", "icon": "Goods", "sort_order": 2, "children": [
            {"name": "男装", "icon": "Male", "sort_order": 1},
            {"name": "女装", "icon": "Female", "sort_order": 2},
            {"name": "鞋子", "icon": "Goods", "sort_order": 3},
            {"name": "配饰", "icon": "Present", "sort_order": 4},
        ]},
        {"name": "食品饮料", "icon": "Coffee", "sort_order": 3, "children": [
            {"name": "零食", "icon": "IceCream", "sort_order": 1},
            {"name": "饮料", "icon": "Coffee", "sort_order": 2},
            {"name": "生鲜", "icon": "Apple", "sort_order": 3},
        ]},
        {"name": "家居生活", "icon": "House", "sort_order": 4, "children": [
            {"name": "家具", "icon": "House", "sort_order": 1},
            {"name": "家纺", "icon": "House", "sort_order": 2},
            {"name": "厨具", "icon": "Bowl", "sort_order": 3},
        ]},
        {"name": "图书文具", "icon": "Reading", "sort_order": 5, "children": [
            {"name": "图书", "icon": "Reading", "sort_order": 1},
            {"name": "文具", "icon": "EditPen", "sort_order": 2},
        ]},
    ]
    
    for cat_data in categories_data:
        children = cat_data.pop("children", [])
        parent = Category(**cat_data)
        db.add(parent)
        db.flush()
        
        for child_data in children:
            child = Category(parent_id=parent.id, **child_data)
            db.add(child)
    
    print("Created sample categories")


def _seed_products(db):
    """Create sample products"""
    from models.product import Product, ProductImage, ProductSpec
    from models.category import Category
    
    if db.query(Product).count() > 0:
        return
    
    # Get some category IDs
    phone_cat = db.query(Category).filter(Category.name == "手机").first()
    computer_cat = db.query(Category).filter(Category.name == "电脑").first()
    men_cat = db.query(Category).filter(Category.name == "男装").first()
    snack_cat = db.query(Category).filter(Category.name == "零食").first()
    
    products_data = [
        {
            "category_id": phone_cat.id if phone_cat else 1,
            "name": "智能手机 Pro Max",
            "price": 5999.00,
            "original_price": 6999.00,
            "stock": 100,
            "sales": 520,
            "description": "旗舰级智能手机，搭载最新处理器，超清摄像头",
            "detail_html": "<h3>产品特色</h3><ul><li>6.7英寸超视网膜显示屏</li><li>A17仿生芯片</li><li>4800万像素主摄</li></ul>",
            "images": [
                "https://picsum.photos/seed/phone1/400/400",
                "https://picsum.photos/seed/phone2/400/400",
            ],
            "specs": [
                {"name": "颜色", "value": "深空黑", "price_adjustment": 0, "stock": 50},
                {"name": "颜色", "value": "银色", "price_adjustment": 0, "stock": 30},
                {"name": "颜色", "value": "金色", "price_adjustment": 100, "stock": 20},
            ]
        },
        {
            "category_id": computer_cat.id if computer_cat else 1,
            "name": "轻薄笔记本电脑",
            "price": 7999.00,
            "original_price": 8999.00,
            "stock": 50,
            "sales": 280,
            "description": "超轻薄设计，强劲性能，全天候续航",
            "detail_html": "<h3>产品特色</h3><ul><li>14英寸2.8K OLED屏</li><li>最新处理器</li><li>16GB内存</li></ul>",
            "images": [
                "https://picsum.photos/seed/laptop1/400/400",
                "https://picsum.photos/seed/laptop2/400/400",
            ],
            "specs": [
                {"name": "配置", "value": "i5/16G/512G", "price_adjustment": 0, "stock": 30},
                {"name": "配置", "value": "i7/16G/1T", "price_adjustment": 1000, "stock": 20},
            ]
        },
        {
            "category_id": men_cat.id if men_cat else 1,
            "name": "经典商务衬衫",
            "price": 299.00,
            "original_price": 399.00,
            "stock": 200,
            "sales": 1520,
            "description": "纯棉面料，舒适透气，经典版型",
            "detail_html": "<h3>产品特色</h3><ul><li>100%纯棉</li><li>免烫工艺</li><li>经典修身版型</li></ul>",
            "images": [
                "https://picsum.photos/seed/shirt1/400/400",
            ],
            "specs": [
                {"name": "尺码", "value": "M", "price_adjustment": 0, "stock": 50},
                {"name": "尺码", "value": "L", "price_adjustment": 0, "stock": 80},
                {"name": "尺码", "value": "XL", "price_adjustment": 0, "stock": 70},
            ]
        },
        {
            "category_id": snack_cat.id if snack_cat else 1,
            "name": "进口坚果礼盒",
            "price": 168.00,
            "original_price": 218.00,
            "stock": 300,
            "sales": 3200,
            "description": "精选进口坚果，营养美味，送礼首选",
            "detail_html": "<h3>产品特色</h3><ul><li>6种坚果组合</li><li>原味烘焙</li><li>精美礼盒包装</li></ul>",
            "images": [
                "https://picsum.photos/seed/nut1/400/400",
            ],
            "specs": [
                {"name": "规格", "value": "500g", "price_adjustment": 0, "stock": 200},
                {"name": "规格", "value": "1000g", "price_adjustment": 80, "stock": 100},
            ]
        },
    ]
    
    for prod_data in products_data:
        images = prod_data.pop("images", [])
        specs = prod_data.pop("specs", [])
        
        product = Product(**prod_data)
        db.add(product)
        db.flush()
        
        for i, img_url in enumerate(images):
            img = ProductImage(product_id=product.id, url=img_url, sort_order=i)
            db.add(img)
        
        for spec_data in specs:
            spec = ProductSpec(product_id=product.id, **spec_data)
            db.add(spec)
    
    print("Created sample products")
