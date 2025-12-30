#!/usr/bin/env python3
"""
Backend API Testing for Charming Creations Landing Page
Tests newsletter subscription, contact form, and admin endpoints
"""

import requests
import json
import sys
from datetime import datetime

# Backend URL from frontend .env
BACKEND_URL = "https://gift-showcase-1.preview.emergentagent.com/api"

class BackendTester:
    def __init__(self):
        self.results = {
            "newsletter_api": {"passed": 0, "failed": 0, "details": []},
            "contact_api": {"passed": 0, "failed": 0, "details": []},
            "admin_api": {"passed": 0, "failed": 0, "details": []}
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

    def test_newsletter_api(self):
        """Test Newsletter Subscription API"""
        print("\n=== Testing Newsletter Subscription API ===")
        
        # Test 1: Valid email subscription
        try:
            response = requests.post(
                f"{BACKEND_URL}/newsletter/subscribe",
                json={"email": self.test_email},
                headers={"Content-Type": "application/json"}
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
                headers={"Content-Type": "application/json"}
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
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 422:  # FastAPI validation error
                self.log_result("newsletter_api", "Invalid email format rejection", True, 
                              f"Status: {response.status_code}, Validation error returned")
            else:
                self.log_result("newsletter_api", "Invalid email format rejection", False, 
                              f"Expected 422, got {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("newsletter_api", "Invalid email format rejection", False, f"Exception: {str(e)}")

    def test_contact_api(self):
        """Test Contact Form API"""
        print("\n=== Testing Contact Form API ===")
        
        # Test 1: Valid contact form submission
        contact_data = {
            "name": "Sarah Johnson",
            "email": "sarah.johnson@example.com",
            "subject": "Custom Gift Inquiry",
            "message": "I'm interested in creating a custom gift package for my mother's birthday. Could you help me with some personalized options?"
        }
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/contact",
                json=contact_data,
                headers={"Content-Type": "application/json"}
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
                headers={"Content-Type": "application/json"}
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
                headers={"Content-Type": "application/json"}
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
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 422:  # FastAPI validation error
                self.log_result("contact_api", "Invalid email format in contact form", True, 
                              f"Status: {response.status_code}, Validation error returned")
            else:
                self.log_result("contact_api", "Invalid email format in contact form", False, 
                              f"Expected 422, got {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("contact_api", "Invalid email format in contact form", False, f"Exception: {str(e)}")

    def test_admin_endpoints(self):
        """Test Admin Endpoints"""
        print("\n=== Testing Admin Endpoints ===")
        
        # Test 1: Get newsletter subscribers
        try:
            response = requests.get(f"{BACKEND_URL}/newsletter/subscribers")
            
            if response.status_code == 200:
                data = response.json()
                if "count" in data and "subscribers" in data:
                    self.log_result("admin_api", "Get newsletter subscribers", True, 
                                  f"Status: {response.status_code}, Count: {data['count']}")
                else:
                    self.log_result("admin_api", "Get newsletter subscribers", False, 
                                  f"Unexpected response format: {data}")
            else:
                self.log_result("admin_api", "Get newsletter subscribers", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("admin_api", "Get newsletter subscribers", False, f"Exception: {str(e)}")

        # Test 2: Get contact inquiries
        try:
            response = requests.get(f"{BACKEND_URL}/contact/inquiries")
            
            if response.status_code == 200:
                data = response.json()
                if "count" in data and "inquiries" in data:
                    self.log_result("admin_api", "Get contact inquiries", True, 
                                  f"Status: {response.status_code}, Count: {data['count']}")
                else:
                    self.log_result("admin_api", "Get contact inquiries", False, 
                                  f"Unexpected response format: {data}")
            else:
                self.log_result("admin_api", "Get contact inquiries", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("admin_api", "Get contact inquiries", False, f"Exception: {str(e)}")

    def run_all_tests(self):
        """Run all backend API tests"""
        print(f"🚀 Starting Backend API Tests for Charming Creations")
        print(f"Backend URL: {BACKEND_URL}")
        print(f"Test Email: {self.test_email}")
        
        self.test_newsletter_api()
        self.test_contact_api()
        self.test_admin_endpoints()
        
        # Print summary
        print("\n" + "="*60)
        print("📊 TEST SUMMARY")
        print("="*60)
        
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
        
        return total_failed == 0

if __name__ == "__main__":
    tester = BackendTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)