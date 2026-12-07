from parser import (
    read_report,
    duplicate_search,
    check_valid_articles,
    check_characters_in_sales,
    check_characters_in_orders,
    check_the_buyout_in_ordes
    )
from database.db import load_data_to_db, init_db, get_weekly_report


def load_data():
    # 'orders', 'sales', 
    reports = ['stocks', 'sales', 'orders']
    result_reports = {}

    for report_name in reports:
        report = read_report(report_name)
        result = duplicate_search(report_name, report)
        # check_date_ranges(report_name, result)

        if report_name == 'stocks':
            valid_articles = {r.supplier_article for r in result}

        check_valid_articles(
            valid_articles=valid_articles,
            report=result,
            report_name=report_name
        )

        if report_name == 'sales':
            check_characters_in_sales(report_name=report_name,  report=result)
            
        if report_name == 'orders':
            check_characters_in_orders(report_name=report_name, report=result)
        result_reports[report_name] = report


    
    check_the_buyout_in_ordes(
        sales=result_reports['sales'],
        orders=result_reports['orders']
    )

    init_db()
    
    load_data_to_db(
        orders=result_reports['orders'],
        sales=result_reports['sales'],
        stocks=result_reports['stocks'],
    )

    
    

# if __name__ == '__main__':
#     main()
#     # py -m main