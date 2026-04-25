# db_config.py
import mysql.connector
from mysql.connector import Error
import sys



class DatabaseConnection:
    def __init__(self):
        self.connection = None
        self.connect()
    
    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host='localhost',
                database='dental_clinic_db',
                user='root',  # Change as per your MySQL configuration
                password=''   # Change as per your MySQL configuration
            )
            if self.connection.is_connected():
                print("Successfully connected to database")
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            sys.exit(1)
    
    def get_cursor(self):
        if self.connection.is_connected():
            return self.connection.cursor(dictionary=True)
        else:
            self.connect()
            return self.connection.cursor(dictionary=True)
    
    def commit(self):
        if self.connection.is_connected():
            self.connection.commit()
    
    def rollback(self):
        if self.connection.is_connected():
            self.connection.rollback()
    
    def close(self):
        if self.connection.is_connected():
            self.connection.close()
            print("Database connection closed")