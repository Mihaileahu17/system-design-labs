from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine

from app.core.config import DATABASE_URL
from app.db import Base

if context.config.config_file_name:
    fileConfig(context.config.config_file_name)


def run_offline() -> None:
    context.configure(url=DATABASE_URL, target_metadata=Base.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_online() -> None:
    with create_engine(DATABASE_URL).connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_offline()
else:
    run_online()
