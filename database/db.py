from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.dialects.sqlite import insert
from database.loader import loader_sql

from database.models import (
    BaseDB,
    Order,
    Stock,
    Sale
)


from database.config import DATABASE_URL, BASE_DIR_PATH

from reports.schemas import (
    OrdersSchema,
    SalesSchema,
    StocksSchema
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

def init_db() -> None:
    BaseDB.metadata.create_all(bind=engine)


def save_orders(session: Session, orders: list[OrdersSchema]) -> None:
    if not orders:
        return

    rows = [item.model_dump() for item in orders]
    stmt = insert(Order).values(rows).on_conflict_do_nothing(index_elements=['srid'])
    session.execute(stmt)


def save_sales(session: Session, sales: list[SalesSchema]) -> None:
    if not sales:
        return
    rows = [item.model_dump() for item in sales]
    stmt = insert(Sale).values(rows).on_conflict_do_nothing(index_elements=['sale_id'])
    session.execute(stmt)


def save_stocks(session: Session, stocks: list[StocksSchema]) -> None:
    if not stocks:
        return

    rows = [item.model_dump() for item in stocks]
    stmt = insert(Stock).values(rows)
    stmt = stmt.on_conflict_do_update(
        index_elements=["supplier_article", "warehouse_name"],
        set_={'quantity': stmt.excluded.quantity}
    )

    session.execute(stmt)



def load_data_to_db(
    orders: list[OrdersSchema],
    sales: list[SalesSchema],
    stocks: list[StocksSchema]
):
   
    with SessionLocal() as session:
        save_orders(session=session, orders=orders)
        save_sales(session=session, sales=sales)
        save_stocks(session=session, stocks=stocks)
        session.commit()


def get_weekly_report(path: str = 'get_weekly_report.sql'):
    params = {
        "start_date": "2026-11-23 00:00:00",
        "end_date": "2026-11-29 23:59:59",
    }

    query = text(loader_sql(BASE_DIR_PATH / path))
    
    with SessionLocal() as session:
        result = session.execute(query, params)
        rows = result.mappings().all()
        return rows

def get_days_of_supply(path: str = 'get_days_of_supply.sql'):
    params = {
            "start_date": "2026-11-23 00:00:00",
            "end_date": "2026-11-29 23:59:59",
        }
    query = text(loader_sql(BASE_DIR_PATH / path))
    with SessionLocal() as session:
        result = session.execute(query, params)
        return result.mappings().all()