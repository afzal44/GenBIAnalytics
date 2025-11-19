/**
 * QloudX Analytics Frontend Test Script
 */
const axios = require('axios');

// Configuration
const API_BASE_URL = process.env.VITE_API_URL || 'https://your-api-gateway-url.amazonaws.com/dev';

async function testHealthEndpoint() {
    try {
        const response = await axios.get(`${API_BASE_URL}/health`);
        console.log('✅ Health endpoint:', response.status);
        return true;
    } catch (error) {
        console.log('❌ Health endpoint failed:', error.message);
        return false;
    }
}

async function testAuthEndpoint() {
    try {
        const response = await axios.post(`${API_BASE_URL}/auth/login`, {
            username: 'test@example.com',
            password: 'testpassword'
        });
        console.log('✅ Auth endpoint accessible');
        return true;
    } catch (error) {
        if (error.response && error.response.status === 401) {
            console.log('✅ Auth endpoint working (401 expected for invalid creds)');
            return true;
        }
        console.log('❌ Auth endpoint failed:', error.message);
        return false;
    }
}

async function testQueryEndpoint() {
    try {
        const response = await axios.post(`${API_BASE_URL}/query`, {
            question: "Show me available tables",
            tenant_id: "demo-tenant"
        });
        console.log('✅ Query endpoint accessible');
        return true;
    } catch (error) {
        if (error.response && error.response.status === 401) {
            console.log('✅ Query endpoint working (401 expected without auth)');
            return true;
        }
        console.log('❌ Query endpoint failed:', error.message);
        return false;
    }
}

async function runTests() {
    console.log('🚀 QloudX Analytics Frontend API Tests\n');
    
    const tests = [
        { name: 'Health Endpoint', func: testHealthEndpoint },
        { name: 'Auth Endpoint', func: testAuthEndpoint },
        { name: 'Query Endpoint', func: testQueryEndpoint }
    ];
    
    let passed = 0;
    
    for (const test of tests) {
        console.log(`📋 Testing ${test.name}...`);
        const result = await test.func();
        if (result) passed++;
        console.log('');
    }
    
    console.log('='.repeat(50));
    console.log('📊 TEST RESULTS');
    console.log('='.repeat(50));
    console.log(`🎯 ${passed}/${tests.length} tests passed`);
    
    if (passed === tests.length) {
        console.log('🎉 All API tests passed!');
    } else {
        console.log('⚠️  Some tests failed. Check API Gateway configuration.');
    }
}

runTests().catch(console.error);