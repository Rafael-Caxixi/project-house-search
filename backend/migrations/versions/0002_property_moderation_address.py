from alembic import op
import sqlalchemy as sa

revision = "0002_property_moderation_address"
down_revision = "0001_properties"
branch_labels = None
depends_on = None

def upgrade() -> None:
    moderation_status = sa.Enum("pending", "approved", "rejected", name="moderation_status")
    moderation_status.create(op.get_bind(), checkfirst=True)
    op.add_column(
        "properties",
        sa.Column("moderation_status", moderation_status, nullable=False, server_default="pending"),
    )
    op.add_column("properties", sa.Column("street_number", sa.String(20), nullable=True))
    op.add_column("properties", sa.Column("complement", sa.String(120), nullable=True))
    op.add_column("properties", sa.Column("postal_code", sa.String(9), nullable=True))
    op.create_index("ix_properties_moderation_status", "properties", ["moderation_status"])
    op.execute("UPDATE properties SET is_published = FALSE")

def downgrade() -> None:
    op.drop_index("ix_properties_moderation_status", table_name="properties")
    op.drop_column("properties", "postal_code")
    op.drop_column("properties", "complement")
    op.drop_column("properties", "street_number")
    op.drop_column("properties", "moderation_status")
    sa.Enum(name="moderation_status").drop(op.get_bind(), checkfirst=True)
