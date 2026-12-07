from pydantic import BaseModel, Field
from datetime import datetime


class OrdersSchema(BaseModel):
    srid: str
    date: datetime
    supplier_article: str = Field(alias="supplierArticle")
    warehouse_name: str = Field(alias="warehouseName")
    region_name: str = Field(alias="regionName")
    total_price: float = Field(alias="totalPrice")
    discount_percent: int = Field(alias="discountPercent")
    price_with_disc: float = Field(alias="priceWithDisc")
    is_cancel: bool = Field(alias="isCancel")


class SalesSchema(BaseModel):
    sale_id: str = Field(alias="saleID")
    srid: str
    date: datetime
    supplier_article: str = Field(alias="supplierArticle")
    warehouse_name: str = Field(alias="warehouseName")
    price_with_disc: float = Field(alias="priceWithDisc")
    for_pay: float = Field(alias="forPay")


class StocksSchema(BaseModel):
    supplier_article: str = Field(alias="supplierArticle")
    warehouse_name: str = Field(alias="warehouseName")
    quantity: int


    