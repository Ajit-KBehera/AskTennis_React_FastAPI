"""
Database factory for creating appropriate database configuration instances.
Provides a single source of truth for database type detection and configuration.
"""

from typing import Optional
import os
from app.core.constants import (AUTH_DB_NAME, AUTH_DB_USER, AUTH_DB_PASSWORD,
                       TENNIS_DB_NAME, TENNIS_DB_USER, TENNIS_DB_PASSWORD,
                       AUTH_DB_FILE_NAME, DEFAULT_AUTH_DB_PATH)

from .base import DatabaseConfig
from .sqlite_config import SQLiteConfig
from .duckdb_config import DuckDBConfig
from .cloud_sql_config import CloudSQLConfig


class DatabaseFactory:
    """
    Factory class for creating database configuration instances.
    Automatically detects database type from environment/secrets.
    """

    @staticmethod
    def _is_cloud_sql_mode() -> bool:
        """
        Determine whether GCP Cloud SQL should be used.

        Local dev (ENVIRONMENT=development, default) stays on local SQLite/DuckDB
        unless DB_TYPE=cloudsql is explicitly set.
        Production (ENVIRONMENT=production) uses Cloud SQL unless overridden by
        DB_TYPE=sqlite or DB_TYPE=duckdb.
        """
        environment = os.getenv("ENVIRONMENT", "development").strip().lower()
        db_type = os.getenv("DB_TYPE", "").strip().lower()

        if db_type == "cloudsql":
            return True
        if db_type in ("sqlite", "duckdb"):
            return False
        return environment == "production"

    @staticmethod
    def create_config(
        db_path: Optional[str] = None,
        force_sqlite: bool = False,
        force_cloud_sql: bool = False,
    ) -> DatabaseConfig:
        """
        Create a database configuration instance based on environment settings.

        - Local dev (ENVIRONMENT=development): uses local SQLite (or DuckDB).
        - GCP deployment (ENVIRONMENT=production or DB_TYPE=cloudsql): uses Cloud SQL
          and fails fast if Cloud SQL configuration is incomplete.
        """
        db_type = os.getenv("DB_TYPE", "").strip().lower()

        if force_sqlite:
            return SQLiteConfig(db_path)

        if db_type == "duckdb" or (db_path and db_path.startswith("duckdb://")):
            return DuckDBConfig(db_path)

        if force_cloud_sql or DatabaseFactory._is_cloud_sql_mode():
            config = CloudSQLConfig(
                db_name=TENNIS_DB_NAME,
                db_user=TENNIS_DB_USER,
                db_password=TENNIS_DB_PASSWORD,
            )
            if not config.validate():
                raise ValueError(
                    "Cloud SQL configuration is required in production/cloudsql mode. "
                    "Please set INSTANCE_CONNECTION_NAME, TENNIS_DB_USER, and TENNIS_DB_PASSWORD."
                )
            return config

        return SQLiteConfig(db_path)

    @staticmethod
    def create_auth_config(force_sqlite: bool = False) -> DatabaseConfig:
        """
        Create a database configuration specifically for authentication/identity.
        Uses Cloud SQL in production/cloudsql mode, otherwise local SQLite.
        """
        if not force_sqlite and DatabaseFactory._is_cloud_sql_mode():
            config = DatabaseFactory.create_cloud_sql_config(
                db_name=AUTH_DB_NAME,
                db_user=AUTH_DB_USER,
                db_password=AUTH_DB_PASSWORD,
            )
            if not config.validate():
                raise ValueError(
                    "Auth Cloud SQL configuration is required in production/cloudsql mode. "
                    "Please set INSTANCE_CONNECTION_NAME, AUTH_DB_USER, and AUTH_DB_PASSWORD."
                )
            return config

        auth_db_path = os.getenv("AUTH_DB_PATH", DEFAULT_AUTH_DB_PATH)
        return SQLiteConfig(auth_db_path)

    @staticmethod
    def create_sqlite_config(db_path: Optional[str] = None) -> SQLiteConfig:
        """
        Create a SQLite configuration instance.
        """
        return SQLiteConfig(db_path)

    @staticmethod
    def create_cloud_sql_config(
        instance_connection_name: Optional[str] = None,
        db_user: Optional[str] = None,
        db_password: Optional[str] = None,
        db_name: Optional[str] = None,
        db_engine: str = "postgresql",
    ) -> CloudSQLConfig:
        """
        Create a Cloud SQL configuration instance.
        """
        return CloudSQLConfig(
            instance_connection_name=instance_connection_name,
            db_user=db_user,
            db_password=db_password,
            db_name=db_name,
            db_engine=db_engine,
        )
