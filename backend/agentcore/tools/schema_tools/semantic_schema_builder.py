"""
Semantic Schema Builder - Creates embeddings for database schema understanding
Uses AWS Bedrock Knowledge Base with OpenSearch Serverless for persistence
"""
import json
import boto3
from typing import Dict, Any, List, Optional
from datetime import datetime

# AWS clients
bedrock_agent = boto3.client('bedrock-agent')
bedrock_runtime = boto3.client('bedrock-runtime')
opensearch = boto3.client('opensearchserverless')
s3 = boto3.client('s3')

class SemanticSchemaBuilder:
    """Build and manage semantic embeddings for database schemas"""
    
    def __init__(self, tenant_id: str, connection_name: str = "athena"):
        self.tenant_id = tenant_id
        self.connection_name = connection_name
        self.kb_id = None
        self.data_source_id = None
        
    def build_semantic_schema(self, schema_info: Dict[str, Any], 
                            enhanced_metadata: Optional[Dict] = None,
                            force_rebuild: bool = False) -> Dict[str, Any]:
        """
        Build semantic embeddings for schema
        
        Returns:
            {
                "knowledge_base_id": "kb-xxx",
                "embeddings_count": 150,
                "tables_processed": 10,
                "status": "completed"
            }
        """
        try:
            # Check if embeddings already exist
            if not force_rebuild and self._check_existing_embeddings():
                return {
                    "status": "exists",
                    "knowledge_base_id": self.kb_id,
                    "message": "Using existing semantic embeddings"
                }
            
            # Step 1: Generate enhanced metadata if not provided
            if not enhanced_metadata:
                enhanced_metadata = self._generate_enhanced_metadata(schema_info)
            
            # Step 2: Create semantic documents (3 types)
            documents = self._create_semantic_documents(schema_info, enhanced_metadata)
            
            # Step 3: Store in S3 for Knowledge Base ingestion
            s3_uri = self._store_documents_in_s3(documents)
            
            # Step 4: Create/Update Knowledge Base
            kb_info = self._setup_knowledge_base(s3_uri)
            
            # Step 5: Trigger ingestion
            self._trigger_ingestion()
            
            return {
                "status": "completed",
                "knowledge_base_id": kb_info['knowledge_base_id'],
                "embeddings_count": len(documents),
                "tables_processed": len(schema_info),
                "s3_location": s3_uri
            }
            
        except Exception as e:
            return {
                "status": "failed",
                "error": str(e)
            }
    
    def _check_existing_embeddings(self) -> bool:
        """Check if semantic embeddings already exist"""
        try:
            kb_name = f"qloudx-schema-{self.tenant_id}-{self.connection_name}"
            
            response = bedrock_agent.list_knowledge_bases()
            for kb in response.get('knowledgeBaseSummaries', []):
                if kb['name'] == kb_name:
                    self.kb_id = kb['knowledgeBaseId']
                    return True
            return False
        except:
            return False
    
    def _generate_enhanced_metadata(self, schema_info: Dict) -> Dict:
        """Auto-generate business context using Bedrock"""
        enhanced = {}
        
        for table_name, table_info in schema_info.items():
            # Generate table-level metadata
            table_meta = self._generate_table_metadata(table_name, table_info)
            
            # Generate column-level metadata
            columns_meta = {}
            for col in table_info['columns']:
                col_meta = self._generate_column_metadata(table_name, col)
                columns_meta[col['name']] = col_meta
            
            enhanced[table_name] = {
                **table_meta,
                'columns': columns_meta
            }
        
        return enhanced
    
    def _generate_table_metadata(self, table_name: str, table_info: Dict) -> Dict:
        """Generate table-level business context"""
        columns_summary = [f"{c['name']} ({c['type']})" for c in table_info['columns'][:10]]
        
        prompt = f"""Analyze this database table and provide business context in JSON:

Table: {table_name}
Columns: {', '.join(columns_summary)}

Provide:
{{
    "description": "Business description of table purpose",
    "domain": "business domain (sales/customer/product/finance/etc)",
    "common_use_cases": ["use case 1", "use case 2"],
    "business_rules": "Important business rules"
}}"""
        
        try:
            response = bedrock_runtime.invoke_model(
                modelId='anthropic.claude-3-haiku-20240307-v1:0',
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 500,
                    "messages": [{"role": "user", "content": prompt}]
                })
            )
            
            result = json.loads(response['body'].read())
            content = result['content'][0]['text']
            return json.loads(content)
        except:
            return {
                "description": f"Table containing {table_name} data",
                "domain": "general",
                "common_use_cases": ["data analysis"],
                "business_rules": ""
            }
    
    def _generate_column_metadata(self, table_name: str, col_info: Dict) -> Dict:
        """Generate column-level business context"""
        prompt = f"""Analyze this column and provide business context in JSON:

Table: {table_name}
Column: {col_info['name']}
Type: {col_info['type']}

Provide:
{{
    "alias_name": "Business-friendly name",
    "description": "What this column represents",
    "domain": "business category",
    "examples": ["example1", "example2"],
    "synonyms": ["alternative name 1"]
}}"""
        
        try:
            response = bedrock_runtime.invoke_model(
                modelId='anthropic.claude-3-haiku-20240307-v1:0',
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 300,
                    "messages": [{"role": "user", "content": prompt}]
                })
            )
            
            result = json.loads(response['body'].read())
            content = result['content'][0]['text']
            return json.loads(content)
        except:
            return {
                "alias_name": col_info['name'].replace('_', ' ').title(),
                "description": f"Column: {col_info['name']}",
                "domain": "general",
                "examples": [],
                "synonyms": []
            }
    
    def _create_semantic_documents(self, schema_info: Dict, enhanced_metadata: Dict) -> List[Dict]:
        """
        Create 3 types of semantic documents:
        1. Table-level embeddings
        2. Column-level embeddings  
        3. Relationship embeddings
        """
        documents = []
        
        for table_name, table_info in schema_info.items():
            table_enhanced = enhanced_metadata.get(table_name, {})
            
            # Type 1: Table-level document
            table_doc = self._create_table_document(table_name, table_info, table_enhanced)
            documents.append(table_doc)
            
            # Type 2: Column-level documents
            for col in table_info['columns']:
                col_enhanced = table_enhanced.get('columns', {}).get(col['name'], {})
                col_doc = self._create_column_document(table_name, col, col_enhanced)
                documents.append(col_doc)
            
            # Type 3: Relationship documents
            for fk in table_info.get('foreign_keys', []):
                rel_doc = self._create_relationship_document(table_name, fk)
                documents.append(rel_doc)
        
        return documents
    
    def _create_table_document(self, table_name: str, table_info: Dict, enhanced: Dict) -> Dict:
        """Create table-level semantic document"""
        content = f"""# Table: {table_name}

## Business Description
{enhanced.get('description', f'Table containing {table_name} data')}

## Domain
{enhanced.get('domain', 'general')}

## Columns ({len(table_info['columns'])})
{', '.join([c['name'] for c in table_info['columns'][:20]])}

## Common Use Cases
{', '.join(enhanced.get('common_use_cases', ['data analysis']))}

## Business Rules
{enhanced.get('business_rules', 'Standard database constraints')}
"""
        
        return {
            "id": f"table_{self.tenant_id}_{table_name}",
            "type": "table",
            "content": content,
            "metadata": {
                "tenant_id": self.tenant_id,
                "connection": self.connection_name,
                "table_name": table_name,
                "column_count": len(table_info['columns']),
                "domain": enhanced.get('domain', 'general'),
                "embedding_type": "table_level"
            }
        }
    
    def _create_column_document(self, table_name: str, col_info: Dict, enhanced: Dict) -> Dict:
        """Create column-level semantic document"""
        alias = enhanced.get('alias_name', col_info['name'])
        
        content = f"""# Column: {col_info['name']} (Table: {table_name})

## Business Name
{alias}

## Description
{enhanced.get('description', f"Column storing {col_info['name']} information")}

## Data Type
{col_info['type']}

## Domain
{enhanced.get('domain', 'general')}

## Example Values
{', '.join(map(str, enhanced.get('examples', [])))}

## Alternative Names
{', '.join(enhanced.get('synonyms', []))}
"""
        
        return {
            "id": f"column_{self.tenant_id}_{table_name}_{col_info['name']}",
            "type": "column",
            "content": content,
            "metadata": {
                "tenant_id": self.tenant_id,
                "connection": self.connection_name,
                "table_name": table_name,
                "column_name": col_info['name'],
                "alias_name": alias,
                "data_type": str(col_info['type']),
                "domain": enhanced.get('domain', 'general'),
                "embedding_type": "column_level"
            }
        }
    
    def _create_relationship_document(self, table_name: str, fk_info: Dict) -> Dict:
        """Create relationship semantic document"""
        source_col = fk_info['constrained_columns'][0] if fk_info['constrained_columns'] else 'unknown'
        target_table = fk_info['referred_table']
        target_col = fk_info['referred_columns'][0] if fk_info['referred_columns'] else 'unknown'
        
        content = f"""# Relationship: {table_name} → {target_table}

## Connection
{table_name}.{source_col} references {target_table}.{target_col}

## Usage
Use this relationship to join data between {table_name} and {target_table} tables.

## SQL Pattern
```sql
SELECT * 
FROM {table_name} t1
JOIN {target_table} t2 ON t1.{source_col} = t2.{target_col}
```
"""
        
        return {
            "id": f"relationship_{self.tenant_id}_{table_name}_{source_col}",
            "type": "relationship",
            "content": content,
            "metadata": {
                "tenant_id": self.tenant_id,
                "connection": self.connection_name,
                "source_table": table_name,
                "target_table": target_table,
                "source_column": source_col,
                "target_column": target_col,
                "embedding_type": "relationship_level"
            }
        }
    
    def _store_documents_in_s3(self, documents: List[Dict]) -> str:
        """Store semantic documents in S3 for Knowledge Base ingestion"""
        bucket = f"qloudx-semantic-schema-{self.tenant_id}"
        prefix = f"{self.connection_name}/schema/"
        
        # Create bucket if not exists
        try:
            s3.create_bucket(Bucket=bucket)
        except:
            pass
        
        # Store each document as JSON
        for doc in documents:
            key = f"{prefix}{doc['id']}.json"
            s3.put_object(
                Bucket=bucket,
                Key=key,
                Body=json.dumps(doc),
                ContentType='application/json'
            )
        
        return f"s3://{bucket}/{prefix}"
    
    def _setup_knowledge_base(self, s3_uri: str) -> Dict:
        """Create or update Bedrock Knowledge Base"""
        kb_name = f"qloudx-schema-{self.tenant_id}-{self.connection_name}"
        
        try:
            # Create Knowledge Base
            response = bedrock_agent.create_knowledge_base(
                name=kb_name,
                description=f"Semantic schema embeddings for {self.tenant_id}",
                roleArn=f"arn:aws:iam::ACCOUNT_ID:role/BedrockKnowledgeBaseRole",
                knowledgeBaseConfiguration={
                    'type': 'VECTOR',
                    'vectorKnowledgeBaseConfiguration': {
                        'embeddingModelArn': 'arn:aws:bedrock:us-east-1::foundation-model/amazon.titan-embed-text-v1'
                    }
                },
                storageConfiguration={
                    'type': 'OPENSEARCH_SERVERLESS',
                    'opensearchServerlessConfiguration': {
                        'collectionArn': f"arn:aws:aoss:us-east-1:ACCOUNT_ID:collection/{kb_name}",
                        'vectorIndexName': 'schema-index',
                        'fieldMapping': {
                            'vectorField': 'embedding',
                            'textField': 'content',
                            'metadataField': 'metadata'
                        }
                    }
                }
            )
            
            self.kb_id = response['knowledgeBase']['knowledgeBaseId']
            
            # Create data source
            ds_response = bedrock_agent.create_data_source(
                knowledgeBaseId=self.kb_id,
                name=f"{kb_name}-datasource",
                dataSourceConfiguration={
                    'type': 'S3',
                    's3Configuration': {
                        'bucketArn': f"arn:aws:s3:::{s3_uri.split('/')[2]}"
                    }
                }
            )
            
            self.data_source_id = ds_response['dataSource']['dataSourceId']
            
            return {
                "knowledge_base_id": self.kb_id,
                "data_source_id": self.data_source_id
            }
            
        except Exception as e:
            raise Exception(f"Failed to setup Knowledge Base: {str(e)}")
    
    def _trigger_ingestion(self):
        """Trigger Knowledge Base ingestion job"""
        try:
            bedrock_agent.start_ingestion_job(
                knowledgeBaseId=self.kb_id,
                dataSourceId=self.data_source_id
            )
        except Exception as e:
            raise Exception(f"Failed to trigger ingestion: {str(e)}")
    
    def search_semantic_schema(self, query: str, top_k: int = 10) -> List[Dict]:
        """Search semantic schema using natural language"""
        try:
            response = bedrock_agent.retrieve(
                knowledgeBaseId=self.kb_id,
                retrievalQuery={'text': query},
                retrievalConfiguration={
                    'vectorSearchConfiguration': {
                        'numberOfResults': top_k
                    }
                }
            )
            
            results = []
            for item in response.get('retrievalResults', []):
                results.append({
                    'content': item['content']['text'],
                    'metadata': item.get('metadata', {}),
                    'score': item.get('score', 0)
                })
            
            return results
            
        except Exception as e:
            return []
