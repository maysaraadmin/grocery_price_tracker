"""
PostgreSQL database connection manager.
"""

import asyncio
import psycopg2
import psycopg2.extras
from contextlib import asynccontextmanager
from typing import Optional, Dict, Any, List
from pathlib import Path
import threading
import json

try:
    from core.interfaces import DatabaseInterface
    from core.exceptions import DatabaseError
except ImportError:
    # Fallback for direct execution
    DatabaseInterface = object
    DatabaseError = Exception

class PostgreSQLConnection(DatabaseInterface):
    """PostgreSQL database connection manager."""
    
    def __init__(self, 
                 host: str = "localhost",
                 port: int = 5432,
                 database: str = "grocery_price_tracker",
                 user: str = "postgres",
                 password: str = "postgres",
                 **kwargs):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.kwargs = kwargs
        self._connection = None
        self._lock = threading.Lock()
        
        # Connection string
        self.connection_string = (
            f"postgresql://{user}:{password}@{host}:{port}/{database}"
        )
    
    async def connect(self) -> bool:
        """Connect to PostgreSQL database."""
        try:
            # PostgreSQL doesn't support async directly, so we run in thread pool
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._connect_sync)
            return True
        except Exception as e:
            raise DatabaseError(f"Failed to connect to PostgreSQL: {str(e)}")
    
    def _connect_sync(self) -> None:
        """Synchronous connection setup."""
        with self._lock:
            if self._connection is None:
                self._connection = psycopg2.connect(
                    host=self.host,
                    port=self.port,
                    database=self.database,
                    user=self.user,
                    password=self.password,
                    **self.kwargs
                )
                self._connection.autocommit = False
                self._connection.cursor_factory = psycopg2.extras.RealDictCursor
    
    async def disconnect(self) -> bool:
        """Disconnect from database."""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._disconnect_sync)
            return True
        except Exception as e:
            raise DatabaseError(f"Failed to disconnect from PostgreSQL: {str(e)}")
    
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
            # Handle special data types
            processed_data = self._process_data_for_insert(data)
            
            columns = ', '.join(processed_data.keys())
            placeholders = ', '.join(['%s'] * len(processed_data))
            query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders}) RETURNING id"
            
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None, self._insert_sync, query, list(processed_data.values())
            )
            
            return result is not None
        except Exception as e:
            raise DatabaseError(f"Insert failed: {str(e)}", table=table)
    
    def _insert_sync(self, query: str, values: List[Any]) -> Any:
        """Synchronous insert execution."""
        with self._lock:
            if not self._connection:
                self._connect_sync()
            
            cursor = self._connection.cursor()
            try:
                cursor.execute(query, values)
                self._connection.commit()
                
                # Return the ID if available
                if cursor.description:
                    result = cursor.fetchone()
                    return result['id'] if result else None
                
                return None
            finally:
                cursor.close()
    
    async def update(self, table: str, data: Dict[str, Any], where: Dict[str, Any]) -> bool:
        """Update data in table."""
        try:
            # Handle special data types
            processed_data = self._process_data_for_insert(data)
            processed_where = self._process_data_for_insert(where)
            
            set_clause = ', '.join([f"{key} = %s" for key in processed_data.keys()])
            where_clause = ' AND '.join([f"{key} = %s" for key in processed_where.keys()])
            
            query = f"UPDATE {table} SET {set_clause} WHERE {where_clause}"
            
            # Merge data and where params
            params = list(processed_data.values()) + list(processed_where.values())
            
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._execute_update_sync, query, params)
            
            return True
        except Exception as e:
            raise DatabaseError(f"Update failed: {str(e)}", table=table)
    
    def _execute_update_sync(self, query: str, params: List[Any]) -> None:
        """Synchronous update execution."""
        with self._lock:
            if not self._connection:
                self._connect_sync()
            
            cursor = self._connection.cursor()
            try:
                cursor.execute(query, params)
                self._connection.commit()
            finally:
                cursor.close()
    
    async def delete(self, table: str, where: Dict[str, Any]) -> bool:
        """Delete data from table."""
        try:
            processed_where = self._process_data_for_insert(where)
            where_clause = ' AND '.join([f"{key} = %s" for key in processed_where.keys()])
            query = f"DELETE FROM {table} WHERE {where_clause}"
            
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None, self._execute_delete_sync, query, list(processed_where.values())
            )
            
            return True
        except Exception as e:
            raise DatabaseError(f"Delete failed: {str(e)}", table=table)
    
    def _execute_delete_sync(self, query: str, params: List[Any]) -> None:
        """Synchronous delete execution."""
        with self._lock:
            if not self._connection:
                self._connect_sync()
            
            cursor = self._connection.cursor()
            try:
                cursor.execute(query, params)
                self._connection.commit()
            finally:
                cursor.close()
    
    def _process_data_for_insert(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process data for PostgreSQL insertion."""
        processed = {}
        
        for key, value in data.items():
            if isinstance(value, (list, dict)):
                # Convert lists and dicts to JSON for PostgreSQL
                processed[key] = json.dumps(value)
            elif isinstance(value, bool):
                # Convert boolean to proper format
                processed[key] = value
            elif value is None:
                processed[key] = None
            else:
                processed[key] = value
        
        return processed
    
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
        try:
            result = await self.execute_query("SELECT version() as version, current_database() as database")
            version_info = result[0] if result else {}
            
            return {
                'host': self.host,
                'port': self.port,
                'database': self.database,
                'user': self.user,
                'is_connected': self._connection is not None,
                'version': version_info.get('version'),
                'current_database': version_info.get('database')
            }
        except Exception as e:
            return {
                'host': self.host,
                'port': self.port,
                'database': self.database,
                'user': self.user,
                'is_connected': False,
                'error': str(e)
            }
    
    async def vacuum(self) -> bool:
        """Vacuum the database to optimize storage."""
        try:
            await self.execute_query("VACUUM ANALYZE")
            return True
        except Exception as e:
            raise DatabaseError(f"Vacuum failed: {str(e)}")
    
    async def backup(self, backup_path: str) -> bool:
        """Create database backup."""
        try:
            import subprocess
            
            # Use pg_dump for backup
            cmd = [
                'pg_dump',
                f'--host={self.host}',
                f'--port={self.port}',
                f'--username={self.user}',
                f'--dbname={self.database}',
                f'--file={backup_path}',
                '--verbose',
                '--no-password'
            ]
            
            # Set password environment variable
            import os
            env = os.environ.copy()
            env['PGPASSWORD'] = self.password
            
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None, lambda: subprocess.run(cmd, env=env, check=True)
            )
            
            return True
        except Exception as e:
            raise DatabaseError(f"Backup failed: {str(e)}")
    
    async def get_table_stats(self) -> Dict[str, Any]:
        """Get table statistics."""
        try:
            query = """
            SELECT 
                schemaname,
                tablename,
                n_tup_ins as inserts,
                n_tup_upd as updates,
                n_tup_del as deletes,
                n_live_tup as live_tuples,
                n_dead_tup as dead_tuples,
                last_vacuum,
                last_autovacuum
            FROM pg_stat_user_tables
            ORDER BY schemaname, tablename;
            """
            
            result = await self.execute_query(query)
            return {row['tablename']: dict(row) for row in result}
        except Exception as e:
            raise DatabaseError(f"Failed to get table stats: {str(e)}")
    
    async def get_database_size(self) -> Dict[str, Any]:
        """Get database size information."""
        try:
            query = """
            SELECT 
                pg_database_size(current_database()) as total_size,
                pg_size_pretty(pg_database_size(current_database())) as pretty_size;
            """
            
            result = await self.execute_query(query)
            if result:
                size_info = result[0]
                return {
                    'total_size_bytes': size_info['total_size'],
                    'pretty_size': size_info['pretty_size']
                }
            return {}
        except Exception as e:
            raise DatabaseError(f"Failed to get database size: {str(e)}")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self._connection:
            self._connection.close()
            self._connection = None
