from alembic import op
import sqlalchemy as sa

revision = "0006_favorites_by_home"
down_revision = "0005_home_matching_and_clicks"
branch_labels = None
depends_on = None

FOREIGN_KEY = "favorites_property_id_fkey"

def upgrade() -> None:
    op.add_column("favorites", sa.Column("home_key", sa.String(255), nullable=True))
    op.add_column("favorites", sa.Column("title", sa.String(160), nullable=True))
    op.execute("""
        UPDATE favorites SET title = p.title, home_key = COALESCE(p.match_key, p.id::text)
        FROM properties p WHERE p.id = favorites.property_id
    """)
    # Two saved offers of one home become one favorite: the oldest stays.
    op.execute("""
        DELETE FROM favorites newer USING favorites older
        WHERE newer.user_id = older.user_id AND newer.home_key = older.home_key
          AND (newer.created_at, newer.id) > (older.created_at, older.id)
    """)
    op.alter_column("favorites", "home_key", nullable=False)
    op.alter_column("favorites", "title", nullable=False)
    op.create_unique_constraint("uq_favorite_user_home", "favorites", ["user_id", "home_key"])
    # A deleted listing stays in the person's list as unavailable.
    op.alter_column("favorites", "property_id", nullable=True)
    op.drop_constraint(FOREIGN_KEY, "favorites", type_="foreignkey")
    op.create_foreign_key(FOREIGN_KEY, "favorites", "properties", ["property_id"], ["id"], ondelete="SET NULL")

def downgrade() -> None:
    op.execute("DELETE FROM favorites WHERE property_id IS NULL")
    op.drop_constraint(FOREIGN_KEY, "favorites", type_="foreignkey")
    op.create_foreign_key(FOREIGN_KEY, "favorites", "properties", ["property_id"], ["id"], ondelete="CASCADE")
    op.alter_column("favorites", "property_id", nullable=False)
    op.drop_constraint("uq_favorite_user_home", "favorites", type_="unique")
    op.drop_column("favorites", "title")
    op.drop_column("favorites", "home_key")
