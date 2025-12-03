import bcrypt
import pymysql
from pymysql import cursors
import os
from dotenv import load_dotenv
from typing import Optional, Dict

# Load environment variables
load_dotenv()

class AuthManager:
    """Authentication Manager for MySQL"""
    
    @staticmethod
    def get_connection():
        """Get MySQL database connection"""
        return pymysql.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            database=os.getenv('DB_NAME', 'healthcare_management'),
            port=int(os.getenv('DB_PORT', 3306)),
            charset='utf8mb4',
            cursorclass=cursors.DictCursor
        )
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using bcrypt"""
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    
    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode(), hashed.encode())
    
    @staticmethod
    def get_user(username: str) -> Optional[Dict]:
        """Get user from database by username"""
        connection = AuthManager.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()
            return user
        except pymysql.Error as e:
            print(f"Error fetching user: {e}")
            return None
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[Dict]:
        """Get user by ID from database"""
        connection = AuthManager.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            user = cursor.fetchone()
            return user
        except pymysql.Error as e:
            print(f"Error fetching user by ID: {e}")
            return None
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def create_user(username: str, password: str, email: str, role: str, 
                   security_question: str, security_answer: str) -> bool:
        """Create new user in database"""
        connection = AuthManager.get_connection()
        try:
            cursor = connection.cursor()
            hashed_pwd = AuthManager.hash_password(password)
            hashed_answer = AuthManager.hash_password(security_answer)
            
            cursor.execute("""
                INSERT INTO users (username, password, email, role, security_question, security_answer, verified)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (username, hashed_pwd, email, role, security_question, hashed_answer, 0))
            
            connection.commit()
            return True
        except pymysql.IntegrityError as e:
            print(f"User already exists: {e}")
            connection.rollback()
            return False
        except pymysql.Error as e:
            print(f"Error creating user: {e}")
            connection.rollback()
            return False
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def verify_security_answer(username: str, answer: str) -> bool:
        """Verify security answer"""
        user = AuthManager.get_user(username)
        if user:
            return AuthManager.verify_password(answer, user['security_answer'])
        return False
    
    @staticmethod
    def reset_password(username: str, new_password: str) -> bool:
        """Reset user password"""
        connection = AuthManager.get_connection()
        try:
            cursor = connection.cursor()
            hashed_pwd = AuthManager.hash_password(new_password)
            cursor.execute("""
                UPDATE users SET password = %s WHERE username = %s
            """, (hashed_pwd, username))
            connection.commit()
            return True
        except pymysql.Error as e:
            print(f"Error resetting password: {e}")
            connection.rollback()
            return False
        finally:
            cursor.close()
            connection.close()