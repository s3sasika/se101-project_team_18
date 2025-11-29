#!/usr/bin/env python3
"""
Test suite for CRUD operations
Tests Create, Read, Update, Delete functionality with all acceptance criteria
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from backend.database import init_db
from backend.stores.task_store import TaskStore, ValidationError
from datetime import datetime, timedelta

class CRUDTester:
    def __init__(self):
        # Initialize database connection
        init_db("s3sasika", "password")
        self.test_user_id = 9999  # Use high ID to avoid conflicts
        self.test_results = []
        self._setup_test_user()
    
    def _setup_test_user(self):
        """Create test user in Users table"""
        from backend.database import db
        with db.cursor() as cur:
            try:
                cur.execute("""
                    INSERT INTO Users (id, username) 
                    VALUES (%s, %s)
                    ON DUPLICATE KEY UPDATE username = username
                """, (self.test_user_id, f'test_user_{self.test_user_id}'))
            except:
                pass  # User might already exist
    
    def cleanup(self):
        """Remove test data"""
        from backend.database import db
        try:
            with db.cursor() as cur:
                # Delete test tasks
                cur.execute("DELETE FROM ToDoData WHERE userid = %s", (self.test_user_id,))
                # Note: Don't delete the test user - we'll reuse it
        except:
            pass
    
    def test(self, name, func):
        """Run a test and record results"""
        print(f"\nTesting: {name}")
        try:
            func()
            print(f"   PASS")
            self.test_results.append((name, True, None))
        except AssertionError as e:
            print(f"   FAIL: {e}")
            self.test_results.append((name, False, str(e)))
        except Exception as e:
            print(f"   ERROR: {e}")
            self.test_results.append((name, False, str(e)))
    
    # ========== CREATE TESTS ==========
    
    def test_create_basic(self):
        """Create: Insert new to-do and return metadata with ID"""
        payload = {
            "item": "Test Task",
            "task_type": "assignment",
            "due_date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        }
        
        task = TaskStore.create(self.test_user_id, payload)
        
        assert task is not None, "Task should be created"
        assert task.task_id is not None, "Task should have auto-generated ID"
        assert task.item == "Test Task", "Task item should match"
        assert task.user_id == self.test_user_id, "User ID should match"
        print(f"      Created task ID: {task.task_id}")
    
    def test_create_missing_item(self):
        """Create: Throw error when required field 'item' is missing"""
        payload = {
            "task_type": "assignment",
            "due_date": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
        }
        
        try:
            TaskStore.create(self.test_user_id, payload)
            raise AssertionError("Should have raised ValidationError for missing item")
        except ValidationError as e:
            assert "item" in str(e).lower(), "Error should mention 'item'"
            print(f"      Correctly raised: {e}")
    
    def test_create_missing_user_id(self):
        """Create: Throw error when user_id is missing"""
        payload = {
            "item": "Test Task",
            "task_type": "assignment"
        }
        
        try:
            TaskStore.create(None, payload)
            raise AssertionError("Should have raised ValidationError for missing user_id")
        except ValidationError as e:
            assert "user_id" in str(e).lower(), "Error should mention 'user_id'"
            print(f"      Correctly raised: {e}")
    
    # ========== READ TESTS ==========
    
    def test_read_existing(self):
        """Read: Return correct to-do object when ID exists"""
        # First create a task
        payload = {
            "item": "Read Test Task",
            "task_type": "exam",
            "due_date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        }
        created = TaskStore.create(self.test_user_id, payload)
        
        # Now read it back
        task = TaskStore.get(created.task_id, self.test_user_id)
        
        assert task is not None, "Task should be found"
        assert task.task_id == created.task_id, "Task ID should match"
        assert task.item == "Read Test Task", "Task item should match"
        print(f"      Retrieved task ID: {task.task_id}")
    
    def test_read_unauthorized(self):
        """Read: Return None for unauthorized access (wrong user)"""
        # Create task for test user
        payload = {
            "item": "Private Task",
            "task_type": "assignment",
            "due_date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        }
        created = TaskStore.create(self.test_user_id, payload)
        
        # Try to read with different user_id
        task = TaskStore.get(created.task_id, 88888)
        
        assert task is None, "Should not return task for different user"
        print(f"      Correctly rejected unauthorized access")
    
    def test_read_nonexistent(self):
        """Read: Return None when ID doesn't exist"""
        task = TaskStore.get(999999, self.test_user_id)
        
        assert task is None, "Should return None for non-existent ID"
        print(f"      Correctly returned None for non-existent task")
    
    # ========== UPDATE TESTS ==========
    
    def test_update_partial(self):
        """Update: Only update fields provided (partial update)"""
        # Create task
        payload = {
            "item": "Original Title",
            "task_type": "assignment",
            "due_date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        }
        created = TaskStore.create(self.test_user_id, payload)
        
        # Update only the title
        update_payload = {"item": "Updated Title"}
        updated = TaskStore.update(created.task_id, self.test_user_id, update_payload)
        
        assert updated is not None, "Update should succeed"
        assert updated.item == "Updated Title", "Title should be updated"
        assert updated.task_type == "assignment", "Type should remain unchanged"
        print(f"      Partial update successful: '{created.item}' → '{updated.item}'")
    
    def test_update_unauthorized(self):
        """Update: User cannot update someone else's to-do"""
        # Create task for test user
        payload = {
            "item": "My Task",
            "task_type": "assignment",
            "due_date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        }
        created = TaskStore.create(self.test_user_id, payload)
        
        # Try to update with different user_id
        update_payload = {"item": "Hacked Task"}
        updated = TaskStore.update(created.task_id, 88888, update_payload)
        
        assert updated is None, "Should not allow update by different user"
        
        # Verify original task unchanged
        original = TaskStore.get(created.task_id, self.test_user_id)
        assert original.item == "My Task", "Task should remain unchanged"
        print(f"      Correctly rejected unauthorized update")
    
    def test_update_multiple_fields(self):
        """Update: Update multiple fields at once"""
        # Create task
        payload = {
            "item": "Original",
            "task_type": "assignment",
            "due_date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S"),
            "completed": False
        }
        created = TaskStore.create(self.test_user_id, payload)
        
        # Update multiple fields
        update_payload = {
            "item": "Updated Title",
            "task_type": "exam",
            "completed": True
        }
        updated = TaskStore.update(created.task_id, self.test_user_id, update_payload)
        
        assert updated.item == "Updated Title", "Title should be updated"
        assert updated.task_type == "exam", "Type should be updated"
        assert updated.completed == True, "Completed should be updated"
        print(f"      Multiple fields updated successfully")
    
    # ========== DELETE TESTS ==========
    
    def test_delete_existing(self):
        """Delete: Row removed and cannot be fetched afterward"""
        # Create task
        payload = {
            "item": "Task to Delete",
            "task_type": "assignment",
            "due_date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        }
        created = TaskStore.create(self.test_user_id, payload)
        task_id = created.task_id
        
        # Delete it
        result = TaskStore.delete(task_id, self.test_user_id)
        
        assert result == True, "Delete should return True"
        
        # Verify cannot be fetched
        task = TaskStore.get(task_id, self.test_user_id)
        assert task is None, "Task should not exist after deletion"
        print(f"      Task {task_id} deleted and verified removed")
    
    def test_delete_unauthorized(self):
        """Delete: Only owner can delete (user_id check enforced)"""
        # Create task for test user
        payload = {
            "item": "Protected Task",
            "task_type": "assignment",
            "due_date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        }
        created = TaskStore.create(self.test_user_id, payload)
        
        # Try to delete with different user_id
        result = TaskStore.delete(created.task_id, 88888)
        
        assert result == False, "Delete should return False for unauthorized user"
        
        # Verify task still exists
        task = TaskStore.get(created.task_id, self.test_user_id)
        assert task is not None, "Task should still exist"
        print(f"      Correctly rejected unauthorized delete")
    
    def test_delete_nonexistent(self):
        """Delete: Safe behavior when ID doesn't exist (no SQL error)"""
        result = TaskStore.delete(999999, self.test_user_id)
        
        assert result == False, "Delete should return False for non-existent ID"
        print(f"      Safe delete of non-existent task (no error)")
    
    def run_all_tests(self):
        """Run all CRUD tests"""
        print("=" * 70)
        print("CRUD Operations Test Suite")
        print("=" * 70)
        
        self.cleanup()
        
        print("\nCREATE Tests:")
        print("-" * 70)
        self.test("Create basic task with all fields", self.test_create_basic)
        self.test("Create throws error for missing 'item'", self.test_create_missing_item)
        self.test("Create throws error for missing 'user_id'", self.test_create_missing_user_id)
        
        print("\nREAD Tests:")
        print("-" * 70)
        self.test("Read returns correct task when ID exists", self.test_read_existing)
        self.test("Read rejects unauthorized access", self.test_read_unauthorized)
        self.test("Read returns None for non-existent ID", self.test_read_nonexistent)
        
        print("\nUPDATE Tests:")
        print("-" * 70)
        self.test("Update partial fields only", self.test_update_partial)
        self.test("Update rejects unauthorized user", self.test_update_unauthorized)
        self.test("Update multiple fields at once", self.test_update_multiple_fields)
        
        print("\nDELETE Tests:")
        print("-" * 70)
        self.test("Delete removes row completely", self.test_delete_existing)
        self.test("Delete rejects unauthorized user", self.test_delete_unauthorized)
        self.test("Delete handles non-existent ID safely", self.test_delete_nonexistent)
        
        self.cleanup()
        
        # Print summary
        print("\n" + "=" * 70)
        print("Test Summary")
        print("=" * 70)
        
        passed = sum(1 for _, result, _ in self.test_results if result)
        total = len(self.test_results)
        
        for name, result, error in self.test_results:
            status = "PASS" if result else "FAIL"
            print(f"{status}: {name}")
            if error:
                print(f"       {error}")
        
        print("\n" + "=" * 70)
        print(f"Results: {passed}/{total} tests passed")
        
        if passed == total:
            print("All CRUD operations working correctly!")
        else:
            print(f"{total - passed} test(s) failed")
        
        print("=" * 70)
        
        return passed == total

def main():
    try:
        tester = CRUDTester()
        success = tester.run_all_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\nFatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
