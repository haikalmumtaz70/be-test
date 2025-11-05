from sqlalchemy import Column, String, Boolean, Float, Integer, Text, Enum, JSON, DECIMAL
import enum
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import declarative_base
from app.models.base import Base, TimestampMixin

class PaymentChannel(Base, TimestampMixin):
    __tablename__ = "payment_channel"
    
    channel_id = Column(UUID(as_uuid=True), primary_key=True)
    business_id = Column(UUID(as_uuid=True), nullable=False)
    ting_id = Column(UUID(as_uuid=True), nullable=False)
    channel_name = Column(String(255), nullable=False, unique=True)
    is_cash = Column(Boolean, default=False)
    is_payment_gateway = Column(Boolean, default=False)
    key = Column(JSON, nullable=True)
    payment_method = Column(JSON, nullable=True)
    notes = Column(Text, nullable=True)
    image = Column(String(255), nullable=True)
    is_active = Column(Boolean, nullable=False)
    
    def __repr__(self):
        return f"<Discount {self.channel_id})>"
    
    def to_dict(self):
        return {
            "channel_name": self.channel_name,
            "is_cash": self.is_cash,
            "is_payment_gateway": self.is_payment_gateway,
            "key": self.key,
            "payment_method": self.payment_method,
            "notes": self.notes,
            "image": self.image,
            "is_active": self.is_active,
        }

class SellingItem(Base, TimestampMixin):
    __tablename__ = "selling_item"
    
    selling_item_id = Column(UUID(as_uuid=True), primary_key=True)
    business_id = Column(UUID(as_uuid=True), nullable=False)
    ting_id = Column(UUID(as_uuid=True), nullable=False)
    item_id = Column(UUID(as_uuid=True), nullable=False)
    item_name = Column(String(255), nullable=False)
    unit = Column(String(255), nullable=False)
    selling_price = Column(DECIMAL(15, 2), nullable=False)
    
    def __repr__(self):
        return f"<Discount {self.selling_item_id})>"

    def to_dict(self):
        return {
            "item_name": self.item_name,
            "unit": self.unit,
            "selling_price": self.selling_price,
        }

class TypeRole(enum.Enum):
    SALES = 'SALES'
    RETURN = 'RETURN'
    
class Status(Base, TimestampMixin):
    __tablename__ = "status"
    
    status_id = Column(UUID(as_uuid=True), primary_key=True)
    business_id = Column(UUID(as_uuid=True), nullable=False)
    ting_id = Column(UUID(as_uuid=True), nullable=False)
    type = Column(Enum(TypeRole), nullable=False, default=TypeRole.SALES)
    status_name =  Column(String(255), unique = True, nullable = False)
    is_default =  Column(Boolean, default = True,  nullable = False)
    is_active =  Column(Boolean, default = True,  nullable = False)

    def __repr__(self):
        return f"<Discount {self.status_id})>"
    
    def to_dict(self):
        return {
            "type": self.type.value,
            "status_name": self.status_name,
            "is_default": self.is_default,
            "is_active": self.is_active,
        }
    
class Tax(Base, TimestampMixin):
    __tablename__ = "tax"
    
    tax_id = Column(UUID(as_uuid=True), primary_key=True)
    business_id = Column(UUID(as_uuid=True), nullable=False)
    ting_id = Column(UUID(as_uuid=True), nullable=False)
    tax_name = Column(String(255), nullable=False)
    tax_percentage = Column(DECIMAL(10, 2), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    def __repr__(self):
        return f"<Discount {self.tax_id})>"

    def to_dict(self):
        return {
            "tax_name": self.tax_name,
            "tax_percentage": self.tax_percentage,
            "is_active": self.is_active,
        }
        
class WarehouseSetting(Base, TimestampMixin):
    __tablename__ = "warehouse_setting"
    
    warehouse_setting_id = Column(UUID(as_uuid=True), primary_key=True)
    business_id = Column(UUID(as_uuid=True), nullable=False)
    ting_id = Column(UUID(as_uuid=True), nullable=False)
    warehouse_id = Column(UUID(as_uuid=True), nullable=False)
    order_priority = Column(Integer, nullable=False)
    
    def __repr__(self):
        return f"<Discount {self.warehouse_setting_id})>"
    
    def to_dict(self):
        return {
            "warehouse_id": self.warehouse_id,
            "order_priority": self.order_priority,
        }
    
