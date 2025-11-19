export interface Message {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  sql?: string;
  data?: any[];
  charts?: any[];
  error?: string;
}

export interface QueryResult {
  success: boolean;
  data: any[];
  sql?: string;
  charts?: any[];
  error_message?: string;
}

export interface DatabaseConfig {
  db_type: 'athena' | 'redshift' | 'postgresql' | 'mysql';
  database: string;
  region?: string;
  host?: string;
  port?: number;
  user?: string;
  password?: string;
  s3_output?: string;
  workgroup?: string;
}
