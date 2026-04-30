import os
import random

from faker import Faker
from sentence_transformers import SentenceTransformer
from sqlalchemy import Column, Integer, Text, create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from common._konstants import *

from ._orm import Base, Document, OrderDocument

engine = create_engine(get_connection_string())

fake = Faker()

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


# ---------------------------------
# Insert Users
# ---------------------------------
def seed_users(n=100_000, batch_size=10_000):
    with engine.begin() as conn:
        for i in range(0, n, batch_size):
            users = [
                {
                    # Ensure uniqueness by adding counter
                    "username": f"{fake.user_name()}{i+j}",
                    "email": f"user{i+j}@example.com",
                    "password_hash": fake.sha256(),
                }
                for j in range(batch_size)
            ]
            conn.execute(
                text(
                    """
                    INSERT INTO auth.users (username, email, password_hash)
                    VALUES (:username, :email, :password_hash)
                    ON CONFLICT DO NOTHING
                """
                ),
                users,
            )
            print(f"Inserted up to {i+batch_size}/{n} users")


# ---------------------------------
# Insert Services
# ---------------------------------
def seed_services(n=50_000, batch_size=5_000):
    with engine.begin() as conn:
        user_ids = [
            row[0]
            for row in conn.execute(text("SELECT uuid FROM auth.users")).fetchall()
        ]
        for i in range(0, n, batch_size):
            services = [
                {
                    "provider_uuid": random.choice(user_ids),
                    "title": fake.sentence(nb_words=5),
                    "description": fake.text(),
                    "price": round(random.uniform(5, 500), 2),
                }
                for _ in range(batch_size)
            ]
            conn.execute(
                text(
                    """
                    INSERT INTO marketplace.services (provider_uuid, title, description, price)
                    VALUES (:provider_uuid, :title, :description, :price)
                """
                ),
                services,
            )
            print(f"Inserted {i+batch_size}/{n} services")


# ---------------------------------
# Insert Orders
# ---------------------------------
def seed_orders(n=200_000, batch_size=10_000):
    with engine.begin() as conn:
        user_uuids = [
            row[0]
            for row in conn.execute(text("SELECT uuid FROM auth.users")).fetchall()
        ]
        service_ids = [
            row[0]
            for row in conn.execute(
                text("SELECT id FROM marketplace.services")
            ).fetchall()
        ]

        for i in range(0, n, batch_size):
            orders = []
            for _ in range(batch_size):
                buyer = random.choice(user_uuids)
                seller = random.choice(user_uuids)
                while seller == buyer:  # avoid self-buy
                    seller = random.choice(user_uuids)
                service_id = random.choice(service_ids)
                price = round(random.uniform(5, 500), 2)
                orders.append(
                    {
                        "buyer_uuid": buyer,
                        "seller_uuid": seller,
                        "service_id": service_id,
                        "status": random.choice(["pending", "completed", "cancelled"]),
                        "total_price": price,
                    }
                )
            conn.execute(
                text(
                    """
                    INSERT INTO marketplace.orders (buyer_uuid, seller_uuid, service_id, status, total_price)
                    VALUES (:buyer_uuid, :seller_uuid, :service_id, :status, :total_price)
                """
                ),
                orders,
            )
            print(f"Inserted {i+batch_size}/{n} orders")


def seed_sample_vector_documents():
    Session = sessionmaker(bind=engine)
    session = Session()
    docs = [
        (
            "PostgreSQL Intro",
            "PostgreSQL is an advanced open-source relational database.",
        ),
        (
            "pgvector Guide",
            "pgvector allows storing and searching vector embeddings in Postgres.",
        ),
        ("Python & AI", "Python is widely used for machine learning and AI projects."),
        ("Databases in AI", "Databases like Postgres are now used for AI workloads."),
        ("Vector Search", "Vector search enables semantic similarity queries."),
    ]
    for title, content in docs:
        emb = model.encode(content).tolist()
        doc = Document(title=title, content=content, embedding=emb)
        session.add(doc)
        session.commit()
    session.commit()
    print("✅ Inserted documents with real embeddings")


def seed_order_documents():
    Session = sessionmaker(bind=engine)
    session = Session()
    rows = session.execute(
        text(
            """
            SELECT
                o.id AS order_id,
                'Order #' || o.id ||
                ' Buyer: ' || buyer.username || ' (email: ' || buyer.email || ')' ||
                ' Seller: ' || seller.username || ' (email: ' || seller.email || ')' ||
                ' Service: "' || s.title || '" - ' || COALESCE(s.description, '') ||
                ' Price: ' || s.price ||
                ' Status: ' || o.status ||
                ' Total: ' || o.total_price
                AS document_text
            FROM marketplace.orders o
            JOIN auth.users buyer ON o.buyer_uuid = buyer.uuid
            JOIN auth.users seller ON o.seller_uuid = seller.uuid
            JOIN marketplace.services s ON o.service_id = s.id
        """
        )
    ).fetchall()
    for row in rows:
        emb = model.encode(row.document_text).tolist()
        doc = OrderDocument(
            order_id=row.order_id, content=row.document_text, embedding=emb
        )
        session.add(doc)

    session.commit()


# ---------------------------------
# Run seeding
# ---------------------------------
if __name__ == "__main__":
    seed_users(1_000)
    seed_services(5_000)
    seed_orders(50_000)
    seed_sample_vector_documents()
    seed_order_documents()
