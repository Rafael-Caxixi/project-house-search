from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from backend.app.modules.properties.matching import build_match_key

revision = "0005_home_matching_and_clicks"
down_revision = "0004_persistent_favorites"
branch_labels = None
depends_on = None

TIMESTAMPS = (
    ("companies", "created_at"), ("company_memberships", "created_at"), ("favorites", "created_at"),
    ("properties", "created_at"), ("properties", "updated_at"), ("user_sessions", "created_at"),
    ("users", "created_at"),
)

def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS unaccent")
    op.add_column("properties", sa.Column("image_urls", postgresql.JSONB(), nullable=False, server_default="[]"))
    op.add_column("properties", sa.Column("condo_fee_brl", sa.Numeric(12, 2), nullable=True))
    op.add_column("properties", sa.Column("iptu_yearly_brl", sa.Numeric(12, 2), nullable=True))
    op.add_column("properties", sa.Column("match_key", sa.String(255), nullable=True))
    op.add_column("properties", sa.Column("keep_separate", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("properties", sa.Column("rejection_reason", sa.Text(), nullable=True))
    op.create_index("ix_properties_match_key", "properties", ["match_key"])
    op.create_table(
        "property_clicks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("property_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("properties.id", ondelete="SET NULL"), nullable=True),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    for column in ("property_id", "company_id", "created_at"):
        op.create_index(f"ix_property_clicks_{column}", "property_clicks", [column])
    # The models always declared these as required; the earlier migrations did not.
    for table, column in TIMESTAMPS:
        op.alter_column(table, column, nullable=False)

    connection = op.get_bind()
    rows = connection.execute(sa.text(
        "SELECT id, listing_type::text AS listing_type, property_type, postal_code, street_number, complement FROM properties"
    )).mappings().all()
    for row in rows:
        values = dict(row)
        property_id = values.pop("id")
        connection.execute(
            sa.text("UPDATE properties SET match_key = :key WHERE id = :id"),
            {"key": build_match_key(**values), "id": property_id},
        )

def downgrade() -> None:
    for table, column in TIMESTAMPS:
        op.alter_column(table, column, nullable=True)
    op.drop_table("property_clicks")
    op.drop_index("ix_properties_match_key", table_name="properties")
    for column in ("rejection_reason", "keep_separate", "match_key", "iptu_yearly_brl", "condo_fee_brl", "image_urls"):
        op.drop_column("properties", column)
    op.execute("DROP EXTENSION IF EXISTS unaccent")
