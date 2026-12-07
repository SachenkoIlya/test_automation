import json
from reports.schemas import (
    OrdersSchema,
    StocksSchema,
    SalesSchema
)
from typing import Literal
from collections import Counter
from datetime import datetime
from pathlib import Path


ReportItem = OrdersSchema | StocksSchema | SalesSchema
ReportName = Literal['orders', 'stocks', 'sales']

MAP = {
    'orders': {
        'schema': OrdersSchema,
        'path': Path("reports", "orders.json")
    },
    'stocks': {
        'schema': StocksSchema,
        'path': Path("reports", "stocks.json")
    },
    'sales': {
        'schema': SalesSchema,
        'path': Path("reports", "sales.json")
    }
}


def read_report(report_name: ReportName) -> list[ReportItem]:

    data = MAP.get(report_name)
    schema = data['schema']

    with open(data['path'], 'r', encoding='utf-8') as file:
        report = json.load(file)
    return [schema.model_validate(r) for r in report]



def duplicate_search(report_name: str, report: list[ReportItem]) -> list[ReportItem]:
    data_dict = {
        'orders': list({r.srid: r for r in report}.values()),
        'sales': list({r.sale_id: r for r in report}.values()),
        'stocks': list({((r.supplier_article, r.warehouse_name)): r for r in report}.values())
    }
    return data_dict.get(report_name)


def check_valid_articles(
    valid_articles: set[str], 
    report: list[ReportItem], 
    report_name: str
) -> None:
    if report_name in {'stocks'}:
        return
    article = valid_articles - {r.supplier_article for r in report}
    print(f"Не валидные артикулы: {report_name}: {article}")


def check_characters_in_sales(report_name: str, report: list[SalesSchema]):
    string = f"Кривые знаки {report_name}:"
    data = [
        r.sale_id for r in report
        if (r.sale_id.startswith('S') and r.for_pay <= 0)
        or (r.sale_id.startswith('R') and r.for_pay >= 0)
    ]
    print(string, data)


def check_the_buyout_in_ordes(
    sales: list[SalesSchema], 
    orders: list[OrdersSchema]
):
    cancelled_srids = {o.srid for o in orders if o.is_cancel}
    print(
        f"Выкупы отменённых заказов:", 
        [
            r.sale_id for r in sales 
            if r.srid in cancelled_srids 
            and r.sale_id.startswith('S')
        ]
    )


def check_characters_in_orders(report: list[OrdersSchema], report_name: str):
    string = f"Кривые знаки в {report_name}"
    data = [r.srid for r in report if r.price_with_disc <= 0]
    print(string, data)

