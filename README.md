# PasteBin Clone

A RESTful PasteBin clone built with **Django** and **Django REST Framework** that allows users to create, manage, and securely share text snippets. The API supports JWT authentication, password-protected pastes, personal paste management, and public paste sharing through unique URLs.

---

## Features

* 🔐 JWT Authentication
* 👤 User registration and login
* 📝 Create text/code pastes
* 🌍 Public paste sharing
* 🔒 Password-protected pastes
* 📋 List all public pastes
* 👨‍💻 View authenticated user's pastes
* ✏️ Update existing pastes
* 🗑️ Delete owned pastes
* 🔓 Unlock protected pastes using a password
* 🚀 RESTful API built with Django REST Framework

---

## Tech Stack

* Python
* Django
* Django REST Framework
* JWT Authentication
* SQLite (development)
* PostgreSQL (production-ready via environment variables)

---

## Project Structure

```text
.
├── acc/                 # Authentication app
├── paste/               # Paste management app
├── pastebin/            # Django project settings
├── manage.py
├── db.sqlite3
├── Paste Bin.postman_collection.json #Postman collection
├── requirements.txt     # Requiremnets file
└── .envfake             # Example environment variables
```

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Bilal-2099/PasteBin.git
cd PasteBin
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Windows

```bash
venv\Scripts\activate
```

Linux/macOS

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> If a `requirements.txt` file is not present, generate one using:

```bash
pip freeze > requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using the following template:

```env
Database=database_name
Database_user=user
Database_pass=password
Database_host=localhost
Database_port=5432
```

### 5. Run migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

The API will be available at:

```
http://127.0.0.1:8000/
```

---

# Authentication

This project uses JWT authentication.

### Register

```
POST /acc/register/
```

Example

```json
{
  "email": "user@example.com",
  "password": "password123",
  "name": "John Doe"
}
```

---

### Login

```
POST /acc/token/
```

Returns

```json
{
  "access": "...",
  "refresh": "..."
}
```

---

### Refresh Token

```
POST /acc/refresh/
```

---

### Logout

```
POST /acc/logout/
```

---

# Paste API

## Create Paste

```
POST /paste/pastes/
```

Authorization:

```
Bearer <access_token>
```

Example Body

```json
{
  "title": "Hello World",
  "content": "print('Hello World')",
  "language": "Python",
  "password": "optional"
}
```

---

## List Public Pastes

```
GET /paste/pastes/
```

---

## Get My Pastes

```
GET /paste/pastes/my-pastes/
```

Requires authentication.

---

## Update Paste

```
PATCH /paste/pastes/{slug_id}/
```

---

## Delete Paste

```
DELETE /paste/pastes/{slug_id}/
```

---

## Unlock Protected Paste

```
POST /paste/pastes/{slug_id}/unlock/
```

Example

```json
{
  "password": "your_password"
}
```

---

## Environment Variables

| Variable      | Description       |
| ------------- | ----------------- |
| Database      | Database name     |
| Database_user | Database username |
| Database_pass | Database password |
| Database_host | Database host     |
| Database_port | Database port     |

---

## API Testing

A Postman collection is included for testing all endpoints.

It covers:

* Authentication
* Paste CRUD operations
* Unlock protected pastes
* JWT workflow

---

## Future Improvements

* Syntax highlighting
* Expiration options
* Anonymous pastes
* Rate limiting
* Search and filtering
* Paste analytics
* Docker support
* Swagger/OpenAPI documentation
* CI/CD pipeline

---

## License

This project is licensed under the MIT License.

---

## Author

**Bilal**

GitHub: https://github.com/Bilal-2099
