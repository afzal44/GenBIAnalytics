"""AWS Athena database handler"""
import boto3
import pandas as pd
from typing import Dict, Any
import time
from .base_handler import BaseDatabaseHandler

class AthenaHandler(BaseDatabaseHandler):
    def __init__(self):
        self.client = None
        self.database = None
        self.s3_output = None
        self.workgroup = None
    
    def connect(self, database: str, region: str = 'us-east-1', 
                s3_output: str = None, workgroup: str = 'primary', **kwargs) -> bool:
        try:
            self.client = boto3.client('athena', region_name=region)
            self.database = database
            self.s3_output = s3_output or f's3://aws-athena-query-results-{region}/'
            self.workgroup = workgroup
            
            # Test connection
            self.client.list_databases(CatalogName='AwsDataCatalog')
            return True
        except Exception as e:
            raise Exception(f"Athena connection failed: {str(e)}")
    
    def test_connection(self) -> Dict[str, Any]:
        try:
            start = time.time()
            self.client.list_databases(CatalogName='AwsDataCatalog')
            latency = int((time.time() - start) * 1000)
            return {'success': True, 'message': 'Connection successful', 'latency_ms': latency}
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    def get_schema(self) -> Dict[str, Any]:
        try:
            response = self.client.list_table_metadata(
                CatalogName='AwsDataCatalog',
                DatabaseName=self.database
            )
            
            schema_data = {}
            for table in response.get('TableMetadataList', []):
                table_name = table['Name']
                columns = [{'name': col['Name'], 'type': col['Type'], 'nullable': True}
                          for col in table.get('Columns', [])]
                schema_data[table_name] = {'columns': columns, 'foreign_keys': []}
            
            return {'schema_data': schema_data, 'table_count': len(schema_data)}
        except Exception as e:
            raise Exception(f"Failed to get schema: {str(e)}")
    
    def execute_query(self, query: str) -> pd.DataFrame:
        try:
            response = self.client.start_query_execution(
                QueryString=query,
                QueryExecutionContext={'Database': self.database},
                ResultConfiguration={'OutputLocation': self.s3_output},
                WorkGroup=self.workgroup
            )
            
            query_id = response['QueryExecutionId']
            
            # Wait for completion
            for _ in range(150):  # 5 min timeout
                status = self.client.get_query_execution(QueryExecutionId=query_id)
                state = status['QueryExecution']['Status']['State']
                
                if state == 'SUCCEEDED':
                    break
                elif state in ['FAILED', 'CANCELLED']:
                    raise Exception(f"Query {state.lower()}")
                time.sleep(2)
            
            # Get results
            result = self.client.get_query_results(QueryExecutionId=query_id)
            rows = result['ResultSet']['Rows']
            
            if not rows:
                return pd.DataFrame()
            
            columns = [col['VarCharValue'] for col in rows[0]['Data']]
            data = [[col.get('VarCharValue', '') for col in row['Data']] for row in rows[1:]]
            
            return pd.DataFrame(data, columns=columns)
        except Exception as e:
            raise Exception(f"Query execution failed: {str(e)}")
    
    def close(self):
        self.client = None
