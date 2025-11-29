#!/usr/bin/env python3
"""
Initial Migration Script for To-Do App Database
Reads schema.sql and applies it to the MySQL database
"""

import pymysql
import sys
import os
from getpass import getpass

# Database configuration
DB_HOST = "riku.shoshin.uwaterloo.ca"
DB_NAME = "SE101_Team_18"
DB_USER = "s3sasika"
DB_PASSWORD = "password"

def read_schema_file():
    """Read the schema.sql file"""
    schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
    with open(schema_path, 'r', encoding='utf-8') as f:
        return f.read()

def run_migration(username, password, dry_run=False):
    """
    Execute the migration script
    
    Args:
        username: MySQL username
        password: MySQL password
        dry_run: If True, only validate connection without making changes
    """
    print(f"Connecting to {DB_HOST}/{DB_NAME}...")
    
    try:
        # Connect to database
        conn = pymysql.connect(
            host=DB_HOST,
            user=username,
            password=password,
            database=DB_NAME,
            autocommit=False
        )
        
        print("✓ Connected successfully")
        
        if dry_run:
            print("\n[DRY RUN MODE] - No changes will be made")
            conn.close()
            return True
        
        # Read schema
        schema_sql = read_schema_file()
        print("\n✓ Schema file loaded")
        
        # Execute migration
        cursor = conn.cursor()
        
        # Split statements and execute - handle multi-line statements properly
        # Remove all comments first
        lines = []
        for line in schema_sql.split('\n'):
            # Remove SQL comments
            if not line.strip().startswith('--'):
                lines.append(line)
        clean_sql = '\n'.join(lines)
        
        # Split by semicolon and filter empty
        statements = [stmt.strip() for stmt in clean_sql.split(';') if stmt.strip()]
        
        print(f"\nExecuting {len(statements)} SQL statements...")
        
        for i, statement in enumerate(statements, 1):
            if statement:
                try:
                    # Show what we're executing
                    first_line = statement.split('\n')[0][:60]
                    print(f"  [{i}/{len(statements)}] {first_line}...")
                    cursor.execute(statement)
                    print(f"  [{i}/{len(statements)}] ✓")
                except pymysql.Error as e:
                    print(f"  [{i}/{len(statements)}] ✗ Error: {e}")
                    print(f"  Statement was: {statement[:200]}")
                    conn.rollback()
                    raise
        
        conn.commit()
        print("\n✓ Migration completed successfully")
        
        # Verify tables exist
        cursor.execute("SHOW TABLES")
        tables = [row[0] for row in cursor.fetchall()]
        print(f"\n✓ Tables created: {', '.join(tables)}")
        
        cursor.close()
        conn.close()
        return True
        
    except pymysql.Error as e:
        print(f"\n✗ Database error: {e}")
        return False
    except FileNotFoundError:
        print("\n✗ Error: schema.sql file not found")
        return False
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        return False

def main():
    print("=" * 60)
    print("To-Do App - Database Migration Script")
    print("=" * 60)
    print()
    
    # Use default credentials (or prompt to override)
    use_default = input(f"Use default credentials ({DB_USER})? (yes/no): ").strip().lower()
    
    if use_default == 'yes':
        username = DB_USER
        password = DB_PASSWORD
    else:
        username = input("MySQL Username: ").strip()
        password = getpass("MySQL Password: ")
    
    print()
    choice = input("Run migration? (yes/no/dry-run): ").strip().lower()
    
    if choice == 'dry-run':
        success = run_migration(username, password, dry_run=True)
    elif choice == 'yes':
        confirm = input("\n⚠️  This will DROP and recreate tables. Continue? (yes/no): ").strip().lower()
        if confirm == 'yes':
            success = run_migration(username, password, dry_run=False)
        else:
            print("Migration cancelled")
            return
    else:
        print("Migration cancelled")
        return
    
    if success:
        print("\n" + "=" * 60)
        print("✓ Migration completed")
        print("=" * 60)
        sys.exit(0)
    else:
        print("\n" + "=" * 60)
        print("✗ Migration failed")
        print("=" * 60)
        sys.exit(1)

if __name__ == "__main__":
    main()
