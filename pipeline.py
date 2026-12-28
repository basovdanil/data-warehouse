"""A replayable demo. Use only against the dedicated Compose database."""
import subprocess
import csv
from pathlib import Path

import psycopg2

from load import ingest, orders


def snapshot(conn):
    with conn, conn.cursor() as c:
        c.execute('''select count(*), count(distinct receipt_id),
                     sum(revenue), sum(gross_profit) from analytics.fct_sales''')
        return tuple(map(int, c.fetchone()))


def run():
    rows = list(orders())
    correction = (*rows[0][:5], rows[0][5]+1, *rows[0][6:8], 2)
    conn = psycopg2.connect('')
    try:
        inserted = ingest(conn, rows)
        print('Accepted original lines:', inserted)
        subprocess.run(['dbt', 'build'], check=True)
        before = snapshot(conn)
        changed = ingest(conn, [correction])
        if ingest(conn, rows) or ingest(conn, [correction]):
            raise RuntimeError('Duplicate or stale version accepted')
        subprocess.run(['dbt', 'build'], check=True)
        after = snapshot(conn)
        rows[0] = correction
        expected = (len(rows), len({r[1] for r in rows}),
                    sum(r[5]*r[6] for r in rows), sum(r[5]*(r[6]-r[7]) for r in rows))
        if after != expected or after[2]-before[2] != changed*correction[6]:
            raise RuntimeError((before, after, expected))
        with conn, conn.cursor() as c:
            for name in ('mart_store_month', 'mart_category_month'):
                c.execute(f'select * from analytics.{name} order by 1,2')
                actual = [list(map(str, row)) for row in c.fetchall()]
                with (Path('samples')/(name+'.csv')).open(encoding='utf8') as f:
                    header, *sample = csv.reader(f)
                if header != [col.name for col in c.description] or sorted(actual) != sorted(sample):
                    raise RuntimeError(f'Unexpected mart content: {name}')
        print('Accepted revisions:', changed)
        print('Lines, receipts, revenue, gross profit:', after)
        print('PASS: replay, correction and independent reconciliation')
    finally:
        conn.close()


if __name__ == '__main__':
    run()

