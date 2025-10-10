-- ========================
-- Schemas
-- ========================
CREATE SCHEMA IF NOT EXISTS auth;
CREATE SCHEMA IF NOT EXISTS marketplace;
CREATE SCHEMA IF NOT EXISTS vector_poc;

-- Enable pgvector
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE vector_poc.documents (
    id BIGSERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    embedding VECTOR(384) -- 384 dimensions from MiniLM model
);



CREATE TABLE auth.users (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    uuid UUID DEFAULT gen_random_uuid() UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT now()
);


CREATE TABLE auth.roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE auth.user_roles (
    user_id BIGINT NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    role_id INT NOT NULL REFERENCES auth.roles(id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, role_id)
);

CREATE TABLE marketplace.services (
    id BIGSERIAL PRIMARY KEY,
    provider_uuid UUID NOT NULL REFERENCES auth.users(uuid),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    price NUMERIC(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT now()
);

CREATE TABLE marketplace.orders (
    id BIGSERIAL PRIMARY KEY,
    buyer_uuid UUID NOT NULL REFERENCES auth.users(uuid),
    seller_uuid UUID NOT NULL REFERENCES auth.users(uuid),
    service_id BIGINT NOT NULL REFERENCES marketplace.services(id),
    status VARCHAR(20) DEFAULT 'pending',
    total_price NUMERIC(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT now()
);


CREATE INDEX idx_orders_buyer_uuid ON marketplace.orders(buyer_uuid);
CREATE INDEX idx_orders_seller_uuid ON marketplace.orders(seller_uuid);
CREATE INDEX idx_services_provider_uuid ON marketplace.services(provider_uuid);



CREATE TABLE vector_poc.order_documents (
    id BIGSERIAL PRIMARY KEY,
    order_id BIGINT NOT NULL REFERENCES marketplace.orders(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    embedding VECTOR(384) -- dimension must match your embedding model (MiniLM-L6-v2 = 384)
);
CREATE INDEX ON vector_poc.order_documents USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);