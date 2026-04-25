from mysql.connector import *
import hashlib
from datetime import datetime

#set ups
class Config:
    DB_HOST = 'localhost'
    DB_NAME = 'dental_clinic_db'
    DB_USER = 'root'
    DB_PASSWORD = ''
    
    # Color scheme
    COLORS = {
        "bg": "#F0F4F8",
        "white": "#FFFFFF",
        "primary": "#2C5F8A",
        "primary_dark": "#1E405E",
        "primary_light": "#4A8BB7",
        "secondary": "#00A896",
        "secondary_dark": "#028070",
        "danger": "#DC3545",
        "warning": "#FFC107",
        "info": "#17A2B8",
        "text": "#2D3748",
        "text_light": "#718096",
        "dark": "#1A202C",
        "border": "#E2E8F0",
        "success": "#28A745",
        "hover_primary": "#3A6F9A",
        "hover_secondary": "#1AB89E",
        "hover_info": "#2EB5D0"
    }
    
    # Window settings
    WINDOW_WIDTH = 1200
    WINDOW_HEIGHT = 700
    MIN_WIDTH = 1000
    MIN_HEIGHT = 600
    
    # App settings
    APP_NAME = "DentalClinic"

class Database:
    def __init__(self):
        self.connection = None
        self.connect()
    
    def connect(self):
        try:
            self.connection = connect(
                host=Config.DB_HOST,
                database=Config.DB_NAME,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD
            )
            return True
        except Error as e:
            print(f"Database connection error: {e}")
            return False
    


    def execute_query(self, query, params=None):
        cursor = None
        try:
            if not self.connection or not self.connection.is_connected():
                self.connect()
            
            cursor = self.connection.cursor(dictionary=True)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            if query.strip().upper().startswith('SELECT') or query.strip().upper().startswith('WITH'):
                return cursor.fetchall()
            elif query.strip().upper().startswith('CALL'):
                result = []
                for result_set in cursor.fetchall():
                    result.append(result_set)
                return result
            else:
                self.connection.commit()
                return cursor.lastrowid
        except Error as e:
            print(f"Query error: {e}")
            if self.connection:
                self.connection.rollback()
            return None
        finally:
            if cursor:
                cursor.close()
    
    def call_procedure(self, procedure_name, params=None):
        try:
            if params:
                placeholders = ','.join(['%s'] * len(params))
                query = f"CALL {procedure_name}({placeholders})"
                result = self.execute_query(query, params)
            else:
                query = f"CALL {procedure_name}()"
                result = self.execute_query(query)
            return result
        except Error as e:
            print(f"Procedure call error: {e}")
            return None
        
    def get_recent_activities(self, limit=5):
        query = """
            SELECT 
                TIME_FORMAT(a.appointment_date, '%h:%i %p') as time,
                DATE_FORMAT(a.appointment_date, '%Y-%m-%d') as date,
                a.status,
                p.patient_name,
                COALESCE(s.staff_name, 'System') as user,
                a.appointment_date as sort_date
            FROM appointments a
            JOIN patient p ON a.patient_id = p.patient_id
            LEFT JOIN staff s ON s.role = 'receptionist'
            WHERE a.appointment_date >= DATE_SUB(NOW(), INTERVAL 30 DAY)
            ORDER BY a.appointment_date DESC
            LIMIT %s
        """
        result = self.execute_query(query, (limit,))
        
        if not result:
            return []
        
        activities = []
        for row in result:
            status_map = {
                'completed': 'Appointment completed',
                'scheduled': 'New appointment scheduled',
                'walk-in': 'Walk-in patient arrived',
                'cancelled': 'Appointment cancelled'
            }
            
            action = f"{status_map.get(row['status'], 'Appointment updated')} for {row['patient_name']}"
            
            activities.append({
                'time': row['time'],
                'date': row['date'],
                'action': action,
                'user': row['user']
            })
        
        return activities


    def get_all_appointments(self):
        query = """
            SELECT a.appointment_id, a.appointment_date, a.status, a.queue_number, p.patient_name
            FROM appointments a
            JOIN patient p ON a.patient_id = p.patient_id
            ORDER BY a.appointment_date DESC
        """
        return self.execute_query(query) or []

    def get_appointments_by_status(self, status):
        query = """
            SELECT a.appointment_id, a.appointment_date, a.status, a.queue_number, p.patient_name
            FROM appointments a
            JOIN patient p ON a.patient_id = p.patient_id
            WHERE a.status = %s
            ORDER BY a.appointment_date DESC
        """
        return self.execute_query(query, (status,)) or []

    def get_appointment_details(self, appointment_id):
        query = """
            SELECT a.*, p.patient_name, p.patient_id
            FROM appointments a
            JOIN patient p ON a.patient_id = p.patient_id
            WHERE a.appointment_id = %s
        """
        result = self.execute_query(query, (appointment_id,))
        return result[0] if result else None

    def get_treatments_for_appointment(self, appointment_id):
        query = """
            SELECT treatment_id, treatment_name, cost
            FROM treatments
            WHERE appointment_id = %s
        """
        return self.execute_query(query, (appointment_id,)) or []

    def get_all_patients(self):
        query = "SELECT * FROM patient ORDER BY registration_date DESC"
        return self.execute_query(query) or []

    def get_patient_details(self, patient_id):
        query = "SELECT * FROM patient WHERE patient_id = %s"
        result = self.execute_query(query, (patient_id,))
        return result[0] if result else None

    def get_patient_visit_count(self, patient_id):
        query = "SELECT COUNT(*) as count FROM appointments WHERE patient_id = %s"
        result = self.execute_query(query, (patient_id,))
        return result[0]['count'] if result else 0

    def get_patient_treatment_history(self, patient_id):
        query = """
            SELECT t.treatment_name, t.cost, a.appointment_date
            FROM treatments t
            JOIN appointments a ON t.appointment_id = a.appointment_id
            WHERE a.patient_id = %s
            ORDER BY a.appointment_date DESC
        """
        return self.execute_query(query, (patient_id,)) or []

    def search_patients(self, search_term):
        query = """
            SELECT * FROM patient 
            WHERE patient_name LIKE %s OR contact LIKE %s
            ORDER BY patient_name
        """
        search_pattern = f"%{search_term}%"
        return self.execute_query(query, (search_pattern, search_pattern)) or []

    def update_patient(self, patient_id, patient_name, contact, medical_history):
        query = """
            UPDATE patient 
            SET patient_name = %s, contact = %s, medical_history = %s
            WHERE patient_id = %s
        """
        return self.execute_query(query, (patient_name, contact, medical_history, patient_id))

    def delete_patient(self, patient_id):
        query = "DELETE FROM patient WHERE patient_id = %s"
        return self.execute_query(query, (patient_id,))

    def update_appointment(self, appointment_id, patient_id, appointment_date, status):
        query = """
            UPDATE appointments 
            SET patient_id = %s, appointment_date = %s, status = %s
            WHERE appointment_id = %s
        """
        return self.execute_query(query, (patient_id, appointment_date, status, appointment_id))

    def complete_appointment(self, appointment_id):
        query = "UPDATE appointments SET status = 'completed' WHERE appointment_id = %s"
        return self.execute_query(query, (appointment_id,))

    def cancel_appointment(self, appointment_id):
        query = "UPDATE appointments SET status = 'cancelled' WHERE appointment_id = %s"
        return self.execute_query(query, (appointment_id,))

    def add_treatment_to_appointment(self, appointment_id, treatment_name):
        query = "CALL add_treatment(%s, %s)"
        return self.execute_query(query, (appointment_id, treatment_name))

    def get_treatment_types(self):
        query = "SELECT treatment_name, cost FROM treatment_types"
        return self.execute_query(query) or []

    def get_all_bills(self):
        query = """
            SELECT b.bill_id, b.amount, b.status, b.payment_date, p.patient_name
            FROM billing b
            JOIN appointments a ON b.appointment_id = a.appointment_id
            JOIN patient p ON a.patient_id = p.patient_id
            ORDER BY b.bill_id DESC
        """
        return self.execute_query(query) or []

    def get_bills_by_status(self, status):
        query = """
            SELECT b.bill_id, b.amount, b.status, b.payment_date, p.patient_name
            FROM billing b
            JOIN appointments a ON b.appointment_id = a.appointment_id
            JOIN patient p ON a.patient_id = p.patient_id
            WHERE b.status = %s
            ORDER BY b.bill_id DESC
        """
        return self.execute_query(query, (status,)) or []

    def get_bill_details(self, bill_id):
        query = """
            SELECT b.*, p.patient_name, a.appointment_id
            FROM billing b
            JOIN appointments a ON b.appointment_id = a.appointment_id
            JOIN patient p ON a.patient_id = p.patient_id
            WHERE b.bill_id = %s
        """
        result = self.execute_query(query, (bill_id,))
        return result[0] if result else None

    def get_treatments_for_bill(self, bill_id):
        query = """
            SELECT t.treatment_name, t.cost
            FROM treatments t
            JOIN appointments a ON t.appointment_id = a.appointment_id
            JOIN billing b ON a.appointment_id = b.appointment_id
            WHERE b.bill_id = %s
        """
        return self.execute_query(query, (bill_id,)) or []

    def process_payment(self, bill_id):
        query = "CALL pay_bill(%s)"
        return self.execute_query(query, (bill_id,))

    def update_bill_status(self, bill_id, status):
        query = "UPDATE billing SET status = %s WHERE bill_id = %s"
        return self.execute_query(query, (status, bill_id))

    def void_bill(self, bill_id):
        query = "UPDATE billing SET status = 'Voided' WHERE bill_id = %s"
        return self.execute_query(query, (bill_id,))

    def get_all_inventory(self):
        query = "SELECT * FROM inventory ORDER BY item_name"
        return self.execute_query(query) or []

    def get_low_stock_items(self):
        query = "SELECT * FROM inventory WHERE quantity <= reorder_level ORDER BY quantity ASC"
        return self.execute_query(query) or []

    def get_inventory_item(self, item_id):
        query = "SELECT * FROM inventory WHERE item_id = %s"
        result = self.execute_query(query, (item_id,))
        return result[0] if result else None

    def update_inventory_item(self, item_id, item_name, quantity, price, reorder_level):
        query = """
            UPDATE inventory 
            SET item_name = %s, quantity = %s, price = %s, reorder_level = %s
            WHERE item_id = %s
        """
        return self.execute_query(query, (item_name, quantity, price, reorder_level, item_id))

    def restock_item(self, item_id, quantity):
        query = "CALL restock_item(%s, %s)"
        return self.execute_query(query, (item_id, quantity))

    def get_patient_summary(self, patient_id):
        query = """
            SELECT 
                COUNT(DISTINCT a.appointment_id) as total_visits,
                COALESCE(SUM(b.amount), 0) as total_spent
            FROM patient p
            LEFT JOIN appointments a ON p.patient_id = a.patient_id
            LEFT JOIN billing b ON a.appointment_id = b.appointment_id AND b.status = 'Paid'
            WHERE p.patient_id = %s
        """
        result = self.execute_query(query, (patient_id,))
        return result[0] if result else None


    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate_user(self, username, password, role):
        hashed_password = self.hash_password(password)
        query = """
            SELECT u.user_id, u.username, u.role, s.staff_name
            FROM users u
            LEFT JOIN staff s ON u.user_id = s.user_id
            WHERE u.username = %s AND u.password = %s AND u.role = %s
        """
        result = self.execute_query(query, (username, hashed_password, role))
        return result[0] if result else None
    
    def create_user(self, username, password, role, email ,staff_name):
        hashed_password = self.hash_password(password)
        
        insert_user_query = """
            INSERT INTO users (username, password, role, email)
            VALUES (%s, %s, %s, %s)
        """
        user_id = self.execute_query(insert_user_query, (username, hashed_password, role, email))
        
        if user_id:
            insert_staff_query = """
                INSERT INTO staff (user_id, staff_name, role, email)
                VALUES (%s, %s, %s,%s)
            """
            self.execute_query(insert_staff_query, (user_id, staff_name, role, email))
            return user_id
        return None
    
    def check_username_exists(self, username):
        query = "SELECT user_id FROM users WHERE username = %s"
        result = self.execute_query(query, (username,))
        return len(result) > 0 if result else False
    
    # using views
    def get_appointment_report(self):
        query = "SELECT * FROM appointment_report ORDER BY appointment_date DESC"
        return self.execute_query(query) or []
    
    def get_billing_report(self):
        query = "SELECT * FROM billing_report ORDER BY payment_date DESC"
        return self.execute_query(query) or []
    
    def get_full_report(self):
        query = "SELECT * FROM full_report ORDER BY appointment_date DESC"
        return self.execute_query(query) or []
    
    def get_inventory_report(self):
        query = "SELECT * FROM inventory_report ORDER BY alert_status DESC, item_name"
        return self.execute_query(query) or []
    
    def get_patient_history(self, patient_name=None):
        if patient_name:
            query = "SELECT * FROM patient_history WHERE patient_name LIKE %s ORDER BY appointment_date DESC"
            return self.execute_query(query, (f'%{patient_name}%',)) or []
        else:
            query = "SELECT * FROM patient_history ORDER BY appointment_date DESC"
            return self.execute_query(query) or []
    
    def get_monthly_sales_report(self):
        query = "SELECT * FROM monthly_sales_report ORDER BY month DESC"
        return self.execute_query(query) or []
    
    def get_patient_treatment_count(self):
        query = "SELECT * FROM patient_treatment_count ORDER BY total_count DESC"
        return self.execute_query(query) or []
    

    
    def get_patients_with_pending_bills(self):
        query = """
            SELECT DISTINCT
                p.patient_id,
                p.patient_name,
                p.contact,
                (
                    SELECT COUNT(*) 
                    FROM billing b 
                    JOIN appointments a ON b.appointment_id = a.appointment_id
                    WHERE a.patient_id = p.patient_id 
                    AND b.status = 'Pending'
                ) as pending_bills_count,
                (
                    SELECT COALESCE(SUM(amount), 0)
                    FROM billing b 
                    JOIN appointments a ON b.appointment_id = a.appointment_id
                    WHERE a.patient_id = p.patient_id 
                    AND b.status = 'Pending'
                ) as total_pending_amount
            FROM patient p
            WHERE EXISTS (
                SELECT 1 
                FROM appointments a 
                JOIN billing b ON a.appointment_id = b.appointment_id
                WHERE a.patient_id = p.patient_id 
                AND b.status = 'Pending'
            )
            ORDER BY total_pending_amount DESC
        """
        return self.execute_query(query) or []
    
    
    
    def get_filtered_appointment_report(self, start_date=None, end_date=None, status=None):
        conditions = []
        params = []
        
        if start_date:
            conditions.append("appointment_date >= %s")
            params.append(start_date)
        if end_date:
            conditions.append("appointment_date <= %s")
            params.append(end_date)
        if status:
            conditions.append("status = %s")
            params.append(status)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        query = f"SELECT * FROM appointment_report WHERE {where_clause} ORDER BY appointment_date DESC"
        return self.execute_query(query, tuple(params)) or []
    
    def get_filtered_billing_report(self, status=None, start_date=None, end_date=None):
        conditions = []
        params = []
        
        if status:
            conditions.append("status = %s")
            params.append(status)
        if start_date:
            conditions.append("payment_date >= %s")
            params.append(start_date)
        if end_date:
            conditions.append("payment_date <= %s")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        query = f"SELECT * FROM billing_report WHERE {where_clause} ORDER BY payment_date DESC"
        return self.execute_query(query, tuple(params)) or []

    def get_all_appointments_with_details(self):
        query = """
            SELECT 
                a.appointment_id,
                a.appointment_date,
                a.status,
                a.queue_number,
                p.patient_name,
                s.staff_name as doctor_name,
                t.treatment_name
            FROM appointments a
            JOIN patient p ON a.patient_id = p.patient_id
            LEFT JOIN staff s ON s.role = 'dentist'
            LEFT JOIN treatments t ON a.appointment_id = t.appointment_id
            ORDER BY a.appointment_date DESC
        """
        return self.execute_query(query) or []

    def search_appointments(self, search_term):
        query = """
            SELECT 
                a.appointment_id,
                a.appointment_date,
                a.status,
                a.queue_number,
                p.patient_name,
                s.staff_name as doctor_name,
                t.treatment_name
            FROM appointments a
            JOIN patient p ON a.patient_id = p.patient_id
            LEFT JOIN staff s ON s.role = 'dentist'
            LEFT JOIN treatments t ON a.appointment_id = t.appointment_id
            WHERE p.patient_name LIKE %s 
            OR t.treatment_name LIKE %s
            OR a.status LIKE %s
            ORDER BY a.appointment_date DESC
        """
        search_pattern = f"%{search_term}%"
        return self.execute_query(query, (search_pattern, search_pattern, search_pattern)) or []

    def get_all_doctors(self):
        query = "SELECT staff_id, staff_name FROM staff WHERE role = 'dentist'"
        return self.execute_query(query) or []

    def create_appointment(self, patient_id, appointment_date, is_walkin, treatment_name):
        query = "CALL add_appointment(%s, %s, %s)"
        appointment_id = self.execute_query(query, (patient_id, appointment_date, is_walkin))
        
        if appointment_id and treatment_name:
            treatment_query = "CALL add_treatment(%s, %s)"
            self.execute_query(treatment_query, (appointment_id, treatment_name))
        
        return appointment_id

    def delete_appointment(self, appointment_id):
        query = "DELETE FROM appointments WHERE appointment_id = %s"
        return self.execute_query(query, (appointment_id,))

    def get_all_patients_with_stats(self):
        query = """
            SELECT 
                p.patient_id,
                p.patient_name,
                p.contact,
                p.registration_date,
                MAX(a.appointment_date) as last_visit,
                COUNT(a.appointment_id) as total_visits
            FROM patient p
            LEFT JOIN appointments a ON p.patient_id = a.patient_id
            GROUP BY p.patient_id, p.patient_name, p.contact, p.registration_date
            ORDER BY p.registration_date DESC
        """
        return self.execute_query(query) or []

    def add_patient(self, name, contact, email, address, medical_history, dob):
        query = """
            INSERT INTO patient (patient_name, contact, email, address, medical_history, date_of_birth, registration_date)
            VALUES (%s, %s, %s, %s, %s, %s, CURDATE())
        """
        return self.execute_query(query, (name, contact, email, address, medical_history, dob))

    def update_patient_full(self, patient_id, name, contact, email, address, medical_history, dob):
        query = """
            UPDATE patient 
            SET patient_name = %s, contact = %s, email = %s, 
                address = %s, medical_history = %s, date_of_birth = %s
            WHERE patient_id = %s
        """
        return self.execute_query(query, (name, contact, email, address, medical_history, dob, patient_id))
    
    def get_today_appointments_count(self):
        query = "SELECT COUNT(*) as count FROM appointments WHERE DATE(appointment_date) = CURDATE()"
        result = self.execute_query(query)
        return result[0]['count'] if result else 0
    
    def get_total_patients_count(self):
        query = "SELECT COUNT(*) as count FROM patient"
        result = self.execute_query(query)
        return result[0]['count'] if result else 0
    
    def get_upcoming_appointments(self, limit=5):
        query = """
            SELECT a.appointment_id, a.appointment_date, p.patient_name, 
                   a.status, a.queue_number
            FROM appointments a
            JOIN patient p ON a.patient_id = p.patient_id
            WHERE a.appointment_date >= NOW()
            ORDER BY a.appointment_date ASC
            LIMIT %s
        """
        return self.execute_query(query, (limit,)) or []
    
    def get_recent_activities(self, limit=5):
        query = """
            SELECT 
                TIME_FORMAT(a.appointment_date, '%h:%i %p') as time,
                CASE 
                    WHEN a.status = 'completed' THEN 'Appointment completed'
                    WHEN a.status = 'scheduled' THEN 'New appointment scheduled'
                    WHEN a.status = 'walk-in' THEN 'Walk-in patient arrived'
                    ELSE 'Appointment updated'
                END as action,
                'System' as user
            FROM appointments a
            WHERE a.appointment_date >= DATE_SUB(NOW(), INTERVAL 7 DAY)
            ORDER BY a.appointment_date DESC
            LIMIT %s
        """
        result = self.execute_query(query, (limit,))
        if not result:
            return [
                {"time": "10:30 AM", "action": "New patient registered", "user": "Receptionist"},
                {"time": "09:45 AM", "action": "Appointment completed", "user": "Dr. Smith"},
                {"time": "09:00 AM", "action": "Payment received", "user": "System"},
                {"time": "08:30 AM", "action": "Staff meeting", "user": "Admin"}
            ]
        return result
    
    def get_pending_bills_count(self):
        query = "SELECT COUNT(*) as count FROM billing WHERE status = 'Pending'"
        result = self.execute_query(query)
        return result[0]['count'] if result else 0
    
    def get_low_stock_items_count(self):
        query = "SELECT COUNT(*) as count FROM inventory WHERE quantity <= reorder_level"
        result = self.execute_query(query)
        return result[0]['count'] if result else 0
    
    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()