# TEAM FLOW – Hardware Sharing Network

A full-stack Flask web application where engineering students can browse, request, and borrow hardware from different colleges. Admins manage inventory and approve/reject requests.

---

## 🚀 Quick Start (Local)

### 1. Navigate to project
```bash
cd teamflow
```

### 2. Create virtual environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
# The included .env uses SQLite for local dev — no DB setup needed!
# For PostgreSQL (production), edit .env:
DATABASE_URL=postgresql://user:password@host:5432/teamflow_db
```

### 5. Run the app
```bash
python app.py
```

Visit: **http://127.0.0.1:5000**

---

## 🔑 Default Credentials

| Role  | Email                   | Password  |
|-------|-------------------------|-----------|
| Admin | admin@teamflow.com      | admin123  |

---

## 📁 Project Structure
```
teamflow/
├── app.py              ← Flask app factory + entry point
├── models.py           ← SQLAlchemy models (User, Hardware, BorrowRequest)
├── requirements.txt    ← Python dependencies
├── Procfile            ← Render/Railway deployment
├── .env                ← Local environment variables
├── .env.example        ← Template for production env vars
├── routes/
│   ├── main.py         ← Landing page
│   ├── auth.py         ← Login, Register, Logout
│   ├── student.py      ← Student dashboard, hardware browsing, requests
│   └── admin.py        ← Admin dashboard, CRUD, approve/reject
├── templates/
│   ├── base.html           ← Layout, navbar, flash messages
│   ├── index.html          ← Animated landing page
│   ├── login.html          ← Login form
│   ├── register.html       ← Register form
│   ├── student_dashboard.html
│   ├── hardware_list.html  ← Browse + filter + borrow modal
│   ├── admin_dashboard.html
│   ├── admin_hardware.html
│   ├── admin_requests.html
│   ├── admin_users.html
│   └── hardware_form.html  ← Add/Edit hardware
└── static/
    ├── css/style.css   ← Full dark animated stylesheet
    └── js/main.js      ← Particles, tilt, scroll, animations
```

---

## ☁️ Deploy to Render

1. Push project to GitHub
2. Create a new **Web Service** on [render.com](https://render.com)
3. Set Build Command: `pip install -r requirements.txt`
4. Set Start Command: `gunicorn app:app`
5. Add environment variables:
   - `SECRET_KEY` → any long random string
   - `DATABASE_URL` → your PostgreSQL URL (Supabase / Neon / Railway)

### Free PostgreSQL Options
| Provider  | Free Plan | URL |
|-----------|-----------|-----|
| Neon      | 500 MB    | https://neon.tech |
| Supabase  | 500 MB    | https://supabase.com |
| Railway   | Trial     | https://railway.app |

---

## 🧩 Features

- ✅ Student & Admin roles with bcrypt password hashing
- ✅ Hardware CRUD (Add, Edit, Delete)
- ✅ Borrow request system (Pending → Approved/Rejected)
- ✅ Return tracking per hardware item
- ✅ Filter hardware by category, college, search
- ✅ Flash messages (success/error/warning/info)
- ✅ Animated dark UI — particles, tilt cards, floating icons
- ✅ Responsive Bootstrap 5 design
- ✅ Deployment-ready (Render / Railway / Replit)
