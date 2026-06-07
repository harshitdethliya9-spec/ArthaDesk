# ArthaDesk - Personal Finance Manager

ArthaDesk is a simple, intuitive web application built with Flask and MySQL to help you track your personal finances. Manage your income and expenses easily and view your current balance directly from your personalized dashboard.

## ✨ Features

- **User Authentication**: Secure Signup and Login using `bcrypt` password hashing and strong password enforcement.
- **Dashboard**: A comprehensive view of your total income, total expenses, and current balance.
- **Transaction Management**: 
  - Add new transactions (Income or Expense) with categories, dates, and descriptions.
  - Edit existing transactions.
  - Delete transactions.
- **Transaction History**: View all your past transactions chronologically.

## 🛠️ Technology Stack

- **Backend**: Python, Flask
- **Database**: MySQL (`mysql-connector-python`)
- **Security**: `bcrypt` (Password Hashing)
- **Frontend**: HTML, CSS, Jinja2 Templates

## 🚀 How to Run Locally

### Prerequisites
- Python 3.x
- MySQL Server running locally

### 1. Database Setup
1. Open your MySQL client.
2. Create a database named `arthadesk_db`.
3. Import or execute the SQL schema script provided in `ArthaDesksql.sql` to set up the necessary tables (`users`, `transactions`).
4. Update your MySQL credentials (user/password) in `config.py` if they differ from the default (`root`/`root`).

### 2. Installation
1. Navigate to the project directory:
   ```bash
   cd ArthaDesk
   ```
2. Create and activate a virtual environment (recommended):
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 3. Start the Server
Run the Flask application:
```bash
python app.py
```

### 4. Access the Application
- Open your browser and go to `http://127.0.0.1:5000/`
- Register a new account on the signup page to get started. Note that passwords must be at least 8 characters, contain 1 uppercase letter and 1 special character.

## 📄 Configuration

The database connection is managed in `config.py`. Update the credentials according to your local MySQL configuration:
```python
import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="your_mysql_username",
        password="your_mysql_password",   
        database="arthadesk_db"
    )
```
