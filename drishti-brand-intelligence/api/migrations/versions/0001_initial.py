"""Initial schema: tenants, users, auth codes, brand graph, audit log, source registry, RLS.

Revision ID: 0001
"""
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

TENANT_TABLES = ["brand", "brand_entity", "competitor_link", "audit_log"]
TENANT_DEFAULT = "DEFAULT current_setting('app.tenant_id')::uuid"

SOURCES = [
    # key, domain, method, legal basis, rate/min, enabled
    ("catalogue", "internal", "internal", "Drishti's own curated catalogue of brands; no external collection.", None, True),
    ("ga4", "analyticsdata.googleapis.com", "api", "Official Google Analytics Data API, customer OAuth consent.", 600, False),
    ("shopify", "shopify.com", "api", "Official Shopify Admin API and webhooks, merchant app install.", 120, False),
    ("amazon_sp_api", "sellingpartnerapi-eu.amazon.com", "api", "Official Amazon Selling Partner API, seller authorisation.", 60, False),
    ("flipkart_seller", "api.flipkart.net", "api", "Official Flipkart Marketplace Seller API, seller authorisation.", 60, False),
    ("whatsapp_business", "graph.facebook.com", "api", "WhatsApp Business Platform, user opt-in required.", 600, False),
    ("serp_licensed", "tbd", "licensed", "Licensed SERP data provider under commercial contract (Phase 2).", None, False),
]


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
    op.execute(
        """
        CREATE TABLE tenant (
          id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
          name varchar(200) NOT NULL,
          plan varchar(30) NOT NULL DEFAULT 'trial',
          created_at timestamptz NOT NULL DEFAULT now()
        );
        CREATE TABLE app_user (
          id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
          email varchar(320) NOT NULL UNIQUE,
          name varchar(200),
          google_sub varchar(64) UNIQUE,
          created_at timestamptz NOT NULL DEFAULT now(),
          last_login_at timestamptz
        );
        CREATE TABLE membership (
          id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
          tenant_id uuid NOT NULL REFERENCES tenant(id) ON DELETE CASCADE,
          user_id uuid NOT NULL REFERENCES app_user(id) ON DELETE CASCADE,
          role varchar(20) NOT NULL DEFAULT 'owner',
          created_at timestamptz NOT NULL DEFAULT now(),
          UNIQUE (tenant_id, user_id)
        );
        CREATE INDEX ix_membership_user_id ON membership(user_id);
        CREATE TABLE login_code (
          id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
          email varchar(320) NOT NULL,
          code_hash varchar(64) NOT NULL,
          expires_at timestamptz NOT NULL,
          attempts integer NOT NULL DEFAULT 0,
          consumed_at timestamptz,
          created_at timestamptz NOT NULL DEFAULT now()
        );
        CREATE INDEX ix_login_code_email ON login_code(email);
        CREATE TABLE source_registry (
          id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
          key varchar(60) NOT NULL UNIQUE,
          domain varchar(200) NOT NULL,
          method varchar(20) NOT NULL CHECK (method IN ('api','licensed','crawl','internal')),
          legal_basis varchar(400) NOT NULL,
          rate_limit_per_min integer,
          enabled boolean NOT NULL DEFAULT false
        );
        """
    )
    op.execute(
        f"""
        CREATE TABLE brand (
          id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
          tenant_id uuid NOT NULL {TENANT_DEFAULT} REFERENCES tenant(id) ON DELETE CASCADE,
          name varchar(200) NOT NULL,
          slug varchar(120) NOT NULL,
          category varchar(40) NOT NULL,
          price_low double precision,
          price_high double precision,
          created_by uuid REFERENCES app_user(id),
          created_at timestamptz NOT NULL DEFAULT now(),
          UNIQUE (tenant_id, slug)
        );
        CREATE TABLE brand_entity (
          id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
          tenant_id uuid NOT NULL {TENANT_DEFAULT} REFERENCES tenant(id) ON DELETE CASCADE,
          brand_id uuid NOT NULL REFERENCES brand(id) ON DELETE CASCADE,
          type varchar(30) NOT NULL,
          ref varchar(500) NOT NULL,
          verified boolean NOT NULL DEFAULT false,
          source varchar(60) NOT NULL
        );
        CREATE TABLE competitor_link (
          id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
          tenant_id uuid NOT NULL {TENANT_DEFAULT} REFERENCES tenant(id) ON DELETE CASCADE,
          brand_id uuid NOT NULL REFERENCES brand(id) ON DELETE CASCADE,
          name varchar(200) NOT NULL,
          typical_price double precision,
          strength double precision NOT NULL,
          reasons jsonb NOT NULL DEFAULT '[]',
          source varchar(60) NOT NULL
        );
        CREATE TABLE audit_log (
          id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
          tenant_id uuid NOT NULL {TENANT_DEFAULT} REFERENCES tenant(id) ON DELETE CASCADE,
          user_id uuid,
          action varchar(60) NOT NULL,
          detail jsonb NOT NULL DEFAULT '{{}}',
          at timestamptz NOT NULL DEFAULT now()
        );
        """
    )
    for t in TENANT_TABLES:
        op.execute(f"CREATE INDEX ix_{t}_tenant_id ON {t}(tenant_id)")
    op.execute("CREATE INDEX ix_brand_entity_brand_id ON brand_entity(brand_id)")
    op.execute("CREATE INDEX ix_competitor_link_brand_id ON competitor_link(brand_id)")

    # Role the application switches to per transaction. NOLOGIN: no password lives in code.
    op.execute(
        "DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'drishti_app') "
        "THEN CREATE ROLE drishti_app NOLOGIN; END IF; END $$"
    )
    op.execute("GRANT USAGE ON SCHEMA public TO drishti_app")
    for t in TENANT_TABLES:
        op.execute(f"GRANT SELECT, INSERT, UPDATE, DELETE ON {t} TO drishti_app")
        op.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {t} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY tenant_isolation ON {t} "
            "USING (tenant_id = nullif(current_setting('app.tenant_id', true), '')::uuid) "
            "WITH CHECK (tenant_id = nullif(current_setting('app.tenant_id', true), '')::uuid)"
        )
    # Read-only reference data for the app role.
    op.execute("GRANT SELECT ON tenant, source_registry TO drishti_app")
    # FK checks from tenant tables to app_user need REFERENCES/SELECT on the referenced key.
    op.execute("GRANT SELECT (id) ON app_user TO drishti_app")

    for key, domain, method, basis, rate, enabled in SOURCES:
        op.execute(
            "INSERT INTO source_registry (key, domain, method, legal_basis, rate_limit_per_min, enabled) "
            f"VALUES ('{key}', '{domain}', '{method}', '{basis.replace(chr(39), chr(39) * 2)}', "
            f"{'NULL' if rate is None else rate}, {str(enabled).lower()})"
        )


def downgrade() -> None:
    for t in reversed(["login_code", "membership", "audit_log", "competitor_link", "brand_entity", "brand",
                       "source_registry", "app_user", "tenant"]):
        op.execute(f"DROP TABLE IF EXISTS {t} CASCADE")
    op.execute("REVOKE ALL ON SCHEMA public FROM drishti_app")
