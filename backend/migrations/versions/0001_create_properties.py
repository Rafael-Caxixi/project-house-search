from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
revision = "0001_properties"
down_revision = None
branch_labels = None
depends_on = None
def upgrade() -> None:
    listing_type = sa.Enum("SALE", "RENT", name="listing_type")
    listing_type.create(op.get_bind(), checkfirst=True)
    op.create_table("properties",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("listing_type", listing_type, nullable=False),
        sa.Column("property_type", sa.String(40), nullable=False),
        sa.Column("price_brl", sa.Numeric(14,2), nullable=False),
        sa.Column("state", sa.String(2), nullable=False),
        sa.Column("city", sa.String(100), nullable=False),
        sa.Column("neighborhood", sa.String(100), nullable=False),
        sa.Column("street", sa.String(180)),
        sa.Column("bedrooms", sa.Integer(), nullable=False),
        sa.Column("bathrooms", sa.Integer(), nullable=False),
        sa.Column("parking_spaces", sa.Integer(), nullable=False),
        sa.Column("area_sqm", sa.Numeric(10,2)),
        sa.Column("original_listing_url", sa.String(2048), nullable=False),
        sa.Column("image_url", sa.String(2048)),
        sa.Column("is_published", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_properties_title", "properties", ["title"])
    op.create_index("ix_properties_state", "properties", ["state"])
    op.create_index("ix_properties_city", "properties", ["city"])
    op.create_index("ix_properties_neighborhood", "properties", ["neighborhood"])
    op.create_index("ix_properties_is_published", "properties", ["is_published"])
def downgrade() -> None:
    op.drop_table("properties")
    sa.Enum(name="listing_type").drop(op.get_bind(), checkfirst=True)
