"""Deterministic order lines, one backdated revision and atomic ingestion."""
from datetime import date, timedelta
from random import Random

from psycopg2.extras import execute_values

STORES = ['Центр', 'Парк', 'Север', 'Вокзал']
PRODUCTS = [('Кофе', 'Напитки', 380, 240), ('Чай', 'Напитки', 170, 95),
            ('Какао', 'Напитки', 220, 130), ('Рис', 'Бакалея', 120, 70),
            ('Гречка', 'Бакалея', 95, 55), ('Паста', 'Бакалея', 150, 90),
            ('Молоко', 'Молочные', 110, 75), ('Сыр', 'Молочные', 340, 210),
            ('Йогурт', 'Молочные', 80, 52)]


def orders():
    rng = Random(42)
    receipt = 0
    for offset in range(365):
        day = date(2025, 1, 1) + timedelta(days=offset)
        for store_id, traffic in enumerate([20, 12, 15, 17], 1):
            count = traffic + rng.randint(-3, 3) + 5*(day.weekday() >= 5) + 6*(day.month == 12)
            for _ in range(count):
                receipt += 1
                for pos, sku in enumerate(rng.sample(range(1, 10), rng.randint(1, 4)), 1):
                    _, _, price, cost = PRODUCTS[sku-1]
                    if store_id == 3 and day.month >= 7:
                        cost += 10
                    yield (receipt*10+pos, receipt, day, store_id, sku,
                           rng.randint(1, 3), price, cost, 1)


def ingest(conn, rows):
    with conn, conn.cursor() as c:
        c.execute("""
            create schema if not exists raw;
            create table if not exists raw.stores(id int primary key, name text not null);
            create table if not exists raw.products(id int primary key, name text, category text);
            create table if not exists raw.lines(
                id int primary key, receipt int not null, sold_on date not null,
                store_id int references raw.stores, sku int references raw.products,
                qty int not null check(qty>0), price int not null check(price>0),
                cost int not null check(cost>=0), revision int not null check(revision>0));
            create temp table incoming (like raw.lines including all) on commit drop;
        """)
        execute_values(c, """insert into raw.stores values %s on conflict(id)
                           do update set name=excluded.name""", list(enumerate(STORES, 1)))
        execute_values(c, """insert into raw.products values %s on conflict(id)
                           do update set name=excluded.name,category=excluded.category""",
                       [(i,p[0],p[1]) for i,p in enumerate(PRODUCTS,1)])
        execute_values(c, 'insert into incoming values %s', rows, page_size=4000)
        c.execute("""insert into raw.lines as l select * from incoming
            on conflict(id) do update set
            (receipt,sold_on,store_id,sku,qty,price,cost,revision)=
            (excluded.receipt,excluded.sold_on,excluded.store_id,excluded.sku,
             excluded.qty,excluded.price,excluded.cost,excluded.revision)
            where excluded.revision>l.revision""")
        return c.rowcount
