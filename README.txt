# 🚀 Team Task Manager

A modern full-stack web application for managing team projects, assigning tasks, and tracking progress with role-based access control.

---

## ✨ Features

* 🔐 Secure Authentication (Login / Register)
* 👥 Role-Based Access (Admin & Member)
* 📁 Project Creation & Management
* ✅ Task Assignment & Status Tracking
* 🎯 Priority Levels (High / Medium / Low)
* 📊 Smart Dashboard (Progress, Pending, Overdue)
* 🕒 Activity Log for actions tracking

---

## 🧰 Tech Stack

* **Backend:** Flask (Python)
* **Database:** SQLite (SQLAlchemy ORM)
* **Frontend:** HTML, CSS, Bootstrap 5
* **Authentication:** Flask-Login

---

## ⚙️ Installation & Setup

```bash
# Clone repository
git clone https://github.com/yourusername/team-task-manager.git

# Navigate to project folder
cd team-task-manager

# Install dependencies
pip install -r requirements.txt

# Run application
python app.py
```

---

## 🌐 Run Locally

Open your browser and visit:

```
http://127.0.0.1:5000
```

---

## 🧑‍💻 Usage

* Register as **Admin** or **Member**
* Admin:

  * Create projects
  * Assign tasks
* Member:

  * View assigned tasks
  * Update task status
* Track progress via dashboard

---

## 📡 API Endpoints

| Method | Endpoint               | Description        |
| ------ | ---------------------- | ------------------ |
| GET    | /projects              | View projects      |
| POST   | /create_project        | Create project     |
| GET    | /tasks                 | View tasks         |
| POST   | /create_task           | Create task        |
| POST   | /update_task_page/<id> | Update task status |

---

## 📦 Deployment

Deployed using **Railway**
👉 Live URL: web-production-d473b5.up.railway.app

---

## 🎥 Demo

👉 Demo Video: 

---

## 📌 Project Highlights

* Clean and scalable folder structure
* Real-world task management workflow
* Fully functional role-based system
* Production-ready deployment

---

## 👨‍💻 Author

**Nikhil Dusa**
**6304036054**
Aspiring Full Stack Developer

---
