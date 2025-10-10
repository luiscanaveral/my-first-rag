from pgvector.sqlalchemy import Vector
from sqlalchemy import Column, Integer, Text, create_engine
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Document(Base):
    __tablename__ = "documents"
    __table_args__ = {"schema": "vector_poc"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(384))  # MiniLM embeddings are 384 dimensions


class OrderDocument(Base):
    __tablename__ = "order_documents"
    __table_args__ = {"schema": "vector_poc"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer)
    content = Column(Text)
    embedding = Column(Vector(384))  # MiniLM-L6-v2 has 384 dimensions
