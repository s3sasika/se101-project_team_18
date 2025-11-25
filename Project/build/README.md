# Database Schema and Migration

This directory contains the SQL schema definition and migration scripts for the To-Do App.

## Files

### `schema.sql`
Complete SQL schema definition including:
- **Users table**: Stores user accounts with unique usernames
- **ToDoData table**: Stores tasks/todos with foreign key relationship to Users
- **Primary keys**: Auto-incrementing IDs for both tables
- **Foreign key constraints**: `userid` in ToDoData references Users(id) with CASCADE DELETE
- **Indexes**: Performance indexes on userid, due date, and type
- **Check constraints**: Validates date logic (due >= started)

### `migration.py`
Python script to apply the schema to the MySQL database:
```bash
python migration.py
```
- Connects to the database
- Reads and executes schema.sql
- Supports dry-run mode for testing
- Validates table creation

### `test_constraints.py`
Automated test suite to validate all database constraints:
```bash
python test_constraints.py
```

Tests include:
- ✓ Primary key constraints (auto-increment IDs)
- ✓ Unique constraint on username
- ✓ Foreign key constraint (prevents orphaned todos)
- ✓ Cascading delete (deleting user removes all their todos)
- ✓ Check constraints on dates
- ✓ Index creation verification

## Usage

### To view the schema:
```bash
cat schema.sql
```

### To apply the schema (rebuilds database):
```bash
python migration.py
# Choose 'yes' when prompted
```

### To test constraints:
```bash
python test_constraints.py
```

## Database Configuration

- **Host**: riku.shoshin.uwaterloo.ca
- **Database**: SE101_Team_18
- **Engine**: InnoDB with utf8mb4 charset

## Acceptance Criteria Status

**Creating tables**: Users and ToDoData tables defined  
**Primary keys**: Auto-incrementing IDs on both tables  
**Foreign keys**: ToDoData.userid → Users.id  
**Constraints**: Unique username, date validation  
**Cascading delete**: ON DELETE CASCADE for user → todos  
**Migration script**: `migration.py` applies schema  
**Database builds cleanly**: Migration script validates setup  
**Constraints validate**: `test_constraints.py` runs test inserts
