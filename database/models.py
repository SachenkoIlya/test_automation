from sqlalchemy.orm import DeclarativeBase

from datetime import datetime
from sqlalchemy import (
    String, 
    Float, 
    Integer, 
    Boolean, 
    DateTime, 
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column


class BaseDB(DeclarativeBase):
    pass



class Order(BaseDB):
    __tablename__ = 'orders'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    srid: Mapped[str] = mapped_column(String, unique=True)
    date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    supplier_article: Mapped[str] = mapped_column(String, nullable=False, index=True)
    warehouse_name: Mapped[str] = mapped_column(String, nullable=False)
    region_name: Mapped[str] = mapped_column(String, nullable=False)
    total_price: Mapped[float] = mapped_column(Float, nullable=False)
    discount_percent: Mapped[int] = mapped_column(Integer, nullable=False)
    price_with_disc: Mapped[float] = mapped_column(Float, nullable=False)
    is_cancel: Mapped[bool] = mapped_column(Boolean, nullable=False)




class Sale(BaseDB):
    __tablename__ = 'sales'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sale_id: Mapped[str] = mapped_column(String, unique=True)
    srid: Mapped[str] = mapped_column(String, nullable=False, index=True)
    date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    supplier_article: Mapped[str] = mapped_column(String, nullable=False, index=True)
    warehouse_name: Mapped[str] = mapped_column(String, nullable=False)
    price_with_disc: Mapped[float] = mapped_column(Float, nullable=False)
    for_pay: Mapped[float] = mapped_column(Float, nullable=False)




class Stock(BaseDB):
    __tablename__ = 'stocks'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    supplier_article: Mapped[str] = mapped_column(String, primary_key=False)
    warehouse_name: Mapped[str] = mapped_column(String, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            'supplier_article', 
            'warehouse_name', 
            name='uq_article_warehouse'
        ),
    )