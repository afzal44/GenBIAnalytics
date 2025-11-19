# QloudX Analytics API Endpoints

## Base URL
```
https://api.qloudx.com/{environment}
```

## Authentication
Most endpoints require Cognito JWT token in Authorization header:
```
Authorization: Bearer <jwt_token>
```

---

## Authentication Endpoints

### POST /auth/login
Authenticate user with Cognito and get JWT tokens

**Request:**
```json
{
  "username": "user@example.com",
  "password": "SecurePassword123!"
}
```

**Response:**
```json
{
  "access_token": "eyJraWQiOiJ...",
  "id_token": "eyJraWQiOiJ...",
  "refresh_token": "eyJjdHkiOiJ...",
  "expires_in": 3600
}
```

### POST /auth/refresh
Refresh expired access token using refresh token

**Request:**
```json
{
  "refresh_token": "eyJjdHkiOiJ..."
}
```

**Response:**
```json
{
  "access_token": "eyJraWQiOiJ...",
  "id_token": "eyJraWQiOiJ...",
  "expires_in": 3600
}
```

### POST /auth/logout
Logout user (global sign out from all devices)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:**
```json
{
  "message": "Logged out successfully"
}
```

### GET /auth/me
Get current user information

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:**
```json
{
  "username": "user@example.com",
  "email": "user@example.com",
  "email_verified": true,
  "sub": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

---

## Query Endpoints

### POST /query/execute
Execute natural language query with optional visualization

**Request:**
```json
{
  "query": "show me top 10 customers by revenue",
  "auto_visualize": true,
  "show_sql": true
}
```

**Response:**
```json
{
  "success": true,
  "data": [
    {"customer_name": "Acme Corp", "revenue": 125000},
    {"customer_name": "TechStart", "revenue": 98000}
  ],
  "sql": "SELECT c.customer_name, SUM(o.total_amount) as revenue...",
  "charts": [
    {
      "data": [...],
      "layout": {...},
      "type": "bar"
    }
  ],
  "error_message": null
}
```

### GET /query/suggestions
Get suggested queries based on schema

**Response:**
```json
{
  "suggestions": [
    "Show me total sales by month for the last year",
    "What are the top 10 customers by revenue?",
    "Show me products with highest profit margins",
    "Find customers who haven't ordered in 6 months",
    "Compare sales performance across different regions"
  ]
}
```

### GET /query/history
Get user's query history

**Response:**
```json
{
  "history": [
    {
      "query_id": "q-abc123",
      "query": "show me top customers",
      "timestamp": "2025-01-17T10:30:00Z",
      "execution_time_ms": 1234
    }
  ]
}
```

---

## Database Configuration Endpoints

### POST /database/connect
Connect to database (Athena, Redshift, RDS, etc.)

**Request:**
```json
{
  "db_type": "athena",
  "database": "qloudx_analytics",
  "region": "us-east-1",
  "workgroup": "primary",
  "s3_output": "s3://bucket/results/"
}
```

**Response:**
```json
{
  "status": "connected",
  "db_type": "athena",
  "message": "Successfully connected to Athena"
}
```

### GET /database/schema
Get database schema after connection

**Response:**
```json
{
  "schema_data": {
    "customers": {
      "columns": [
        {"name": "customer_id", "type": "INTEGER", "nullable": false}
      ],
      "foreign_keys": []
    }
  },
  "table_count": 10
}
```

### POST /database/test
Test database connection without saving

**Request:**
```json
{
  "db_type": "athena",
  "database": "qloudx_analytics",
  "region": "us-east-1"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Connection test successful",
  "latency_ms": 234
}
```

---

## Semantic Layer Endpoints

### GET /semantic/check-existing
Check if semantic embeddings exist

**Response:**
```json
{
  "exists": true,
  "count": 150,
  "tables": ["customers", "orders", "products"],
  "collection_name": "qloudx-schema-tenant_123-athena"
}
```

### POST /semantic/generate-automatic
Auto-generate semantic layer using AI

**Request:**
```json
{
  "tenant_id": "tenant_123",
  "connection_name": "athena",
  "database": "qloudx_analytics",
  "force_rebuild": false
}
```

**Response:**
```json
{
  "success": true,
  "knowledge_base_id": "kb-abc123",
  "embeddings_count": 150,
  "tables_processed": 10,
  "status": "completed"
}
```

### POST /semantic/search
Search semantic schema

**Request:**
```json
{
  "tenant_id": "tenant_123",
  "query": "find customer revenue data",
  "top_k": 10
}
```

**Response:**
```json
{
  "relevant_tables": ["customers", "orders"],
  "relevant_columns": {
    "customers": [
      {"column_name": "customer_id", "alias_name": "Customer ID"}
    ],
    "orders": [
      {"column_name": "rev_amt", "alias_name": "Revenue Amount"}
    ]
  },
  "suggested_joins": [
    {
      "source_table": "orders",
      "target_table": "customers",
      "source_column": "customer_id",
      "target_column": "customer_id"
    }
  ]
}
```

---

## Schema Endpoints

### GET /schema
Get database schema

**Query Parameters:**
- `tenant_id` (required)
- `database` (optional, default: qloudx_analytics)
- `tables` (optional, comma-separated list or "all")

**Response:**
```json
{
  "tables": [
    {
      "table_name": "customers",
      "columns": [
        {
          "name": "customer_id",
          "type": "INTEGER",
          "nullable": false,
          "primary_key": true
        }
      ],
      "foreign_keys": [...]
    }
  ]
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "VALIDATION_ERROR",
  "message": "Query is required",
  "details": {...}
}
```

### 401 Unauthorized
```json
{
  "error": "UNAUTHORIZED",
  "message": "Invalid or expired token"
}
```

### 403 Forbidden
```json
{
  "error": "ACCESS_DENIED",
  "message": "User does not have permission to access table 'customers'"
}
```

### 429 Too Many Requests
```json
{
  "error": "RATE_LIMIT_EXCEEDED",
  "message": "Rate limit exceeded. Please try again later.",
  "retry_after": 60
}
```

### 500 Internal Server Error
```json
{
  "error": "INTERNAL_ERROR",
  "message": "An unexpected error occurred",
  "request_id": "req-abc123"
}
```

---

## Rate Limits

| Tier | Requests/Second | Monthly Quota |
|------|----------------|---------------|
| Starter | 10 | 10,000 |
| Business | 50 | 100,000 |
| Enterprise | 200 | Unlimited |

---

## Frontend Integration Examples

### React/TypeScript

```typescript
// API Client
import axios from 'axios';

const API_BASE_URL = 'https://api.qloudx.com/dev';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Add auth token interceptor
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth endpoints
export const login = async (username: string, password: string) => {
  const response = await apiClient.post('/auth/login', { username, password });
  const { access_token, id_token, refresh_token, expires_in } = response.data;
  
  // Store tokens
  localStorage.setItem('access_token', access_token);
  localStorage.setItem('id_token', id_token);
  localStorage.setItem('refresh_token', refresh_token);
  
  return response.data;
};

export const refreshToken = async () => {
  const refresh_token = localStorage.getItem('refresh_token');
  const response = await apiClient.post('/auth/refresh', { refresh_token });
  
  // Update tokens
  localStorage.setItem('access_token', response.data.access_token);
  localStorage.setItem('id_token', response.data.id_token);
  
  return response.data;
};

export const logout = async () => {
  await apiClient.post('/auth/logout');
  
  // Clear tokens
  localStorage.removeItem('access_token');
  localStorage.removeItem('id_token');
  localStorage.removeItem('refresh_token');
};

export const getCurrentUser = async () => {
  const response = await apiClient.get('/auth/me');
  return response.data;
};

// Query execution with visualization
export const executeQuery = async (
  query: string, 
  autoVisualize: boolean = true,
  showSql: boolean = true
) => {
  const response = await apiClient.post('/query/execute', {
    query,
    auto_visualize: autoVisualize,
    show_sql: showSql
  });
  return response.data;
};

// Get query suggestions
export const getQuerySuggestions = async () => {
  const response = await apiClient.get('/query/suggestions');
  return response.data.suggestions;
};

// Get query history
export const getQueryHistory = async () => {
  const response = await apiClient.get('/query/history');
  return response.data.history;
};

// Check semantic layer
export const checkSemanticLayer = async () => {
  const response = await apiClient.get('/semantic/check-existing');
  return response.data;
};

// Generate semantic layer
export const generateSemanticLayer = async (tenantId: string) => {
  const response = await apiClient.post('/semantic/generate-automatic', {
    tenant_id: tenantId,
    force_rebuild: false
  });
  return response.data;
};

// Search semantic schema
export const searchSchema = async (query: string, tenantId: string) => {
  const response = await apiClient.post('/semantic/search', {
    tenant_id: tenantId,
    query,
    top_k: 10
  });
  return response.data;
};

// Database connection
export const connectDatabase = async (config: {
  db_type: string;
  database: string;
  region?: string;
  workgroup?: string;
  s3_output?: string;
}) => {
  const response = await apiClient.post('/database/connect', config);
  return response.data;
};

// Test database connection
export const testDatabaseConnection = async (config: any) => {
  const response = await apiClient.post('/database/test', config);
  return response.data;
};

// Get schema
export const getSchema = async () => {
  const response = await apiClient.get('/database/schema');
  return response.data;
};
```

### Login Component

```typescript
import { useState } from 'react';
import { login } from './api/client';

function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await login(username, password);
      window.location.href = '/dashboard';
    } catch (err) {
      setError('Invalid credentials');
    }
  };

  return (
    <form onSubmit={handleLogin}>
      <h2>Login to QloudX Analytics</h2>
      {error && <div className="error">{error}</div>}
      
      <input
        type="email"
        placeholder="Email"
        value={username}
        onChange={e => setUsername(e.target.value)}
        required
      />
      
      <input
        type="password"
        placeholder="Password"
        value={password}
        onChange={e => setPassword(e.target.value)}
        required
      />
      
      <button type="submit">Login</button>
    </form>
  );
}
```

### Database Configuration Component

```typescript
import { useState } from 'react';
import { connectDatabase, testDatabaseConnection, getSchema } from './api/client';

function DatabaseSetup() {
  const [config, setConfig] = useState({
    db_type: 'athena',
    database: '',
    region: 'us-east-1',
    workgroup: 'primary'
  });
  const [connected, setConnected] = useState(false);
  const [schema, setSchema] = useState(null);

  const handleTest = async () => {
    try {
      const result = await testDatabaseConnection(config);
      alert(result.message);
    } catch (error) {
      alert('Connection test failed');
    }
  };

  const handleConnect = async () => {
    try {
      await connectDatabase(config);
      setConnected(true);
      
      // Load schema
      const schemaData = await getSchema();
      setSchema(schemaData);
    } catch (error) {
      alert('Connection failed');
    }
  };

  return (
    <div>
      <h2>Database Configuration</h2>
      
      <select value={config.db_type} onChange={e => setConfig({...config, db_type: e.target.value})}>
        <option value="athena">Amazon Athena</option>
        <option value="redshift">Amazon Redshift</option>
        <option value="rds">Amazon RDS</option>
      </select>

      <input
        placeholder="Database name"
        value={config.database}
        onChange={e => setConfig({...config, database: e.target.value})}
      />

      <button onClick={handleTest}>Test Connection</button>
      <button onClick={handleConnect}>Connect</button>

      {connected && schema && (
        <div>
          <h3>Connected! Found {schema.table_count} tables</h3>
          <ul>
            {Object.keys(schema.schema_data).map(table => (
              <li key={table}>{table}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
```

### Query Interface Component

```typescript
import { useState } from 'react';
import { executeQuery } from './api/client';

function QueryInterface() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [suggestions, setSuggestions] = useState([]);

  useEffect(() => {
    // Load suggestions on mount
    getQuerySuggestions().then(setSuggestions);
  }, []);

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const data = await executeQuery(query, true, true);
      if (data.success) {
        setResults(data);
      } else {
        alert(data.error_message);
      }
    } catch (error) {
      console.error('Query failed:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      {/* Suggestions */}
      <div>
        <h4>Suggested Queries:</h4>
        {suggestions.map((s, i) => (
          <button key={i} onClick={() => setQuery(s)}>
            {s}
          </button>
        ))}
      </div>

      {/* Query Input */}
      <input 
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Ask a question about your data..."
      />
      <button onClick={handleSubmit} disabled={loading}>
        {loading ? 'Processing...' : 'Execute Query'}
      </button>

      {/* Results */}
      {results && results.success && (
        <div>
          {results.sql && (
            <div>
              <h3>SQL Generated:</h3>
              <code>{results.sql}</code>
            </div>
          )}
          
          {/* Data Table */}
          <h3>Results ({results.data.length} rows):</h3>
          <table>
            <thead>
              <tr>
                {Object.keys(results.data[0] || {}).map(key => (
                  <th key={key}>{key}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {results.data.map((row, i) => (
                <tr key={i}>
                  {Object.values(row).map((val, j) => (
                    <td key={j}>{val}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>

          {/* Charts */}
          {results.charts && results.charts.length > 0 && (
            <div>
              <h3>Visualizations:</h3>
              {results.charts.map((chart, i) => (
                <Plot key={i} data={chart.data} layout={chart.layout} />
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
```

---

## WebSocket Support (Future)

For real-time query streaming:

```
wss://api.qloudx.com/stream
```

**Message Format:**
```json
{
  "action": "query",
  "data": {
    "query": "show me sales data",
    "tenant_id": "tenant_123"
  }
}
```

---

## SDK Support

### Python SDK
```python
from qloudx import QloudXClient

client = QloudXClient(
    api_key='your-api-key',
    tenant_id='tenant_123'
)

# Execute query
result = client.query("show me top customers")
print(result.sql)
print(result.data)

# Check semantic layer
exists = client.semantic.check_existing()

# Generate semantic layer
client.semantic.generate_automatic()
```

### JavaScript/Node.js SDK
```javascript
const { QloudXClient } = require('@qloudx/sdk');

const client = new QloudXClient({
  apiKey: 'your-api-key',
  tenantId: 'tenant_123'
});

// Execute query
const result = await client.query('show me top customers');
console.log(result.sql);
console.log(result.data);
```

---

## Postman Collection

Import this collection for testing:
```
https://api.qloudx.com/postman/collection.json
```

---

## Support

- API Documentation: https://docs.qloudx.com/api
- Status Page: https://status.qloudx.com
- Support: support@qloudx.com
