"""Database handler factory"""
from typing import Dict, Any
from .base_handler import BaseDatabaseHandler
from .athena_handler import AthenaHandler
from .redshift_handler import RedshiftHandler
from .rds_handler import RDSHandler

class DatabaseHandlerFactory:
    """Factory to create appropriate database handler"""
    
    _handlers = {
        'athena': AthenaHandler,
        'redshift': RedshiftHandler,
        'postgresql': RDSHandler,
        'mysql': RDSHandler,
        'rds': RDSHandler
    }
    
    @classmethod
    def create_handler(cls, db_type: str) -> BaseDatabaseHandler:
        """Create handler instance for database type"""
        db_type = db_type.lower()
        
        if db_type not in cls._handlers:
            raise ValueError(f"Unsupported database type: {db_type}")
        
        return cls._handlers[db_type]()
    
    @classmethod
    def get_supported_types(cls) -> list:
        """Get list of supported database types"""
        return list(cls._handlers.keys())

# Global connection manager
class ConnectionManager:
    """Manages database connections for multi-tenant system"""
    
    def __init__(self):
        self.connections: Dict[str, BaseDatabaseHandler] = {}
    
    def connect(self, tenant_id: str, db_type: str, **config) -> bool:
        """Establish connection for tenant"""
        try:
            handler = DatabaseHandlerFactory.create_handler(db_type)
            handler.connect(**config)
            
            connection_key = f"{tenant_id}_{db_type}"
            self.connections[connection_key] = handler
            return True
        except Exception as e:
            raise Exception(f"Connection failed: {str(e)}")
    
    def get_handler(self, tenant_id: str, db_type: str) -> BaseDatabaseHandler:
        """Get handler for tenant"""
        connection_key = f"{tenant_id}_{db_type}"
        
        if connection_key not in self.connections:
            raise Exception(f"No connection found for {tenant_id}")
        
        return self.connections[connection_key]
    
    def close(self, tenant_id: str, db_type: str):
        """Close connection for tenant"""
        connection_key = f"{tenant_id}_{db_type}"
        
        if connection_key in self.connections:
            self.connections[connection_key].close()
            del self.connections[connection_key]
    
    def close_all(self):
        """Close all connections"""
        for handler in self.connections.values():
            handler.close()
        self.connections.clear()

# Global instance
connection_manager = ConnectionManager()
