#!/usr/bin/env python3
"""
Health Check and API Testing for Charming Creations Landing Page
Tests health endpoints, newsletter subscription, and contact form APIs
"""

import requests
import json
import sys
import os
from datetime import datetime

# Backend URL from frontend .env
import os
BACKEND_URL = os.environ.get("REACT_APP_BACKEND_URL", "http://localhost:8001") + "/api"

class HealthAndAPITester:
    def __init__(self):
        self.results = {
            "health_endpoints": {"passed": 0, "failed": 0, "details": []},
            "newsletter_api": {"passed": 0, "failed": 0, "details": []},
            "contact_api": {"passed": 0, "failed": 0, "details": []}
        }
        self.test_email = f"test.user.{datetime.now().strftime('%Y%m%d%H%M%S')}@charmingcreations.com"
        
    def log_result(self, category, test_name, passed, details):
        """Log test result"""
        if passed:
            self.results[category]["passed"] += 1
            status = "✅ PASS"
        else:
            self.results[category]["failed"] += 1
            status = "❌ FAIL"
        
        self.results[category]["details"].append(f"{status}: {test_name} - {details}")
        print(f"{status}: {test_name} - {details}")

    def test_health_endpoints(self):
        """Test Health Check Endpoints - CRITICAL for Kubernetes deployment"""
        print("\n=== Testing Health Check Endpoints (CRITICAL) ===")
        
        # Test 1: GET /api/health
        try:
            response = requests.get(f"{BACKEND_URL}/health", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                expected_fields = ["status", "service", "version", "database"]
                
                if (data.get("status") == "healthy" and 
                    data.get("service") == "charming-creations-backend" and
                    data.get("version") == "1.0.0" and
                    "database" in data):
                    self.log_result("health_endpoints", "GET /api/health", True, 
                                  f"Status: {response.status_code}, Response: {data}")
                else:
                    self.log_result("health_endpoints", "GET /api/health", False, 
                                  f"Missing required fields or incorrect values: {data}")
            else:
                self.log_result("health_endpoints", "GET /api/health", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("health_endpoints", "GET /api/health", False, f"Exception: {str(e)}")

        # Test 2: GET /api/ready
        try:
            response = requests.get(f"{BACKEND_URL}/ready", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if (data.get("status") == "ready" and 
                    data.get("service") == "charming-creations-backend"):
                    self.log_result("health_endpoints", "GET /api/ready", True, 
                                  f"Status: {response.status_code}, Response: {data}")
                else:
                    self.log_result("health_endpoints", "GET /api/ready", False, 
                                  f"Incorrect response format: {data}")
            else:
                self.log_result("health_endpoints", "GET /api/ready", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("health_endpoints", "GET /api/ready", False, f"Exception: {str(e)}")

        # Test 3: GET /api/readiness
        try:
            response = requests.get(f"{BACKEND_URL}/readiness", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if (data.get("status") == "ready" and 
                    data.get("service") == "charming-creations-backend"):
                    self.log_result("health_endpoints", "GET /api/readiness", True, 
                                  f"Status: {response.status_code}, Response: {data}")
                else:
                    self.log_result("health_endpoints", "GET /api/readiness", False, 
                                  f"Incorrect response format: {data}")
            else:
                self.log_result("health_endpoints", "GET /api/readiness", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("health_endpoints", "GET /api/readiness", False, f"Exception: {str(e)}")

    def test_newsletter_api(self):
        """Test Newsletter Subscription API"""
        print("\n=== Testing Newsletter Subscription API ===")
        
        # Test 1: Valid email subscription
        try:
            response = requests.post(
                f"{BACKEND_URL}/newsletter/subscribe",
                json={"email": self.test_email},
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "Thank you for subscribing" in data.get("message", ""):
                    self.log_result("newsletter_api", "Valid email subscription", True, 
                                  f"Status: {response.status_code}, Response: {data}")
                else:
                    self.log_result("newsletter_api", "Valid email subscription", False, 
                                  f"Unexpected response format: {data}")
            else:
                self.log_result("newsletter_api", "Valid email subscription", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("newsletter_api", "Valid email subscription", False, f"Exception: {str(e)}")

        # Test 2: Duplicate email (should return error)
        try:
            response = requests.post(
                f"{BACKEND_URL}/newsletter/subscribe",
                json={"email": self.test_email},
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 400:
                data = response.json()
                if "already subscribed" in data.get("detail", "").lower():
                    self.log_result("newsletter_api", "Duplicate email rejection", True, 
                                  f"Status: {response.status_code}, Response: {data}")
                else:
                    self.log_result("newsletter_api", "Duplicate email rejection", False, 
                                  f"Wrong error message: {data}")
            else:
                self.log_result("newsletter_api", "Duplicate email rejection", False, 
                              f"Expected 400, got {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("newsletter_api", "Duplicate email rejection", False, f"Exception: {str(e)}")

        # Test 3: Invalid email format
        try:
            response = requests.post(
                f"{BACKEND_URL}/newsletter/subscribe",
                json={"email": "invalid-email"},
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 422:  # FastAPI validation error
                self.log_result("newsletter_api", "Invalid email format rejection", True, 
                              f"Status: {response.status_code}, Validation error returned")
            else:
                self.log_result("newsletter_api", "Invalid email format rejection", False, 
                              f"Expected 422, got {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("newsletter_api", "Invalid email format rejection", False, f"Exception: {str(e)}")

        # Test 4: GET /api/newsletter/subscribers
        try:
            response = requests.get(f"{BACKEND_URL}/newsletter/subscribers", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "count" in data and "subscribers" in data:
                    self.log_result("newsletter_api", "Get newsletter subscribers", True, 
                                  f"Status: {response.status_code}, Count: {data['count']}")
                else:
                    self.log_result("newsletter_api", "Get newsletter subscribers", False, 
                                  f"Unexpected response format: {data}")
            else:
                self.log_result("newsletter_api", "Get newsletter subscribers", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("newsletter_api", "Get newsletter subscribers", False, f"Exception: {str(e)}")

    def test_contact_api(self):
        """Test Contact Form API"""
        print("\n=== Testing Contact Form API ===")
        
        # Test 1: Valid contact form submission
        contact_data = {
            "name": "Emma Rodriguez",
            "email": "emma.rodriguez@example.com",
            "subject": "Wedding Gift Collection Inquiry",
            "message": "Hello! I'm planning a wedding and would love to create a custom gift collection for my bridesmaids. Could you help me design something special with personalized touches?"
        }
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/contact",
                json=contact_data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "Thank you for contacting us" in data.get("message", ""):
                    self.log_result("contact_api", "Valid contact form submission", True, 
                                  f"Status: {response.status_code}, Response: {data}")
                else:
                    self.log_result("contact_api", "Valid contact form submission", False, 
                                  f"Unexpected response format: {data}")
            else:
                self.log_result("contact_api", "Valid contact form submission", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("contact_api", "Valid contact form submission", False, f"Exception: {str(e)}")

        # Test 2: Missing required field (name)
        try:
            incomplete_data = {
                "email": "test@example.com",
                "subject": "Test Subject",
                "message": "Test message"
            }
            response = requests.post(
                f"{BACKEND_URL}/contact",
                json=incomplete_data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 422:  # FastAPI validation error
                self.log_result("contact_api", "Missing name field validation", True, 
                              f"Status: {response.status_code}, Validation error returned")
            else:
                self.log_result("contact_api", "Missing name field validation", False, 
                              f"Expected 422, got {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("contact_api", "Missing name field validation", False, f"Exception: {str(e)}")

        # Test 3: Empty required field (message)
        try:
            empty_data = {
                "name": "Test User",
                "email": "test@example.com",
                "subject": "Test Subject",
                "message": ""
            }
            response = requests.post(
                f"{BACKEND_URL}/contact",
                json=empty_data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 422:  # FastAPI validation error
                self.log_result("contact_api", "Empty message field validation", True, 
                              f"Status: {response.status_code}, Validation error returned")
            else:
                self.log_result("contact_api", "Empty message field validation", False, 
                              f"Expected 422, got {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("contact_api", "Empty message field validation", False, f"Exception: {str(e)}")

        # Test 4: Invalid email format in contact form
        try:
            invalid_email_data = {
                "name": "Test User",
                "email": "invalid-email",
                "subject": "Test Subject",
                "message": "Test message"
            }
            response = requests.post(
                f"{BACKEND_URL}/contact",
                json=invalid_email_data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 422:  # FastAPI validation error
                self.log_result("contact_api", "Invalid email format in contact form", True, 
                              f"Status: {response.status_code}, Validation error returned")
            else:
                self.log_result("contact_api", "Invalid email format in contact form", False, 
                              f"Expected 422, got {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("contact_api", "Invalid email format in contact form", False, f"Exception: {str(e)}")

        # Test 5: GET /api/contact/inquiries
        try:
            response = requests.get(f"{BACKEND_URL}/contact/inquiries", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "count" in data and "inquiries" in data:
                    self.log_result("contact_api", "Get contact inquiries", True, 
                                  f"Status: {response.status_code}, Count: {data['count']}")
                else:
                    self.log_result("contact_api", "Get contact inquiries", False, 
                                  f"Unexpected response format: {data}")
            else:
                self.log_result("contact_api", "Get contact inquiries", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("contact_api", "Get contact inquiries", False, f"Exception: {str(e)}")

    def run_all_tests(self):
        """Run all health check and API tests"""
        print(f"🚀 Starting Health Check and API Tests for Charming Creations")
        print(f"Backend URL: {BACKEND_URL}")
        print(f"Test Email: {self.test_email}")
        print(f"Focus: Health endpoints (CRITICAL for deployment), Newsletter API, Contact API")
        
        # Run tests in priority order
        self.test_health_endpoints()  # CRITICAL - Just added for deployment fix
        self.test_newsletter_api()
        self.test_contact_api()
        
        # Print summary
        print("\n" + "="*70)
        print("📊 TEST SUMMARY")
        print("="*70)
        
        total_passed = 0
        total_failed = 0
        
        for category, results in self.results.items():
            passed = results["passed"]
            failed = results["failed"]
            total_passed += passed
            total_failed += failed
            
            print(f"\n{category.upper().replace('_', ' ')}:")
            print(f"  ✅ Passed: {passed}")
            print(f"  ❌ Failed: {failed}")
            
            if results["details"]:
                for detail in results["details"]:
                    print(f"    {detail}")
        
        print(f"\n🎯 OVERALL RESULTS:")
        print(f"  ✅ Total Passed: {total_passed}")
        print(f"  ❌ Total Failed: {total_failed}")
        print(f"  📈 Success Rate: {(total_passed/(total_passed+total_failed)*100):.1f}%" if (total_passed+total_failed) > 0 else "No tests run")
        
        # Special focus on health endpoints
        health_results = self.results["health_endpoints"]
        if health_results["failed"] > 0:
            print(f"\n⚠️  CRITICAL: Health endpoint failures detected!")
            print(f"   This may cause Kubernetes deployment issues.")
        else:
            print(f"\n✅ CRITICAL: All health endpoints working correctly for Kubernetes deployment.")
        
        return total_failed == 0

if __name__ == "__main__":
    # Create tests directory if it doesn't exist
    os.makedirs("/app/backend/tests", exist_ok=True)
    
    tester = HealthAndAPITester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)