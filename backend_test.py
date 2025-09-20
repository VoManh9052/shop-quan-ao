import requests
import sys
import json
from datetime import datetime
import uuid

class FashionHubAPITester:
    def __init__(self, base_url="https://fashionhub-42.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.admin_token = None
        self.customer_token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.created_product_id = None
        self.created_order_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None, auth_token=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}" if not endpoint.startswith('http') else endpoint
        test_headers = {'Content-Type': 'application/json'}
        
        if headers:
            test_headers.update(headers)
        
        if auth_token:
            test_headers['Authorization'] = f'Bearer {auth_token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, dict) and len(str(response_data)) < 200:
                        print(f"   Response: {response_data}")
                except:
                    pass
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Response text: {response.text[:200]}")

            return success, response.json() if response.content else {}

        except requests.exceptions.RequestException as e:
            print(f"❌ Failed - Network Error: {str(e)}")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_admin_login(self):
        """Test admin login"""
        success, response = self.run_test(
            "Admin Login",
            "POST",
            "auth/login",
            200,
            data={"email": "admin@fashionhub.com", "password": "123"}
        )
        if success and 'access_token' in response:
            self.admin_token = response['access_token']
            print(f"   Admin token obtained: {self.admin_token[:20]}...")
            return True
        return False

    def test_customer_registration(self):
        """Test customer registration"""
        test_email = f"test_customer_{datetime.now().strftime('%H%M%S')}@test.com"
        success, response = self.run_test(
            "Customer Registration",
            "POST",
            "auth/register",
            200,
            data={
                "email": test_email,
                "password": "TestPass123!",
                "full_name": "Test Customer",
                "phone": "1234567890",
                "address": "123 Test Street"
            }
        )
        if success and 'access_token' in response:
            self.customer_token = response['access_token']
            print(f"   Customer token obtained: {self.customer_token[:20]}...")
            return True
        return False

    def test_customer_login(self):
        """Test customer login with existing account"""
        # Don't override customer_token, just test login functionality
        success, response = self.run_test(
            "Customer Login",
            "POST",
            "auth/login",
            200,
            data={"email": "admin@fashionhub.com", "password": "123"}  # Using admin for simplicity
        )
        return success

    def test_get_current_user(self):
        """Test get current user endpoint"""
        if not self.admin_token:
            print("❌ Skipping - No admin token available")
            return False
        
        success, response = self.run_test(
            "Get Current User",
            "GET",
            "auth/me",
            200,
            auth_token=self.admin_token
        )
        return success

    def test_get_products(self):
        """Test get all products"""
        success, response = self.run_test(
            "Get All Products",
            "GET",
            "products",
            200
        )
        return success

    def test_get_featured_products(self):
        """Test get featured products"""
        success, response = self.run_test(
            "Get Featured Products",
            "GET",
            "products?featured=true",
            200
        )
        return success

    def test_create_product(self):
        """Test create product (admin only)"""
        if not self.admin_token:
            print("❌ Skipping - No admin token available")
            return False

        product_data = {
            "name": "Test Fashion Item",
            "description": "A beautiful test fashion item",
            "price": 99.99,
            "category": "clothing",
            "sizes": ["S", "M", "L"],
            "colors": ["Red", "Blue"],
            "images": ["https://example.com/image1.jpg"],
            "stock": 10,
            "featured": True
        }

        success, response = self.run_test(
            "Create Product",
            "POST",
            "products",
            200,
            data=product_data,
            auth_token=self.admin_token
        )
        
        if success and 'id' in response:
            self.created_product_id = response['id']
            print(f"   Created product ID: {self.created_product_id}")
        
        return success

    def test_get_single_product(self):
        """Test get single product"""
        if not self.created_product_id:
            print("❌ Skipping - No product ID available")
            return False

        success, response = self.run_test(
            "Get Single Product",
            "GET",
            f"products/{self.created_product_id}",
            200
        )
        return success

    def test_update_product(self):
        """Test update product (admin only)"""
        if not self.admin_token or not self.created_product_id:
            print("❌ Skipping - No admin token or product ID available")
            return False

        update_data = {
            "name": "Updated Test Fashion Item",
            "description": "An updated beautiful test fashion item",
            "price": 129.99,
            "category": "clothing",
            "sizes": ["S", "M", "L", "XL"],
            "colors": ["Red", "Blue", "Green"],
            "images": ["https://example.com/image1.jpg", "https://example.com/image2.jpg"],
            "stock": 15,
            "featured": False
        }

        success, response = self.run_test(
            "Update Product",
            "PUT",
            f"products/{self.created_product_id}",
            200,
            data=update_data,
            auth_token=self.admin_token
        )
        return success

    def test_wishlist_operations(self):
        """Test wishlist add/get/remove operations"""
        if not self.customer_token or not self.created_product_id:
            print("❌ Skipping wishlist tests - No customer token or product ID available")
            return False

        # Add to wishlist
        success1, _ = self.run_test(
            "Add to Wishlist",
            "POST",
            f"wishlist/{self.created_product_id}",
            200,
            auth_token=self.customer_token
        )

        # Get wishlist
        success2, _ = self.run_test(
            "Get Wishlist",
            "GET",
            "wishlist",
            200,
            auth_token=self.customer_token
        )

        # Remove from wishlist
        success3, _ = self.run_test(
            "Remove from Wishlist",
            "DELETE",
            f"wishlist/{self.created_product_id}",
            200,
            auth_token=self.customer_token
        )

        return success1 and success2 and success3

    def test_create_order(self):
        """Test create order"""
        if not self.customer_token or not self.created_product_id:
            print("❌ Skipping - No customer token or product ID available")
            return False

        order_data = {
            "items": [
                {
                    "product_id": self.created_product_id,
                    "name": "Test Fashion Item",
                    "price": 99.99,
                    "quantity": 2,
                    "size": "M",
                    "color": "Red"
                }
            ],
            "shipping_address": "123 Test Street, Test City",
            "payment_method": "credit_card"
        }

        success, response = self.run_test(
            "Create Order",
            "POST",
            "orders",
            200,
            data=order_data,
            auth_token=self.customer_token
        )
        
        if success and 'id' in response:
            self.created_order_id = response['id']
            print(f"   Created order ID: {self.created_order_id}")
        
        return success

    def test_get_orders(self):
        """Test get orders"""
        if not self.customer_token:
            print("❌ Skipping - No customer token available")
            return False

        success, response = self.run_test(
            "Get Orders",
            "GET",
            "orders",
            200,
            auth_token=self.customer_token
        )
        return success

    def test_update_order_status(self):
        """Test update order status (admin only)"""
        if not self.admin_token or not self.created_order_id:
            print("❌ Skipping - No admin token or order ID available")
            return False

        success, response = self.run_test(
            "Update Order Status",
            "PUT",
            f"orders/{self.created_order_id}/status?status=confirmed",
            200,
            auth_token=self.admin_token
        )
        return success

    def test_chat_endpoint(self):
        """Test AI chatbot endpoint"""
        chat_data = {
            "message": "Hello, I need help with my order",
            "session_id": str(uuid.uuid4())
        }

        success, response = self.run_test(
            "AI Chat",
            "POST",
            "chat",
            200,
            data=chat_data
        )
        return success

    def test_promotion_validation(self):
        """Test promotion validation"""
        success, response = self.run_test(
            "Validate Promotion",
            "POST",
            "promotions/validate?code=TESTCODE&total_amount=100",
            404  # Expecting 404 since we don't have test promotions
        )
        # 404 is expected for non-existent promotion code
        return success

    def test_admin_stats(self):
        """Test admin statistics endpoint"""
        if not self.admin_token:
            print("❌ Skipping - No admin token available")
            return False

        success, response = self.run_test(
            "Admin Statistics",
            "GET",
            "admin/stats",
            200,
            auth_token=self.admin_token
        )
        return success

    def test_delete_product(self):
        """Test delete product (admin only) - Run last to clean up"""
        if not self.admin_token or not self.created_product_id:
            print("❌ Skipping - No admin token or product ID available")
            return False

        success, response = self.run_test(
            "Delete Product",
            "DELETE",
            f"products/{self.created_product_id}",
            200,
            auth_token=self.admin_token
        )
        return success

def main():
    print("🚀 Starting FashionHub API Testing...")
    print("=" * 50)
    
    tester = FashionHubAPITester()
    
    # Authentication Tests
    print("\n📋 AUTHENTICATION TESTS")
    print("-" * 30)
    tester.test_admin_login()
    tester.test_customer_registration()
    tester.test_customer_login()
    tester.test_get_current_user()
    
    # Product Tests
    print("\n📦 PRODUCT TESTS")
    print("-" * 30)
    tester.test_get_products()
    tester.test_get_featured_products()
    tester.test_create_product()
    tester.test_get_single_product()
    tester.test_update_product()
    
    # Wishlist Tests
    print("\n❤️ WISHLIST TESTS")
    print("-" * 30)
    tester.test_wishlist_operations()
    
    # Order Tests
    print("\n🛒 ORDER TESTS")
    print("-" * 30)
    tester.test_create_order()
    tester.test_get_orders()
    tester.test_update_order_status()
    
    # Additional Features
    print("\n🤖 ADDITIONAL FEATURES")
    print("-" * 30)
    tester.test_chat_endpoint()
    tester.test_promotion_validation()
    tester.test_admin_stats()
    
    # Cleanup
    print("\n🧹 CLEANUP")
    print("-" * 30)
    tester.test_delete_product()
    
    # Final Results
    print("\n" + "=" * 50)
    print(f"📊 FINAL RESULTS: {tester.tests_passed}/{tester.tests_run} tests passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed! Backend API is working correctly.")
        return 0
    else:
        failed_tests = tester.tests_run - tester.tests_passed
        print(f"⚠️  {failed_tests} test(s) failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())