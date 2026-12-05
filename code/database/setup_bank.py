import random
from datetime import datetime, timedelta, timezone

import psycopg

DB_NAME = "bank"
SEED = 42
CUSTOMERS = 5_000_000
TRANSFERS = 300

CITIES = [
    "London", "Pune", "Berlin", "Toronto", "Sydney",
    "Lagos", "Mumbai", "Chicago", "Tokyo", "Lima",
]

SCHEMA = """
CREATE TABLE branches (
    id    integer NOT NULL,
    name  text NOT NULL,
    city  text NOT NULL
);

CREATE TABLE customers (
    id    integer NOT NULL,
    name  text NOT NULL
);

CREATE TABLE accounts (
    id           integer NOT NULL,
    customer_id  integer NOT NULL,
    branch_id    integer NOT NULL,
    account_type text NOT NULL,
    balance      numeric(12, 2) NOT NULL DEFAULT 0
);

CREATE TABLE transfers (
    id           integer NOT NULL,
    from_account integer NOT NULL,
    to_account   integer NOT NULL,
    amount       numeric(12, 2) NOT NULL,
    created_at   timestamptz NOT NULL DEFAULT now()
);

CREATE SEQUENCE branches_id_seq OWNED BY branches.id;
CREATE SEQUENCE customers_id_seq OWNED BY customers.id;
CREATE SEQUENCE accounts_id_seq OWNED BY accounts.id;
CREATE SEQUENCE transfers_id_seq OWNED BY transfers.id;

ALTER TABLE branches ALTER COLUMN id SET DEFAULT nextval('branches_id_seq');
ALTER TABLE customers ALTER COLUMN id SET DEFAULT nextval('customers_id_seq');
ALTER TABLE accounts ALTER COLUMN id SET DEFAULT nextval('accounts_id_seq');
ALTER TABLE transfers ALTER COLUMN id SET DEFAULT nextval('transfers_id_seq');
"""

CONSTRAINTS = """
ALTER TABLE branches ADD PRIMARY KEY (id);
ALTER TABLE customers ADD PRIMARY KEY (id);
ALTER TABLE accounts ADD PRIMARY KEY (id);
ALTER TABLE transfers ADD PRIMARY KEY (id);

ALTER TABLE accounts ADD CONSTRAINT accounts_customer_fk FOREIGN KEY (customer_id) REFERENCES customers (id);
ALTER TABLE accounts ADD CONSTRAINT accounts_branch_fk FOREIGN KEY (branch_id) REFERENCES branches (id);
ALTER TABLE accounts ADD CONSTRAINT accounts_type_check CHECK (account_type IN ('checking', 'savings'));
ALTER TABLE transfers ADD CONSTRAINT transfers_from_fk FOREIGN KEY (from_account) REFERENCES accounts (id);
ALTER TABLE transfers ADD CONSTRAINT transfers_to_fk FOREIGN KEY (to_account) REFERENCES accounts (id);
ALTER TABLE transfers ADD CONSTRAINT transfers_amount_check CHECK (amount > 0);
"""


def recreate_database():
    with psycopg.connect(dbname="postgres", autocommit=True) as conn:
        conn.execute(f"DROP DATABASE IF EXISTS {DB_NAME} WITH (FORCE)")
        conn.execute(f"CREATE DATABASE {DB_NAME}")
    print(f"recreated database {DB_NAME}")


def copy_rows(conn, table, columns, rows):
    with conn.cursor().copy(f"COPY {table} ({columns}) FROM STDIN") as copy:
        for row in rows:
            copy.write_row(row)


def build(conn):
    conn.execute(SCHEMA)
    rng = random.Random(SEED)
    branches = len(CITIES)

    copy_rows(conn, "branches", "name, city",
              ((f"{city} Branch", city) for city in CITIES))

    copy_rows(conn, "customers", "name",
              ((f"Customer {i}",) for i in range(1, CUSTOMERS + 1)))

    def accounts():
        for customer_id in range(1, CUSTOMERS + 1):
            branch = rng.randint(1, branches)
            yield (customer_id, branch, "checking", round(rng.uniform(100, 5000), 2))
            yield (customer_id, branch, "savings", round(rng.uniform(0, 10000), 2))

    copy_rows(conn, "accounts", "customer_id, branch_id, account_type, balance", accounts())

    now = datetime.now(timezone.utc)
    account_count = CUSTOMERS * 2

    def transfers():
        for _ in range(TRANSFERS):
            from_id, to_id = rng.sample(range(1, account_count + 1), 2)
            yield (
                from_id,
                to_id,
                round(rng.uniform(10, 500), 2),
                now - timedelta(days=rng.randint(0, 90), minutes=rng.randint(0, 1440)),
            )

    copy_rows(conn, "transfers", "from_account, to_account, amount, created_at", transfers())

    conn.execute(CONSTRAINTS)


def main():
    recreate_database()
    with psycopg.connect(dbname=DB_NAME) as conn:
        with conn.transaction():
            build(conn)
        conn.execute("ANALYZE")
        conn.commit()
        for table in ("branches", "customers", "accounts", "transfers"):
            count = conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            print(f"  {table}: {count} rows")
    print("done")


if __name__ == "__main__":
    main()
