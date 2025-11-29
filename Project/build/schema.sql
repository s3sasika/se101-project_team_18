-- SQL Schema for To-Do App
-- Database: SE101_Team_18
-- Host: riku.shoshin.uwaterloo.ca

-- Drop tables if they exist (for clean rebuilds)
DROP TABLE IF EXISTS ToDoData;
DROP TABLE IF EXISTS Users;

-- Users Table
-- Stores user information for the To-Do App
CREATE TABLE Users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME,
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ToDoData Table (Tasks/Todos)
-- Stores all task items with relationships to users
CREATE TABLE ToDoData (
    id INT AUTO_INCREMENT PRIMARY KEY,
    userid INT NOT NULL,
    item VARCHAR(255) NOT NULL,
    type VARCHAR(50) NOT NULL,
    started DATETIME,
    due DATETIME,
    done DATETIME,
    
    -- Foreign Key Constraints
    CONSTRAINT fk_user_todo 
        FOREIGN KEY (userid) 
        REFERENCES Users(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    
    -- Indexes for performance
    INDEX idx_userid (userid),
    INDEX idx_due (due),
    INDEX idx_type (type),
    
    -- Check constraints
    CONSTRAINT chk_dates 
        CHECK (due IS NULL OR started IS NULL OR due >= started)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Comments for documentation
ALTER TABLE Users 
    COMMENT = 'Stores user accounts for the To-Do application';

ALTER TABLE ToDoData 
    COMMENT = 'Stores task items with user relationships and cascading deletes';
