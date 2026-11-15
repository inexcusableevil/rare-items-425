from contextlib import closing

from db.sqlite_store import SOURCE_DB, SQL_DIR, connect
from storage import load_catalog


def main():
    categories, users, items, requests = load_catalog()
    schema = (SQL_DIR / "schema.sql").read_text(encoding="utf-8")
    with closing(connect(read_only=False)) as connection:
        connection.executescript(schema)
        with connection:
            connection.executemany(
                """INSERT INTO categories (id, name) VALUES (?, ?)
                ON CONFLICT(id) DO UPDATE SET name = excluded.name""",
                [(category.id, category.name) for category in categories],
            )
            connection.executemany(
                """INSERT INTO users (id, name, email) VALUES (?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name, email = excluded.email""",
                [(user.id, user.name, user.email) for user in users],
            )
            connection.executemany(
                """INSERT INTO items
                    (id, title, description, price, category_id)
                VALUES (:id, :title, :description, :price, :category_id)
                ON CONFLICT(id) DO UPDATE SET title = excluded.title,
                    description = excluded.description, price = excluded.price,
                    category_id = excluded.category_id""",
                [item.to_record() for item in items],
            )
            connection.executemany(
                """INSERT INTO requests
                    (id, query, user_id, category_id, max_price, created_on,
                     status)
                VALUES (:id, :query, :user_id, :category_id, :max_price,
                        :created_on, :status)
                ON CONFLICT(id) DO UPDATE SET query = excluded.query,
                    user_id = excluded.user_id,
                    category_id = excluded.category_id,
                    max_price = excluded.max_price,
                    created_on = excluded.created_on, status = excluded.status
                """,
                [record.to_record() for record in requests],
            )
    print(
        f"{SOURCE_DB}: {len(categories)} категорий, "
        f"{len(users)} пользователей, "
        f"{len(items)} предметов, {len(requests)} запросов."
    )


if __name__ == "__main__":
    main()
