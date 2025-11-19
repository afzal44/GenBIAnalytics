"""Base database handler interface"""
from abc import ABC, abstractmethod
from typing import Dict, List, Any
import pandas as pd

class BaseDatabaseHandler(ABC):
    """Abstract base class for all database handlers"""
    
    @abstractmethod
    def connect(self, **kwargs) -> bool:
        """Establish database connection"""
        pass
    
    @abstractmethod
    def test_connection(self) -> Dict[str, Any]:
        """Test database connectivity"""
        pass
    
    @abstractmethod
    def get_schema(self) -> Dict[str, Any]:
        """Get database schema information"""
        pass
    
    @abstractmethod
    def execute_query(self, query: str) -> pd.DataFrame:
        """Execute query and return results"""
        pass
    
    @abstractmethod
    def close(self):
        """Close database connection"""
        pass
