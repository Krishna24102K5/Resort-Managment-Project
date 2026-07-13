# Resort Management System (Paradise Shores)

A modern, web-based Resort Management System built using **Flask** (Python) and **Oracle Database**. The system enables customers to book rooms, browse packages, order food, and view detailed bills, while storing all backend data (customers, room types, activities, menus, reservations, and orders) in an Oracle database.

---

## 🚀 Features

- **User Accounts:** Secure registration and login/logout functionality.
- **Room & Package Bookings:** Interactive room selection, package browsing (e.g., Romantic Getaway, Family Fun), and activity scheduling.
- **Automatic Room Assignment:** Intelligent room allocation matching selected package details.
- **In-Resort Food Ordering:** Restaurant dining or room service orders (with automatic room service surcharge calculation).
- **Automated Billing:** Real-time billing with subtotal calculations, custom GST/taxes, and discounts.
- **Availability Checker:** Real-time availability request forms.

---

## 🛠️ Tech Stack

- **Frontend:** HTML5, CSS3 (Vanilla CSS, custom styles), JavaScript.
- **Backend:** Python 3 (Flask Framework).
- **Database:** Oracle Database (using the modern `oracledb` Thin Driver).

---

## 📋 Prerequisites

Before running the project, make sure you have the following installed:
1. **Python 3.8+** (Recommended Python 3.10+)
2. **Oracle Database** (Oracle Database Free 23ai/21c, XE, or standard edition) running locally on port `1521` with service name `FREE`.

---

## 🗄️ Database Setup

1. Open your Oracle command-line client (**SQL*Plus**) or SQL developer:
   ```bash
   sqlplus / as sysdba
   ```

2. If your database credentials do not match the credentials in `app.py`, you can set the password for the `system` user:
   ```sql
   ALTER USER system IDENTIFIED BY your_password;
   ```

3. Connect to the database as the `system` user:
   ```bash
   sqlplus system/your_password@localhost:1521/FREE
   ```

4. Run the schema creation DDL script:
   ```sql
   @database/sql_ddl_st.sql
   ```

5. Run the seed data insertion DDL script:
   ```sql
   @database/insert_table.sql
   ```

---

## 🏃 Setup & Run Instructions

Follow these steps to run the application on your local machine:

### 1. Set Up Virtual Environment (Recommended)
Open a terminal in the project directory and create a virtual environment:
```bash
python -m venv venv
```

### 2. Activate the Virtual Environment
- **On Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **On Windows (Command Prompt):**
  ```cmd
  .\venv\Scripts\activate.bat
  ```
- **On macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

### 3. Install Dependencies
Install the required packages in your activated virtual environment:
```bash
pip install flask oracledb
```

### 4. Run the Flask Server
Start the development server:
```bash
python app.py
```

### 5. Access the Web App
Open your web browser and navigate to:
[http://127.0.0.1:5000/](http://127.0.0.1:5000/)

---

## 📁 Project Structure

```text
Resort-Managment-Project/
├── database/
│   ├── sql_ddl_st.sql      # Database tables schema definition
│   └── insert_table.sql    # Insert statements for sample dataset
├── static/
│   ├── css/                # Stylesheets for the pages (style.css, admin.css, login.css)
│   ├── images/             # Image assets
│   └── script.js           # Frontend interactive scripts
├── templates/              # HTML Templates (Jinja2)
│   ├── index.html          # Main resort landing page
│   ├── login.html          # Login screen
│   ├── signup.html         # Signup screen
│   ├── bill.html           # Booking billing receipt
│   └── ...                 # Details and ordering pages
├── app.py                  # Core Flask Application logic & routing
└── README.md               # Setup and project documentation
```