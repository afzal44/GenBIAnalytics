#!/usr/bin/env python3
"""
QloudX Analytics Deployment Test Script
"""
import boto3
import json
import time

def test_agentcore_agents():
    """Test AgentCore agents are deployed"""
    bedrock = boto3.client('bedrock-agent', region_name='us-east-1')
    
    try:
        agents = bedrock.list_agents()
        qloudx_agents = [a for a in agents['agentSummaries'] if 'qloudx' in a['agentName']]
        
        print(f"✅ Found {len(qloudx_agents)} QloudX agents:")
        for agent in qloudx_agents:
            print(f"  - {agent['agentName']} ({agent['agentId']})")
        
        return len(qloudx_agents) >= 2
    except Exception as e:
        print(f"❌ AgentCore test failed: {e}")
        return False

def test_lambda_functions():
    """Test Lambda functions are deployed"""
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    
    expected_functions = [
        'qloudx-analytics-get-schema-dev',
        'qloudx-analytics-execute-athena-dev', 
        'qloudx-analytics-validate-sql-dev'
    ]
    
    try:
        functions = lambda_client.list_functions()
        deployed_functions = [f['FunctionName'] for f in functions['Functions']]
        
        success = True
        for func in expected_functions:
            if func in deployed_functions:
                print(f"✅ Lambda function: {func}")
            else:
                print(f"❌ Missing Lambda function: {func}")
                success = False
        
        return success
    except Exception as e:
        print(f"❌ Lambda test failed: {e}")
        return False

def test_s3_buckets():
    """Test S3 buckets are created"""
    s3 = boto3.client('s3', region_name='us-east-1')
    
    try:
        buckets = s3.list_buckets()
        qloudx_buckets = [b['Name'] for b in buckets['Buckets'] if 'qloudx' in b['Name']]
        
        print(f"✅ Found {len(qloudx_buckets)} QloudX S3 buckets:")
        for bucket in qloudx_buckets:
            print(f"  - {bucket}")
        
        return len(qloudx_buckets) >= 2
    except Exception as e:
        print(f"❌ S3 test failed: {e}")
        return False

def test_dynamodb_tables():
    """Test DynamoDB tables are created"""
    dynamodb = boto3.client('dynamodb', region_name='us-east-1')
    
    expected_tables = [
        'qloudx-metadata-cache-dev',
        'qloudx-usage-logs-dev',
        'qloudx-memory-dev'
    ]
    
    try:
        tables = dynamodb.list_tables()
        
        success = True
        for table in expected_tables:
            if table in tables['TableNames']:
                print(f"✅ DynamoDB table: {table}")
            else:
                print(f"❌ Missing DynamoDB table: {table}")
                success = False
        
        return success
    except Exception as e:
        print(f"❌ DynamoDB test failed: {e}")
        return False

def test_agent_invocation():
    """Test agent can be invoked"""
    bedrock = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    try:
        # Get orchestrator agent ID
        agent_client = boto3.client('bedrock-agent', region_name='us-east-1')
        agents = agent_client.list_agents()
        
        orchestrator = None
        for agent in agents['agentSummaries']:
            if 'orchestrator' in agent['agentName']:
                orchestrator = agent['agentId']
                break
        
        if not orchestrator:
            print("❌ Orchestrator agent not found")
            return False
        
        # Test invocation
        response = bedrock.invoke_agent(
            agentId=orchestrator,
            agentAliasId='TSTALIASID',
            sessionId='test-session-001',
            inputText='Hello, can you help me?'
        )
        
        print("✅ Agent invocation successful")
        return True
        
    except Exception as e:
        print(f"❌ Agent invocation failed: {e}")
        return False

def main():
    """Run all deployment tests"""
    print("🚀 QloudX Analytics Deployment Test\n")
    
    tests = [
        ("AgentCore Agents", test_agentcore_agents),
        ("Lambda Functions", test_lambda_functions),
        ("S3 Buckets", test_s3_buckets),
        ("DynamoDB Tables", test_dynamodb_tables),
        ("Agent Invocation", test_agent_invocation)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 Testing {test_name}...")
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "="*50)
    print("📊 TEST RESULTS")
    print("="*50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("🎉 All tests passed! Deployment successful!")
    else:
        print("⚠️  Some tests failed. Check the logs above.")

if __name__ == "__main__":
    main()