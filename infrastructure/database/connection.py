"""
Database connection management.
"""

import sqlite3
import asyncio
from contextlib import asynccontextmanager
from typing import Optional, Dict, Any, List
from pathlib import Path
import threading

try:
    from core.interfaces import DatabaseInterface
    from core.exceptions import DatabaseError
except ImportError:
    # Fallback for direct execution
    DatabaseInterface = object
    DatabaseError = Exception

class DatabaseConnection(DatabaseInterface):
    """SQLite database connection manager."""
    
    def __init__(self, db_path: str = "data/prices.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._connection = None
        self._lock = threading.Lock()
    
    async def connect(self) -> bool:
        """Connect to database."""
        try:
            # SQLite doesn't support async directly, so we run in thread pool
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._connect_sync)
            return True
        except Exception as e:
            raise DatabaseError(f"Failed to connect to database: {str(e)}")
    
    def _connect_sync(self) -> None:
        """Synchronous connection setup."""
        with self._lock:
            if self._connection is None:
                self._connection = sqlite3.connect(
                    self.db_path,
                    check_same_thread=False,
                    timeout=30.0
                )
                self._connection.row_factory = sqlite3.Row
                self._create_tables()
    
    async def disconnect(self) -> bool:
        """Disconnect from database."""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._disconnect_sync)
            return True
        except Exception as e:
            raise DatabaseError(f"Failed to disconnect from database: {str(e)}")
    
    def _disconnect_sync(self) -> None:
        """Synchronous disconnection."""
        with self._lock:
            if self._connection:
                self._connection.close()
                self._connection = None
    
    async def execute_query(self, query: str, params: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Execute a database query."""
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None, self._execute_query_sync, query, params or {}
            )
            return result
        except Exception as e:
            raise DatabaseError(f"Query execution failed: {str(e)}", query=query)
    
    def _execute_query_sync(self, query: str, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Synchronous query execution."""
        with self._lock:
            if not self._connection:
                self._connect_sync()
            
            cursor = self._connection.cursor()
            try:
                cursor.execute(query, params)
                self._connection.commit()
                
                if query.strip().upper().startswith('SELECT'):
                    rows = cursor.fetchall()
                    return [dict(row) for row in rows]
                
                return []
            finally:
                cursor.close()
    
    async def insert(self, table: str, data: Dict[str, Any]) -> bool:
        """Insert data into table."""
        try:
            columns = ', '.join(data.keys())
            placeholders = ', '.join([':' + key for key in data.keys()])
            query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
            
            await self.execute_query(query, data)
            return True
        except Exception as e:
            raise DatabaseError(f"Insert failed: {str(e)}", table=table)
    
    async def update(self, table: str, data: Dict[str, Any], where: Dict[str, Any]) -> bool:
        """Update data in table."""
        try:
            set_clause = ', '.join([f"{key} = :{key}" for key in data.keys()])
            where_clause = ' AND '.join([f"{key} = :where_{key}" for key in where.keys()])
            
            query = f"UPDATE {table} SET {set_clause} WHERE {where_clause}"
            
            # Merge data and where params
            params = data.copy()
            for key, value in where.items():
                params[f"where_{key}"] = value
            
            await self.execute_query(query, params)
            return True
        except Exception as e:
            raise DatabaseError(f"Update failed: {str(e)}", table=table)
    
    async def delete(self, table: str, where: Dict[str, Any]) -> bool:
        """Delete data from table."""
        try:
            where_clause = ' AND '.join([f"{key} = :{key}" for key in where.keys()])
            query = f"DELETE FROM {table} WHERE {where_clause}"
            
            await self.execute_query(query, where)
            return True
        except Exception as e:
            raise DatabaseError(f"Delete failed: {str(e)}", table=table)
    
    def _create_tables(self) -> None:
        """Create database tables."""
        tables = [
            """
            CREATE TABLE IF NOT EXISTS products (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT,
                brand TEXT,
                unit TEXT,
                barcode TEXT,
                image_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                tags TEXT,
                metadata TEXT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS stores (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                url TEXT NOT NULL,
                location TEXT,
                phone TEXT,
                rating REAL,
                latitude REAL,
                longitude REAL,
                features TEXT,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                store_id TEXT NOT NULL,
                product_id TEXT NOT NULL,
                price REAL NOT NULL,
                currency TEXT DEFAULT 'AED',
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                url TEXT,
                availability TEXT,
                metadata TEXT,
                FOREIGN KEY (store_id) REFERENCES stores (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_prices_store_product ON prices (store_id, product_id)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_prices_timestamp ON prices (timestamp)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_products_category ON products (category)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_products_name ON products (name)
            """
        ]
        
        for table_sql in tables:
            try:
                self._connection.execute(table_sql)
            except sqlite3.Error as e:
                raise DatabaseError(f"Failed to create table: {str(e)}")
        
        self._connection.commit()
    
    @asynccontextmanager
    async def transaction(self):
        """Database transaction context manager."""
        try:
            await self.execute_query("BEGIN TRANSACTION")
            yield self
            await self.execute_query("COMMIT")
        except Exception:
            await self.execute_query("ROLLBACK")
            raise
    
    async def get_connection_info(self) -> Dict[str, Any]:
        """Get database connection information."""
        return {
            'db_path': str(self.db_path),
            'is_connected': self._connection is not None,
            'file_exists': self.db_path.exists(),
            'file_size': self.db_path.stat().st_size if self.db_path.exists() else 0
        }
    
    async def vacuum(self) -> bool:
        """Vacuum the database to optimize storage."""
        try:
            await self.execute_query("VACUUM")
            return True
        except Exception as e:
            raise DatabaseError(f"Vacuum failed: {str(e)}")
    
    async def backup(self, backup_path: str) -> bool:
        """Create database backup."""
        try:
            backup_db = DatabaseConnection(backup_path)
            await backup_db.connect()
            
            # Copy data
            tables = ['products', 'stores', 'prices']
            for table in tables:
                data = await self.execute_query(f"SELECT * FROM {table}")
                for row in data:
                    await backup_db.insert(table, dict(row))
            
            await backup_db.disconnect()
            return True
        except Exception as e:
            raise DatabaseError(f"Backup failed: {str(e)}")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self._connection:
            self._connection.close()
            self._connection = None
