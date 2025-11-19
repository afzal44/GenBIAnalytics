# Database Handler System

## Supported Databases

| Database | Handler | Status |
|----------|---------|--------|
| AWS Athena | `AthenaHandler` | ✅ Ready |
| AWS Redshift | `RedshiftHandler` | ✅ Ready |
| RDS PostgreSQL | `RDSHandler` | ✅ Ready |
| RDS MySQL | `RDSHandler` | ✅ Ready |

## Architecture

```
ConnectionManager → DatabaseHandlerFactory → BaseDatabaseHandler
                                                ↓
                                    ├── AthenaHandler
                                    ├── RedshiftHandler
                                    └── RDSHandler
```

## Usage

```python
from database import connection_manager

# Connect
connection_manager.connect(
    tenant_id='tenant_123',
    db_type='athena',
    database='qloudx_analytics',
    region='us-east-1'
)

# Query
handler = connection_manager.get_handler('tenant_123', 'athena')
df = handler.execute_query("SELECT * FROM customers")
schema = handler.get_schema()
```

## Connection Parameters

**Athena:**
```python
{'database': 'db_name', 'region': 'us-east-1', 's3_output': 's3://bucket/', 'workgroup': 'primary'}
```

**Redshift:**
```python
{'host': 'cluster.redshift.amazonaws.com', 'port': 5439, 'database': 'db', 'user': 'admin', 'password': 'pass'}
```

**RDS:**
```python
{'db_type': 'postgresql', 'host': 'instance.rds.amazonaws.com', 'port': 5432, 'database': 'db', 'user': 'admin', 'password': 'pass'}
```

## API Endpoints

**POST /database/connect**
```json
{"db_type": "athena", "database": "qloudx_analytics", "region": "us-east-1"}
```

**POST /database/test**
```json
{"db_type": "redshift", "host": "cluster.redshift.amazonaws.com", "port": 5439, "database": "analytics", "user": "admin", "password": "pass"}
```

**GET /database/schema**
```
?tenant_id=tenant_123&db_type=athena
```

## Multi-Tenant

Each tenant gets isolated connections:
```python
connection_manager.connect('tenant_1', 'athena', ...)
connection_manager.connect('tenant_2', 'redshift', ...)
```
