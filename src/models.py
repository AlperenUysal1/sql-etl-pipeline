from sqlalchemy import Column, String, Float, Integer, DateTime
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class SalesRecord(Base):
    __tablename__ = 'sales_records'

    order_id = Column(String(50), primary_key=True)
    product_name = Column(String(255))
    product_category = Column(String(100))
    price = Column(Float)
    quantity = Column(Integer)
    total_revenue = Column(Float)
    order_date = Column(DateTime)

    def __repr__(self):
        return f"<SalesRecord(order_id={self.order_id}, product={self.product_name}, rev={self.total_revenue})>"
