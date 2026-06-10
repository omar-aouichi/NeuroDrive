from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


settings = get_settings()
engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)



def repair_orphan_table_types() -> None:
    """Drop orphan PostgreSQL table composite types left by interrupted DDL.

    PostgreSQL creates a composite type for every table. If a container or DDL
    run is interrupted, the type can remain while the table is absent. Then
    CREATE TABLE fails with pg_type_typname_nsp_index for names like "users".
    This repair only touches metadata table names where the table relation does
    not exist, and only on PostgreSQL.
    """
    if engine.dialect.name != "postgresql":
        return

    table_names = sorted(Base.metadata.tables.keys())
    with engine.begin() as connection:
        for table_name in table_names:
            orphan_exists = connection.execute(
                text(
                    """
                    SELECT 1
                    FROM pg_type t
                    JOIN pg_namespace n ON n.oid = t.typnamespace
                    WHERE n.nspname = 'public'
                      AND t.typname = :table_name
                      AND NOT EXISTS (
                          SELECT 1
                          FROM pg_class c
                          JOIN pg_namespace cn ON cn.oid = c.relnamespace
                          WHERE cn.nspname = 'public'
                            AND c.relname = :table_name
                            AND c.relkind IN ('r', 'p')
                      )
                    LIMIT 1
                    """
                ),
                {"table_name": table_name},
            ).first()
            if orphan_exists:
                safe_name = table_name.replace('"', '""')
                connection.execute(text(f'DROP TYPE IF EXISTS public."{safe_name}" CASCADE'))


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
