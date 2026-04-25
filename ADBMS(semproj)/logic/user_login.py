from database import DatabaseConnection
from mysql.connector import Error



#user authentication
class user_login:
    def __init__(self, username, password, role):
        self.username = username
        self.password = password
        self.role = role
    #getting the credentials
    def get_credentials(self):
        username = input("Enter username: ").strip()
        password = input("Enter password: ").strip()
        role = input("Enter role:").strip().lower()
        return (username, password, role)
    #crendential validator
    def validate_credentials(self, username, password, role):
        if not username or not password or not role:
            print("Error", "Please enter all credentials.")
            return False
        return True
    #checking the credentials with database
    def check_database(self, username, password, role):
        db = DatabaseConnection()
        cursor = db.get_cursor()
        try:
            cursor.execute("SELECT * FROM users WHERE username = %s and password = %s and role = %s", (username, password, role))
            result = cursor.fetchone()
            if result:
                print("Login successfully!")
                return True
            else:
                print("Error", "Invalid username, password, or role.")
                return False
        except Error as e:
            print(f"database error: {e}")

    def _on_login_success(self, username):
        print("Login Success", f"Welcome, {username}!")
        #Dashboard(self._root)
    
    def _on_login_failure(self):
        print("Login Error", "Invalid username, password, or role.")

    def authenticate(self):
        credentials = self.get_credentials()
        if not self.validate_credentials(*credentials):
            return
        
        username, password, role = credentials
        if self.check_database(username, password, role):
            self._on_login_success(username)
        else:
            self._on_login_failure()

    def register_user(self, username=None, password=None, role=None):
        db = DatabaseConnection()
        cursor = db.get_cursor()
        
        # If no credentials provided, ask for them
        if username is None:
            username = input("Enter username to register: ").strip()
            password = input("Enter password to register: ").strip()
            role = input("Enter role to register: ").strip().lower()
        
        if not username or not password:
            print("Please enter both username and password.")
            db.close()
            return
        
        try:
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                print("Username already exists. Please choose a different username.")
                db.close()
                return
            
            cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", (username, password, role))
            db.commit()
            db.close()
            print(f"User '{username}' registered successfully!")

        except Error as e:
            print(f"Database error: {e}")
            db.close()






# def main_menu():
#     login_system = user_login("", "", "")
    
#     while True:
#         print("\n" + "="*40)
#         print("         LOGIN SYSTEM MENU")
#         print("="*40)
#         print("1. Register new user")
#         print("2. Login")
#         print("3. Exit")
#         print("="*40)
        
#         choice = input("Enter your choice (1-3): ").strip()
        
#         if choice == '1':
#             print("\n--- REGISTRATION ---")
#             login_system.register_user()
            
#         elif choice == '2':
#             print("\n--- LOGIN ---")
#             login_system.authenticate()
            
#         elif choice == '3':
#             print("Goodbye!")
#             break
            
#         else:
#             print("Invalid choice. Please try again.")

# def quick_test():
#     """Quick test of the login system"""
#     login = user_login("", "")
    
#     print("=== REGISTRATION TEST ===")
#     login.register_user("testuser", "password123")
    
#     print("\n=== LOGIN TEST ===")
#     login.authenticate()

# # Run the program
# if __name__ == "__main__":
        
#     # Choose which test to run
#     print("\n1. Run menu system")
#     print("2. Run quick test")
#     test_choice = input("Choose (1 or 2): ")
    
#     if test_choice == '1':
#         main_menu()
#     else:
#         quick_test()
