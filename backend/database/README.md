# Database Handlers

Factory pattern for multi-database support.

## Files

- `base_handler.py` - Abstract interface
- `athena_handler.py` - AWS Athena
- `redshift_handler.py` - AWS Redshift  
- `rds_handler.py` - RDS PostgreSQL/MySQL
- `handler_factory.py` - Factory + ConnectionManager

## Quick Start

```python
from database import connection_manager

connection_manager.connect('tenant_123', 'athena', database='db', region='us-east-1')
handler = connection_manager.get_handler('tenant_123', 'athena')
df = handler.execute_query("SELECT * FROM table")
```

## Adding New Handler

1. Extend `BaseDatabaseHandler`
2. Implement: `connect()`, `test_connection()`, `get_schema()`, `execute_query()`, `close()`
3. Register in `DatabaseHandlerFactory._handlers`
