"""AWS RDS (PostgreSQL/MySQL) database handler"""
import pandas as pd
from typing import Dict, Any
from sqlalchemy import create_engine, text, inspect
import time
from .base_handler import BaseDatabaseHandler

class RDSHandler(BaseDatabaseHandler):
    def __init__(self):
        self.engine = None
        self.db_type = None
    
    def connect(self, db_type: str, host: str, port: int, database: str,
                user: str, password: str, **kwargs) -> bool:
        try:
            self.db_type = db_type.lower()
            
            if self.db_type == 'postgresql':
                conn_str = f"postgresql://{user}:{password}@{host}:{port}/{database}"
            elif self.db_type == 'mysql':
                conn_str = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
            else:
                raise ValueError(f"Unsupported RDS type: {db_type}")
            
            self.engine = create_engine(conn_str, pool_pre_ping=True)
            
            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except Exception as e:
            raise Exception(f"RDS connection failed: {str(e)}")
    
    def test_connection(self) -> Dict[str, Any]:
        try:
            start = time.time()
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            latency = int((time.time() - start) * 1000)
            return {'success': True, 'message': 'Connection successful', 'latency_ms': latency}
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    def get_schema(self) -> Dict[str, Any]:
        try:
            inspector = inspect(self.engine)
            schema_data = {}
            
            for table_name in inspector.get_table_names():
                if table_name.startswith(('pg_', 'information_schema', 'mysql', 'sys')):
                    continue
                
                columns = [{'name': col['name'], 'type': str(col['type']),
                           'nullable': col['nullable'], 'primary_key': col.get('primary_key', False)}
                          for col in inspector.get_columns(table_name)]
                
                foreign_keys = inspector.get_foreign_keys(table_name)
                schema_data[table_name] = {'columns': columns, 'foreign_keys': foreign_keys}
            
            return {'schema_data': schema_data, 'table_count': len(schema_data)}
        except Exception as e:
            raise Exception(f"Failed to get schema: {str(e)}")
    
    def execute_query(self, query: str) -> pd.DataFrame:
        try:
            with self.engine.connect() as conn:
                return pd.read_sql(query, conn)
        except Exception as e:
            raise Exception(f"Query execution failed: {str(e)}")
    
    def close(self):
        if self.engine:
            self.engine.dispose()
