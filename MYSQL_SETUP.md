# 🗄️ MySQL Setup Guide for Healthcare Management System

## Prerequisites

1. **MySQL Server** (5.7 or higher)
   - Windows: Download from [mysql.com](https://dev.mysql.com/downloads/mysql/)
   - Mac: `brew install mysql`
   - Linux: `apt-get install mysql-server` or `yum install mysql-server`

2. **MySQL Client** (Command-line access)
   - Windows: Included with MySQL installation
   - Mac/Linux: Usually included, or install via package manager

---

## 📋 Step-by-Step MySQL Setup

### Step 1: Start MySQL Server

**Windows:**
```bash
# MySQL Server should auto-start, or:
net start MySQL80  # (version may vary)
```

**Mac:**
```bash
# Start MySQL
mysql.server start
```

**Linux:**
```bash
sudo systemctl start mysql
# or
sudo service mysql start
```

### Step 2: Create Database and User

Open MySQL command line:
```bash
mysql -u root -p
# Enter password (default is empty or your set password)
```

Execute these commands:

```sql
-- Create database
CREATE DATABASE healthcare_management;

-- Create user with password
CREATE USER 'healthcare_user'@'localhost' IDENTIFIED BY 'your_secure_password_here';

-- Grant privileges
GRANT ALL PRIVILEGES ON healthcare_management.* TO 'healthcare_user'@'localhost';

-- Apply privileges
FLUSH PRIVILEGES;

-- Verify
SHOW GRANTS FOR 'healthcare_user'@'localhost';

-- Exit
EXIT;
```

### Step 3: Create .env File

In your project root, create `.env` file:

```env
DB_HOST=localhost
DB_USER=healthcare_user
DB_PASSWORD=your_secure_password_here
DB_NAME=healthcare_management
DB_PORT=3306
```

⚠️ **Important:** Never commit `.env` to Git. Add to `.gitignore`

### Step 4: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run Application

```bash
streamlit run app.py
```

The application will automatically create tables on first run.

---

## 🔐 Security Best Practices

### Create Restricted User (Recommended for Production)

```sql
-- Create a limited user without all privileges
CREATE USER 'healthcare_app'@'localhost' IDENTIFIED BY 'strong_password_123!';

-- Grant only needed privileges
GRANT SELECT, INSERT, UPDATE, DELETE ON healthcare_management.* TO 'healthcare_app'@'localhost';

-- Do NOT grant DROP, CREATE
FLUSH PRIVILEGES;
```

### Use Strong Password

```sql
-- Example of a strong password
-- Use combination of: UPPERCASE, lowercase, numbers, symbols
-- Minimum 12 characters recommended
```

---

## 📊 Database Tables Created Automatically

The application will create:

### `users` Table
```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    password TEXT NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'user',
    security_question VARCHAR(255),
    security_answer TEXT,
    verified TINYINT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

### `appointments` Table
```sql
CREATE TABLE appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    appointment_date DATE NOT NULL,
    appointment_time TIME NOT NULL,
    reason TEXT NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    notes TEXT,
    doctor_assigned VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_appointment_date (appointment_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

---

## 🧪 Test MySQL Connection

Create a test script `test_db.py`:

```python
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

try:
    connection = pymysql.connect(
        host=os.getenv('DB_HOST'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        database=os.getenv('DB_NAME'),
        port=int(os.getenv('DB_PORT'))
    )
    print("✅ MySQL Connection Successful!")
    cursor = connection.cursor()
    cursor.execute("SELECT VERSION()")
    version = cursor.fetchone()
    print(f"MySQL Version: {version}")
    connection.close()
except Exception as e:
    print(f"❌ Connection Failed: {e}")
```

Run it:
```bash
python test_db.py
```

---

## 🔍 MySQL Monitoring & Management

### Check Database Size
```sql
SELECT 
    table_name,
    ROUND(((data_length + index_length) / 1024 / 1024), 2) AS size_mb
FROM information_schema.TABLES
WHERE table_schema = 'healthcare_management'
ORDER BY (data_length + index_length) DESC;
```

### View User Accounts
```sql
SELECT User, Host FROM mysql.user;
```

### Check Active Connections
```sql
SHOW PROCESSLIST;
```

### View Table Status
```sql
SHOW TABLE STATUS FROM healthcare_management;
```

---

## 💾 Backup & Recovery

### Backup Database

```bash
# Full backup
mysqldump -u healthcare_user -p healthcare_management > backup_$(date +%Y%m%d_%H%M%S).sql

# Backup with structure only
mysqldump -u healthcare_user -p --no-data healthcare_management > structure_backup.sql

# Backup with data only
mysqldump -u healthcare_user -p --no-create-info healthcare_management > data_backup.sql
```

### Restore Database

```bash
# Restore from backup
mysql -u healthcare_user -p healthcare_management < backup_20241203_120000.sql

# Drop and recreate (WARNING: deletes all data)
mysql -u root -p -e "DROP DATABASE healthcare_management; CREATE DATABASE healthcare_management;"
mysql -u healthcare_user -p healthcare_management < backup.sql
```

---

## 🐛 Troubleshooting

### Error: "Unknown database 'healthcare_management'"

**Solution:**
```sql
-- Create database
CREATE DATABASE healthcare_management;
```

### Error: "Access denied for user"

**Solution:**
1. Verify credentials in `.env`
2. Check user exists: `SELECT User FROM mysql.user;`
3. Grant privileges again:
```sql
GRANT ALL PRIVILEGES ON healthcare_management.* TO 'healthcare_user'@'localhost';
FLUSH PRIVILEGES;
```

### Error: "Connection refused"

**Solution:**
1. Check MySQL is running: `mysql -u root -p`
2. Verify port 3306 is open
3. Check firewall settings
4. Restart MySQL server

### Error: "Table doesn't exist"

**Solution:**
The app should auto-create tables. If not:
1. Check `.env` credentials
2. Verify database connection works
3. Run app again: `streamlit run app.py`

### Error: "Lost connection to MySQL server"

**Solution:**
```bash
# Restart MySQL
# Windows: net stop MySQL80 && net start MySQL80
# Mac: mysql.server restart
# Linux: sudo systemctl restart mysql

# Or increase connection timeout in code
```

---

## 📈 Performance Optimization

### Add Indexes

Already included in schema, but for custom queries:

```sql
-- Speed up appointment searches
CREATE INDEX idx_appointments_user_status ON appointments(user_id, status);

-- Speed up date range queries
CREATE INDEX idx_appointments_date_range ON appointments(appointment_date, appointment_time);
```

### Monitor Query Performance

```sql
-- Enable slow query log
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 2;

-- View slow queries
SHOW VARIABLES LIKE 'slow_query%';
```

---

## 🌐 Remote MySQL Connection

For deploying to server with remote database:

```env
DB_HOST=your.server.ip.address
DB_USER=healthcare_user
DB_PASSWORD=your_password
DB_NAME=healthcare_management
DB_PORT=3306
```

### Allow Remote Access (MySQL Server)

⚠️ **Security Warning: Only for development!**

```sql
-- Allow specific IP
GRANT ALL PRIVILEGES ON healthcare_management.* TO 'healthcare_user'@'192.168.1.100' IDENTIFIED BY 'password';

-- Allow any IP (NOT RECOMMENDED FOR PRODUCTION)
GRANT ALL PRIVILEGES ON healthcare_management.* TO 'healthcare_user'@'%' IDENTIFIED BY 'password';

FLUSH PRIVILEGES;
```

### MySQL Server Configuration

Edit `/etc/mysql/mysql.conf.d/mysqld.cnf`:

```ini
# Allow external connections
bind-address = 0.0.0.0
# or specific IP: bind-address = 192.168.1.50
```

---

## 📊 Sample SQL Queries

### Get pending appointments with user details
```sql
SELECT 
    a.id,
    u.username,
    u.email,
    a.appointment_date,
    a.appointment_time,
    a.reason,
    a.created_at
FROM appointments a
JOIN users u ON a.user_id = u.id
WHERE a.status = 'pending'
ORDER BY a.created_at DESC;
```

### Count appointments by status
```sql
SELECT status, COUNT(*) as count
FROM appointments
GROUP BY status;
```

### Get user appointment history
```sql
SELECT * FROM appointments
WHERE user_id = 1
ORDER BY appointment_date DESC;
```

### Get today's appointments
```sql
SELECT * FROM appointments
WHERE DATE(appointment_date) = CURDATE()
ORDER BY appointment_time;
```

---

## ✅ Verification Checklist

After setup, verify:

- [ ] MySQL server is running
- [ ] Database `healthcare_management` exists
- [ ] User `healthcare_user` exists
- [ ] `.env` file created with correct credentials
- [ ] Test connection works: `python test_db.py`
- [ ] Streamlit app starts: `streamlit run app.py`
- [ ] Tables created automatically on first run
- [ ] Can signup/login successfully
- [ ] Can book appointment
- [ ] Admin can approve appointment

---

## 📞 Common MySQL Commands

```bash
# Login
mysql -u root -p

# List databases
SHOW DATABASES;

# Use database
USE healthcare_management;

# List tables
SHOW TABLES;

# Describe table
DESCRIBE users;
DESC appointments;

# Count records
SELECT COUNT(*) FROM users;
SELECT COUNT(*) FROM appointments;

# Export database
mysqldump -u root -p healthcare_management > backup.sql

# Import database
mysql -u root -p healthcare_management < backup.sql

# Backup all databases
mysqldump -u root -p --all-databases > all_databases.sql
```

---

**Last Updated:** December 2024
**MySQL Version:** 5.7+
**PyMySQL Version:** 1.1.0