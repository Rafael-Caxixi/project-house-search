def test_upgrade_downgrade_upgrade_on_empty_database(alembic) -> None:
    for command in (("upgrade", "head"), ("downgrade", "base"), ("upgrade", "head")):
        result = alembic(*command)
        assert result.returncode == 0, result.stderr


def test_models_match_the_migrated_schema(alembic) -> None:
    assert alembic("upgrade", "head").returncode == 0
    result = alembic("check")
    assert result.returncode == 0, result.stdout + result.stderr
