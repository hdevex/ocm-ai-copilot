#!/usr/bin/env python3
"""
Test script for the OCM AI Co-Pilot Learning Loop integration.
This script verifies that the complete learning loop workflow is functioning.
"""

import requests
import json
import time

# Configuration
BASE_URL = "http://localhost:6001/api/v1"

def test_health_check():
    """Test the basic API health."""
    print("🏥 Testing API health...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ API health check passed")
            return True
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API health check failed: {e}")
        return False

def test_knowledge_health():
    """Test the knowledge base health."""
    print("🧠 Testing knowledge base health...")
    try:
        response = requests.get(f"{BASE_URL}/knowledge-health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Knowledge base health check passed")
            print(f"   Connection: {data.get('chromadb_connection')}")
            print(f"   Collection stats: {data.get('collection_stats', {})}")
            return True
        else:
            print(f"❌ Knowledge base health check failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Knowledge base health check failed: {e}")
        return False

def test_memory_storage():
    """Test storing a memory in the knowledge base."""
    print("💾 Testing memory storage...")
    try:
        correction_data = {
            "worksheet_name": "Test Integration Sheet",
            "ai_action": "Marked cell H10 as YELLOW (data entry)",
            "human_correction": "Removed YELLOW marking - H10 is actually a calculated field, not data entry"
        }
        
        response = requests.post(f"{BASE_URL}/store-correction", json=correction_data)
        if response.status_code == 200:
            data = response.json()
            print("✅ Memory storage test passed")
            print(f"   Status: {data.get('status')}")
            print(f"   Message: {data.get('message')}")
            return True
        else:
            print(f"❌ Memory storage test failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Memory storage test failed: {e}")
        return False

def test_memory_retrieval():
    """Test the complete memory workflow."""
    print("🔍 Testing memory retrieval...")
    try:
        response = requests.post(f"{BASE_URL}/memory-test")
        if response.status_code == 200:
            data = response.json()
            print("✅ Memory retrieval test passed")
            print(f"   Added memory: {data.get('added_memory')}")
            
            memories = data.get('retrieved_memories', [])
            print(f"   Retrieved {len(memories)} memories:")
            for i, memory in enumerate(memories, 1):
                print(f"     {i}. {memory}")
            return True
        else:
            print(f"❌ Memory retrieval test failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Memory retrieval test failed: {e}")
        return False

def run_full_test():
    """Run the complete test suite."""
    print("🚀 Starting OCM AI Co-Pilot Learning Loop Integration Test")
    print("=" * 60)
    
    tests = [
        ("API Health Check", test_health_check),
        ("Knowledge Base Health", test_knowledge_health),
        ("Memory Storage", test_memory_storage),
        ("Memory Retrieval", test_memory_retrieval)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name}...")
        if test_func():
            passed += 1
        time.sleep(1)  # Small delay between tests
    
    print("\n" + "=" * 60)
    print(f"🏁 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Learning Loop integration is working correctly.")
        print("\n🔄 The Learning Loop is operational:")
        print("   1. ✅ Vector database connected")
        print("   2. ✅ Memory storage functional") 
        print("   3. ✅ Memory retrieval working")
        print("   4. ✅ AI agent can now learn from corrections")
        print("\n🚀 Ready for Kim's next integration phase!")
        return True
    else:
        print(f"⚠️  {total - passed} test(s) failed. Please check the system configuration.")
        return False

if __name__ == "__main__":
    success = run_full_test()
    exit(0 if success else 1)