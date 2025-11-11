# SE101 Team Project: Fix My Life (FML) – Domain Model

**Purpose:** To define the key entities and their relationships within the Flask/mySQL application structure.

---

### Entities and Relationships

**Entities:**
1. **User:** Represents an authenticated user of the system.
2. **Task:** Represents a single academic deadline or item to be tracked.

**Relationships:**
*   **One-to-Many:** One **User** can have many **Tasks**. Each **Task** belongs to exactly one **User** (enforced by the `user_id` Foreign Key).

### Entity Attributes

| Entity | Attribute Name | Data Type (mySQL) | Constraints / Notes |
|:---|:---|:---|:---|
| **User** | **id** | INTEGER | **Primary Key**, Auto-Increment |
| | **username** | VARCHAR(80) | **Unique**, Used for login. |
| | **password\_hash** | VARCHAR(128) | Stores the securely hashed password. |
| **Task** | **id** | INTEGER | **Primary Key**, Auto-Increment |
| | **user\_id** | INTEGER | **Foreign Key** $\rightarrow$ `User.id` (Owner of the task). |
| | **name** | VARCHAR(255) | **Mandatory** (e.g., "Final Report Draft"). |
| | **course** | VARCHAR(100) | Optional context. |
| | **type** | VARCHAR(50) | Optional categorization (e.g., Assignment, Exam). |
| | **description** | TEXT | Optional extended notes. |
| | **due\_date** | DATETIME | Optional. Used for Countdown and Panic Meter. |
| | **status** | VARCHAR(10) | **Mandatory** (`Pending` or `Completed`). |
| | **created\_at** | DATETIME | Automatically recorded timestamp of creation. |