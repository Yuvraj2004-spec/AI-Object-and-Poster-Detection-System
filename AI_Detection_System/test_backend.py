#!/usr/bin/env python3
"""
Test script for AI Detection System Backend
"""

import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint"""
    print("🏥 Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_detection_stats():
    """Test the detection stats endpoint"""
    print("\n📊 Testing detection stats...")
    try:
        response = requests.get(f"{BASE_URL}/api/detect/stats")
        print(f"Status: {response.status_code}")
        stats = response.json()
        print(f"Total detections: {stats.get('total_detections', 'N/A')}")
        print(f"System status: {stats.get('system_status', 'N/A')}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Stats test failed: {e}")
        return False

def test_file_upload_and_detection():
    """Test file upload and detection"""
    print("\n🔍 Testing file upload and detection...")
    
    # Create a test image (simple colored square)
    try:
        from PIL import Image
        import io
        
        # Create a simple test image
        img = Image.new('RGB', (300, 300), color='red')
        img_buffer = io.BytesIO()
        img.save(img_buffer, format='JPEG')
        img_buffer.seek(0)
        
        # Test the upload-and-analyze endpoint
        files = {'image': ('test_image.jpg', img_buffer, 'image/jpeg')}
        data = {
            'detection_type': 'objects',
            'confidence_threshold': 0.5,
            'return_annotated_image': True
        }
        
        response = requests.post(
            f"{BASE_URL}/api/detect/upload-and-analyze", 
            files=files, 
            data=data
        )
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Detections found: {len(result.get('detections', []))}")
            print(f"Processing time: {result.get('processing_time_ms', 'N/A')}ms")
            print(f"Result ID: {result.get('result_id', 'N/A')}")
            
            # Test image serving if result_id exists
            if result.get('result_id'):
                print("\n🖼️ Testing image serving...")
                img_response = requests.get(f"{BASE_URL}/api/detect/image/{result['result_id']}")
                print(f"Annotated image status: {img_response.status_code}")
                
                orig_response = requests.get(f"{BASE_URL}/api/detect/image/{result['result_id']}/original")
                print(f"Original image status: {orig_response.status_code}")
            
            return True
        else:
            print(f"❌ Detection failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Upload test failed: {e}")
        return False

def test_web_interface():
    """Test if the web interface loads"""
    print("\n🌐 Testing web interface...")
    try:
        response = requests.get(BASE_URL)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Web interface is accessible")
            return True
        else:
            print(f"❌ Web interface failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Web interface test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 AI Detection System Backend Test Suite")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health_check),
        ("Detection Stats", test_detection_stats),
        ("File Upload & Detection", test_file_upload_and_detection),
        ("Web Interface", test_web_interface),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n▶️ Running: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
            if result:
                print(f"✅ {test_name}: PASSED")
            else:
                print(f"❌ {test_name}: FAILED")
        except Exception as e:
            print(f"❌ {test_name}: ERROR - {e}")
            results.append((test_name, False))
        
        time.sleep(0.5)  # Brief pause between tests
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 TEST SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<25} {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your backend is working perfectly!")
    else:
        print("⚠️ Some tests failed. Check the output above for details.")

if __name__ == "__main__":
    main()