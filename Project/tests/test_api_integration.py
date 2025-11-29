#!/usr/bin/env python3
"""
Integration test for REST API endpoints
Tests HTTP -> SQL -> JSON response flow
"""

import sys
import os
import requests
from datetime import datetime, timedelta
import time

# Configuration
BASE_URL = "http://localhost:5000"
TEST_USER_ID = 9999

class Colors:
    """ANSI color codes for terminal output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

class APITester:
    def __init__(self, base_url):
        self.base_url = base_url
        self.test_results = []
        self.created_task_id = None
    
    def test(self, name, func):
        """Run a test and record results"""
        print(f"\nTesting: {name}")
        try:
            func()
            print(f"   {Colors.GREEN}PASS{Colors.END}")
            self.test_results.append((name, True, None))
        except AssertionError as e:
            print(f"   {Colors.RED}FAIL: {e}{Colors.END}")
            self.test_results.append((name, False, str(e)))
        except Exception as e:
            print(f"   {Colors.RED}ERROR: {e}{Colors.END}")
            self.test_results.append((name, False, str(e)))
    
    # ========== CREATE ENDPOINT TESTS ==========
    
    def test_create_task_success(self):
        """POST /tasks - Create task returns 201 with task object"""
        payload = {
            "item": "API Test Task",
            "task_type": "assignment",
            "due_date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        }
        
        response = requests.post(f"{self.base_url}/tasks", json=payload)
        
        assert response.status_code == 201, f"Expected 201, got {response.status_code}"
        
        data = response.json()
        assert "task_id" in data, "Response should include task_id"
        assert data["item"] == "API Test Task", "Item should match"
        
        self.created_task_id = data["task_id"]
        print(f"      Created task ID: {self.created_task_id}")
    
    def test_create_task_validation_error(self):
        """POST /tasks - Returns 400 when required fields missing"""
        payload = {
            "task_type": "assignment"
            # Missing 'item'
        }
        
        response = requests.post(f"{self.base_url}/tasks", json=payload)
        
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        
        data = response.json()
        assert "error" in data, "Response should include error message"
        print(f"      Correctly returned: {data['error']}")
    
    # ========== READ ENDPOINT TESTS ==========
    
    def test_get_all_tasks(self):
        """GET /tasks - Returns 200 with array of tasks"""
        response = requests.get(f"{self.base_url}/tasks")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "Response should be an array"
        print(f"      Retrieved {len(data)} tasks")
    
    def test_get_task_by_id(self):
        """GET /tasks/:id - Returns 200 with task object"""
        if not self.created_task_id:
            # Create a task first
            self.test_create_task_success()
        
        response = requests.get(f"{self.base_url}/tasks/{self.created_task_id}")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data["task_id"] == self.created_task_id, "Task ID should match"
        print(f"      Retrieved task: {data['item']}")
    
    def test_get_nonexistent_task(self):
        """GET /tasks/:id - Returns 404 for non-existent task"""
        response = requests.get(f"{self.base_url}/tasks/999999")
        
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
        
        data = response.json()
        assert "error" in data, "Response should include error message"
        print(f"      Correctly returned 404")
    
    # ========== UPDATE ENDPOINT TESTS ==========
    
    def test_update_task_success(self):
        """PUT /tasks/:id - Returns 200 with updated task"""
        if not self.created_task_id:
            self.test_create_task_success()
        
        payload = {
            "item": "Updated API Test Task",
            "completed": True
        }
        
        response = requests.put(f"{self.base_url}/tasks/{self.created_task_id}", json=payload)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data["item"] == "Updated API Test Task", "Item should be updated"
        assert data["completed"] == True, "Completed should be updated"
        print(f"      Updated task: {data['item']}")
    
    def test_update_partial_fields(self):
        """PUT /tasks/:id - Partial update only changes specified fields"""
        if not self.created_task_id:
            self.test_create_task_success()
        
        # Get current state
        response = requests.get(f"{self.base_url}/tasks/{self.created_task_id}")
        original = response.json()
        
        # Update only one field
        payload = {"item": "Partially Updated"}
        response = requests.put(f"{self.base_url}/tasks/{self.created_task_id}", json=payload)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        updated = response.json()
        assert updated["item"] == "Partially Updated", "Item should be updated"
        assert updated["task_type"] == original["task_type"], "Type should remain unchanged"
        print(f"      Partial update successful")
    
    def test_update_nonexistent_task(self):
        """PUT /tasks/:id - Returns 404 for non-existent task"""
        payload = {"item": "Should Fail"}
        response = requests.put(f"{self.base_url}/tasks/999999", json=payload)
        
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
        print(f"      Correctly returned 404")
    
    # ========== DELETE ENDPOINT TESTS ==========
    
    def test_delete_task_success(self):
        """DELETE /tasks/:id - Returns 204 and removes task"""
        # Create a task to delete
        payload = {
            "item": "Task to Delete",
            "task_type": "assignment",
            "due_date": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
        }
        response = requests.post(f"{self.base_url}/tasks", json=payload)
        task_id = response.json()["task_id"]
        
        # Delete it
        response = requests.delete(f"{self.base_url}/tasks/{task_id}")
        
        assert response.status_code == 204, f"Expected 204, got {response.status_code}"
        
        # Verify it's gone
        response = requests.get(f"{self.base_url}/tasks/{task_id}")
        assert response.status_code == 404, "Task should not exist after deletion"
        print(f"      Task {task_id} deleted successfully")
    
    def test_delete_nonexistent_task(self):
        """DELETE /tasks/:id - Returns 404 for non-existent task"""
        response = requests.delete(f"{self.base_url}/tasks/999999")
        
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
        print(f"      Correctly returned 404")
    
    # ========== RUN ALL TESTS ==========
    
    def run_all_tests(self):
        """Run all integration tests"""
        print("=" * 70)
        print("REST API Integration Tests")
        print(f"Testing: {self.base_url}")
        print("=" * 70)
        
        # Check if server is running
        try:
            response = requests.get(f"{self.base_url}/health", timeout=2)
            print(f"\n{Colors.GREEN}Server is running{Colors.END}")
        except requests.exceptions.RequestException:
            print(f"\n{Colors.RED}ERROR: Server is not running at {self.base_url}{Colors.END}")
            print("Start the server with: python -m backend.app")
            return False
        
        print("\nCREATE Endpoint Tests:")
        print("-" * 70)
        self.test("POST /tasks - Create task returns 201", self.test_create_task_success)
        self.test("POST /tasks - Returns 400 for validation errors", self.test_create_task_validation_error)
        
        print("\nREAD Endpoint Tests:")
        print("-" * 70)
        self.test("GET /tasks - List all tasks returns 200", self.test_get_all_tasks)
        self.test("GET /tasks/:id - Get task by ID returns 200", self.test_get_task_by_id)
        self.test("GET /tasks/:id - Returns 404 for non-existent task", self.test_get_nonexistent_task)
        
        print("\nUPDATE Endpoint Tests:")
        print("-" * 70)
        self.test("PUT /tasks/:id - Update task returns 200", self.test_update_task_success)
        self.test("PUT /tasks/:id - Partial update works", self.test_update_partial_fields)
        self.test("PUT /tasks/:id - Returns 404 for non-existent task", self.test_update_nonexistent_task)
        
        print("\nDELETE Endpoint Tests:")
        print("-" * 70)
        self.test("DELETE /tasks/:id - Delete task returns 204", self.test_delete_task_success)
        self.test("DELETE /tasks/:id - Returns 404 for non-existent task", self.test_delete_nonexistent_task)
        
        # Print summary
        print("\n" + "=" * 70)
        print("Test Summary")
        print("=" * 70)
        
        passed = sum(1 for _, result, _ in self.test_results if result)
        total = len(self.test_results)
        
        for name, result, error in self.test_results:
            status = f"{Colors.GREEN}PASS{Colors.END}" if result else f"{Colors.RED}FAIL{Colors.END}"
            print(f"{status}: {name}")
            if error:
                print(f"       {error}")
        
        print("\n" + "=" * 70)
        print(f"Results: {passed}/{total} tests passed")
        
        if passed == total:
            print(f"{Colors.GREEN}All API endpoints working correctly!{Colors.END}")
        else:
            print(f"{Colors.RED}{total - passed} test(s) failed{Colors.END}")
        
        print("=" * 70)
        
        return passed == total

def main():
    print("REST API Integration Test Suite\n")
    
    base_url = input(f"Server URL (default: {BASE_URL}): ").strip() or BASE_URL
    
    try:
        tester = APITester(base_url)
        success = tester.run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nFatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
