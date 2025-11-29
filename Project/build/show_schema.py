#!/usr/bin/env python3
"""
View current database schema on the MySQL server
Shows all tables, columns, and constraints
"""

import pymysql
from getpass import getpass

# Database configuration
DB_HOST = "riku.shoshin.uwaterloo.ca"
DB_NAME = "SE101_Team_18"
DB_USER = "s3sasika"
DB_PASSWORD = "password"

def show_database_schema(username, password):
    """Display current database schema"""
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            user=username,
            password=password,
            database=DB_NAME
        )
        cursor = conn.cursor()
        
        print("=" * 60)
        print(f"Database Schema: {DB_NAME}")
        print(f"Host: {DB_HOST}")
        print("=" * 60)
        
        # Show all tables
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        if not tables:
            print("\nNo tables found in database.")
            return
        
        print(f"\nTables found: {len(tables)}")
        print("-" * 60)
        
        for (table_name,) in tables:
            print(f"\n📋 Table: {table_name}")
            print("-" * 60)
            
            # Show columns
            cursor.execute(f"DESCRIBE {table_name}")
            columns = cursor.fetchall()
            
            print("\nColumns:")
            for col in columns:
                field, type_, null, key, default, extra = col
                key_str = f" [{key}]" if key else ""
                extra_str = f" {extra}" if extra else ""
                null_str = "NULL" if null == "YES" else "NOT NULL"
                print(f"  • {field}: {type_} {null_str}{key_str}{extra_str}")
            
            # Show indexes
            cursor.execute(f"SHOW INDEX FROM {table_name}")
            indexes = cursor.fetchall()
            if indexes:
                print("\nIndexes:")
                seen_indexes = set()
                for idx in indexes:
                    idx_name = idx[2]
                    if idx_name not in seen_indexes:
                        seen_indexes.add(idx_name)
                        unique = "UNIQUE" if idx[1] == 0 else ""
                        print(f"  • {idx_name} {unique}")
            
            # Show foreign keys
            cursor.execute(f"""
                SELECT 
                    CONSTRAINT_NAME,
                    COLUMN_NAME,
                    REFERENCED_TABLE_NAME,
                    REFERENCED_COLUMN_NAME
                FROM information_schema.KEY_COLUMN_USAGE
                WHERE TABLE_SCHEMA = %s
                AND TABLE_NAME = %s
                AND REFERENCED_TABLE_NAME IS NOT NULL
            """, (DB_NAME, table_name))
            fks = cursor.fetchall()
            if fks:
                print("\nForeign Keys:")
                for fk in fks:
                    print(f"  • {fk[0]}: {fk[1]} → {fk[2]}.{fk[3]}")
            
            # Show sample row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"\nRow count: {count}")
        
        print("\n" + "=" * 60)
        
        cursor.close()
        conn.close()
        
    except pymysql.Error as e:
        print(f"\n✗ Database error: {e}")
    except Exception as e:
        print(f"\n✗ Error: {e}")

def main():
    print("View Database Schema\n")
    
    use_default = input(f"Use default credentials ({DB_USER})? (yes/no): ").strip().lower()
    
    if use_default == 'yes':
        username = DB_USER
        password = DB_PASSWORD
    else:
        username = input("MySQL Username: ").strip()
        password = getpass("MySQL Password: ")
    
    print()
    show_database_schema(username, password)

if __name__ == "__main__":
    main()
