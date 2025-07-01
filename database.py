# database.py
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# Configuración de la base de datos
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./shopify_app.db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Shop(Base):
    __tablename__ = "shops"

    id = Column(Integer, primary_key=True, index=True)
    shop_domain = Column(String(255), unique=True, index=True)
    access_token = Column(String(255))
    installed_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    shop_id = Column(Integer, index=True)
    session_id = Column(String(255), unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), index=True)
    message = Column(Text)
    is_bot = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Message(Base):
    __tablename__ = "messages"
    id          = Column(Integer, primary_key=True, index=True)
    session_id  = Column(String, index=True, nullable=False)
    sender      = Column(String, nullable=False)   # "user" o "bot"
    text        = Column(String, nullable=False)
    is_closed   = Column(Boolean, default=False)
    created_at  = Column(DateTime, default=datetime.utcnow)

# Función para obtener la sesión de la base de datos
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Función para inicializar la base de datos
def init_db():
    Base.metadata.create_all(bind=engine)

# Función para guardar una tienda
def save_shop(db: SessionLocal, shop_domain: str, access_token: str):
    shop = Shop(
        shop_domain=shop_domain,
        access_token=access_token,
        installed_at=datetime.utcnow(),
        is_active=True
    )
    db.add(shop)
    db.commit()
    db.refresh(shop)
    return shop

# Función para obtener una tienda
def get_shop(db: SessionLocal, shop_domain: str):
    return db.query(Shop).filter(Shop.shop_domain == shop_domain).first()

# Función para actualizar una tienda
def update_shop(db: SessionLocal, shop_domain: str, access_token: str):
    shop = get_shop(db, shop_domain)
    if shop:
        shop.access_token = access_token
        shop.updated_at = datetime.utcnow()
        shop.is_active = True
        db.commit()
        db.refresh(shop)
    return shop

# Función para desactivar una tienda
def deactivate_shop(db: SessionLocal, shop_domain: str):
    shop = get_shop(db, shop_domain)
    if shop:
        shop.is_active = False
        shop.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(shop)
    return shop

# Función para crear una sesión de chat
def create_chat_session(db: SessionLocal, shop_id: int, session_id: str):
    session = ChatSession(
        shop_id=shop_id,
        session_id=session_id,
        created_at=datetime.utcnow(),
        last_activity=datetime.utcnow(),
        is_active=True
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session

# Función para guardar un mensaje de chat
def save_chat_message(db: SessionLocal, session_id: str, message: str, is_bot: bool = False):
    chat_message = ChatMessage(
        session_id=session_id,
        message=message,
        is_bot=is_bot,
        created_at=datetime.utcnow()
    )
    db.add(chat_message)
    db.commit()
    db.refresh(chat_message)
    return chat_message

# Función para obtener el historial de chat
def get_chat_history(db: SessionLocal, session_id: str, limit: int = 10):
    return db.query(ChatMessage)\
        .filter(ChatMessage.session_id == session_id)\
        .order_by(ChatMessage.created_at.desc())\
        .limit(limit)\
        .all()

# Inicializar la base de datos cuando se importa el módulo
init_db()