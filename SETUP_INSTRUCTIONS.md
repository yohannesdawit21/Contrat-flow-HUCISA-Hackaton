# ContractFlow - Setup Instructions

## Prerequisites

- Python 3.10 or higher
- MySQL Server installed and running
- pip (Python package manager)

---

## Step 1: Create Virtual Environment (Recommended)

Windows (PowerShell / Command Prompt):

```bash
python -m venv venv
venv\Scripts\activate
```

Linux / macOS (including Kali Linux):

```bash
cdn /home/yotor/Documents/jds
python3 -m venv venv
source venv/bin/activate
```

Notes for Kali Linux / Debian-based systems:

- Install system packages first so Python packages (like `mysqlclient` and `Pillow`) build correctly:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip python3-dev \
    default-libmysqlclient-dev build-essential libssl-dev libjpeg-dev zlib1g-dev
```

- If you plan to run MySQL/MariaDB on the same machine install the server:

```bash
sudo apt install -y default-mysql-server   # or mariadb-server
sudo systemctl enable --now mysql
```

After installing system packages, create and activate the virtual environment as shown above.

---

## Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- Django (latest stable)
- mysqlclient (MySQL database driver)
- Pillow (for image uploads)

---

## Step 3: Create MySQL Database

1. Open MySQL (command line or MySQL Workbench)
2. Run:

```sql
CREATE DATABASE student_lounge_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

3. (Optional) Create a dedicated MySQL user:

```sql
CREATE USER 'lounge_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON student_lounge_db.* TO 'lounge_user'@'localhost';
FLUSH PRIVILEGES;
```

---

## Step 4: Configure Database Settings

Edit `student_lounge/settings.py` and update the DATABASES section:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'student_lounge_db',
        'USER': 'root',          # or 'lounge_user'
        'PASSWORD': 'your_mysql_password',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}
```

---

## Step 5: Run Migrations

```bash
python manage.py makemigrations lounge
python manage.py migrate
```

---

## Step 6: Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

Enter:
- Username
- Email (optional, can leave blank)
- Password (twice)

**Important:** The superuser will automatically have `role=admin` and can login at the admin login page.

---

## Step 7: Run Development Server

```bash
python manage.py runserver
```

Open in browser:
- **Admin Login:** http://127.0.0.1:8000/
- **Student Login:** http://127.0.0.1:8000/student/login/
- **Django Admin:** http://127.0.0.1:8000/admin/

---

## Quick Test Flow

1. **Login as Admin** at http://127.0.0.1:8000/ using your superuser credentials
2. **Add a Student** via "Add Student" in sidebar
3. **Add an Expense** for that student
4. **Logout** and go to Student Login
5. **Login as Student** using Student ID and password you set
6. View your profile and expenses (read-only)

---

## Project Structure

```
jds/
├── manage.py
├── requirements.txt
├── SETUP_INSTRUCTIONS.md
├── student_lounge/          # Project config
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── lounge/                  # Main app
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   └── ...
├── templates/               # HTML templates
├── static/
│   └── css/
│       └── style.css
└── media/                   # Uploaded photos (created on first upload)
```

---

## Troubleshooting

### mysqlclient installation fails on Windows
Try: `pip install mysqlclient` - if it fails, install Visual C++ Build Tools or use:
```bash
pip install pymysql
```
Then in `student_lounge/__init__.py` add:
```python
import pymysql
pymysql.install_as_MySQLdb()
```

### Static files not loading
Run: `python manage.py collectstatic` (for production)
In development, ensure `DEBUG = True` and `STATICFILES_DIRS` is set.

### Media files (photos) not showing
Ensure `MEDIA_URL` and `MEDIA_ROOT` are configured in settings.py and the URL pattern is included (already done in urls.py).
