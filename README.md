# 🔐 Secure University Exam Portal (Cyber-Based)

## 📌 Overview
The **Secure University Exam Portal** is a web-based system designed to conduct online examinations with a strong focus on **security, integrity, and access control**.

The system ensures that exams are conducted in a **tamper-proof and secure environment** using modern cybersecurity techniques such as **AES encryption, HMAC integrity verification, and Role-Based Access Control (RBAC)**.

---

## 🚀 Key Features

### 🔐 Security Features
- **AES Encryption** – Protects sensitive data such as exam content and user information  
- **HMAC (Hash-Based Message Authentication Code)** – Ensures data integrity and prevents tampering  
- **Secure Server-Side Evaluation** – Prevents client-side manipulation of results  

### 👥 Access Control
- **RBAC (Role-Based Access Control)**:
  - 👨‍🎓 Student – Take exams, view results  
  - 👨‍🏫 Faculty – Create and manage exams  
  - 🛠️ Admin – Manage users and system  

### 🌐 Application Features
- User authentication (login system)  
- Role-based dashboards  
- Exam creation and submission  
- Automated evaluation system  
- Secure result storage  

---

## 🛠️ Tech Stack
- **Backend:** Flask (Python)  
- **Frontend:** HTML, CSS, JavaScript  
- **Security:**  
  - AES Encryption  
  - HMAC Authentication  
- **Database:** (Add if used – MySQL / SQLite)  

---

## ⚙️ System Architecture

1. User logs in through a secure authentication system  
2. Role is verified (Admin / Faculty / Student)  
3. Faculty creates exams → stored securely (encrypted)  
4. Students attempt exams → answers submitted securely  
5. Server evaluates responses (no client-side exposure)  
6. Results stored with integrity checks (HMAC)  

---

---

## ▶️ Getting Started

### Prerequisites
- Python 3.x  
- Flask  
- pip  

### Installation
bash
git clone [https://github.com/alexnikshith/Secure-University-Exam-Portal--final](https://github.com/alexnikshith/Secure-University-Exam-Portal--final)
cd secure-exam-portal
pip install -r requirements.txt

---
### Run the Application
python app.py
### Then open
http://127.0.0.1:5000/
