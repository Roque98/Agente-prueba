import logging
from typing import Optional
from sqlalchemy import create_engine, MetaData, text, inspect
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import QueuePool
from app.core.config import settings

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self._engine: Optional[Engine] = None
        self._metadata: Optional[MetaData] = None

    @property
    def engine(self) -> Engine:
        if self._engine is None:
            self._engine = self._create_engine()
        return self._engine

    def _create_engine(self) -> Engine:
        try:
            engine = create_engine(
                settings.sql_connection_string,
                poolclass=QueuePool,
                pool_size=5,
                max_overflow=10,
                pool_timeout=30,
                pool_recycle=3600,
                echo=settings.log_level.upper() == "DEBUG"
            )
            
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            
            logger.info("Database connection established successfully")
            return engine
            
        except Exception as e:
            logger.error(f"Failed to create database engine: {e}")
            raise

    def get_table_info(self) -> str:
        try:
            inspector = inspect(self.engine)
            tables = inspector.get_table_names()
            
            table_info = []
            for table_name in tables:
                columns = inspector.get_columns(table_name)
                column_info = []
                for col in columns:
                    column_info.append(f"  {col['name']} ({col['type']})")
                
                table_info.append(f"Table: {table_name}\n" + "\n".join(column_info))
            
            return "\n\n".join(table_info)
            
        except SQLAlchemyError as e:
            logger.error(f"Error getting table info: {e}")
            return "Error: Could not retrieve table information"

    def test_connection(self) -> bool:
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT 1 as test"))
                return result.fetchone()[0] == 1
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False

    def get_connection_string(self) -> str:
        return settings.sql_connection_string

    def close(self):
        if self._engine:
            self._engine.dispose()
            self._engine = None
            logger.info("Database connection closed")

db_manager = DatabaseManager()