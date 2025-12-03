import pymysql
from pymysql import cursors
import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

class DatabaseManager:
    """MySQL Database Manager using PyMySQL"""
    
    @staticmethod
    def get_connection():
        """Get MySQL database connection"""
        try:
            connection = pymysql.connect(
                host=os.getenv('DB_HOST', 'localhost'),
                user=os.getenv('DB_USER', 'root'),
                password=os.getenv('DB_PASSWORD', ''),
                database=os.getenv('DB_NAME', 'healthcare_management'),
                port=int(os.getenv('DB_PORT', 3306)),
                charset='utf8mb4',
                cursorclass=cursors.DictCursor
            )
            return connection
        except pymysql.Error as e:
            print(f"Database connection error: {e}")
            raise
    
    @staticmethod
    def initialize_db():
        """Initialize MySQL database with required tables"""
        connection = DatabaseManager.get_connection()
        try:
            cursor = connection.cursor()
            
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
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
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            
            # Create appointments table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS appointments (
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
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            
            connection.commit()
            print("✅ Database tables initialized successfully")
        except pymysql.Error as e:
            print(f"Error initializing database: {e}")
            connection.rollback()
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def create_appointment(user_id: int, date: str, time: str, reason: str) -> bool:
        """Create new appointment request"""
        connection = DatabaseManager.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                INSERT INTO appointments (user_id, appointment_date, appointment_time, reason, status)
                VALUES (%s, %s, %s, %s, 'pending')
            """, (user_id, date, time, reason))
            connection.commit()
            return True
        except pymysql.Error as e:
            print(f"Error creating appointment: {e}")
            connection.rollback()
            return False
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def get_pending_appointments():
        """Get all pending appointment requests"""
        connection = DatabaseManager.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT a.id, a.user_id, u.username, u.email, a.appointment_date, 
                       a.appointment_time, a.reason, a.status, a.created_at
                FROM appointments a
                JOIN users u ON a.user_id = u.id
                WHERE a.status = 'pending'
                ORDER BY a.created_at DESC
            """)
            results = cursor.fetchall()
            return results if results else []
        except pymysql.Error as e:
            print(f"Error fetching pending appointments: {e}")
            return []
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def get_all_appointments():
        """Get all appointments"""
        connection = DatabaseManager.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT a.id, a.user_id, u.username, u.email, a.appointment_date, 
                       a.appointment_time, a.reason, a.status, a.doctor_assigned, a.created_at
                FROM appointments a
                JOIN users u ON a.user_id = u.id
                ORDER BY a.created_at DESC
            """)
            results = cursor.fetchall()
            return results if results else []
        except pymysql.Error as e:
            print(f"Error fetching appointments: {e}")
            return []
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def get_user_appointments(user_id: int):
        """Get user's appointments"""
        connection = DatabaseManager.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT * FROM appointments
                WHERE user_id = %s
                ORDER BY appointment_date DESC, appointment_time DESC
            """, (user_id,))
            results = cursor.fetchall()
            return results if results else []
        except pymysql.Error as e:
            print(f"Error fetching user appointments: {e}")
            return []
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def approve_appointment(appointment_id: int, doctor: str = "Dr. Not Assigned") -> bool:
        """Approve appointment"""
        connection = DatabaseManager.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                UPDATE appointments SET status = 'approved', doctor_assigned = %s
                WHERE id = %s
            """, (doctor, appointment_id))
            connection.commit()
            return True
        except pymysql.Error as e:
            print(f"Error approving appointment: {e}")
            connection.rollback()
            return False
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def reject_appointment(appointment_id: int) -> bool:
        """Reject appointment"""
        connection = DatabaseManager.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                UPDATE appointments SET status = 'rejected'
                WHERE id = %s
            """, (appointment_id,))
            connection.commit()
            return True
        except pymysql.Error as e:
            print(f"Error rejecting appointment: {e}")
            connection.rollback()
            return False
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def get_appointment_stats():
        """Get appointment statistics"""
        connection = DatabaseManager.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT 
                    COUNT(CASE WHEN status = 'pending' THEN 1 END) as pending,
                    COUNT(CASE WHEN status = 'approved' THEN 1 END) as approved,
                    COUNT(CASE WHEN status = 'rejected' THEN 1 END) as rejected,
                    COUNT(*) as total
                FROM appointments
            """)
            result = cursor.fetchone()
            return result if result else {'pending': 0, 'approved': 0, 'rejected': 0, 'total': 0}
        except pymysql.Error as e:
            print(f"Error fetching stats: {e}")
            return {'pending': 0, 'approved': 0, 'rejected': 0, 'total': 0}
        finally:
            cursor.close()
            connection.close()