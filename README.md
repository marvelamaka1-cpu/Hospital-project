# 🏥 Hospital Emergency Triage Management System

A Python-based console application designed to simulate a real-world hospital emergency triage system. The system enables hospital staff to register patients, assign urgency levels, manage patient records, generate reports, and control access through role-based authentication.

---

## 📌 Project Overview

The Hospital Emergency Triage Management System was developed to improve the management of emergency patients by prioritizing treatment based on the severity of their condition.

The application follows a role-based access system where different hospital staff members have specific permissions. It also provides data analysis and reporting features to assist hospital management in making informed decisions.

---

## 🎯 Objectives

- Register emergency patients.
- Prioritize patients according to urgency level.
- Assign patients to hospital wards.
- Manage patient records.
- Generate statistical reports.
- Provide secure role-based system access.

---

## ✨ Features

### 👤 User Authentication

- Secure Login
- Role-based access
- Administrator
- Doctor
- Nurse
- Receptionist

---

### 🩺 Patient Management

- Add new patient
- View all patients
- Search patient
- Update patient information
- Delete patient record

---

### 🚑 Emergency Triage

Patients are classified according to urgency level.

| Level | Description |
|--------|-------------|
| 0 | Stable |
| 1 | Minor |
| 2 | Moderate |
| 3 | Serious |
| 4 | Critical |
| 5 | Emergency |

Patients with higher urgency receive higher treatment priority.

---

### 🏥 Ward Assignment

Patients can be assigned to different hospital wards including:

- Emergency
- ICU
- General

---

### 📊 Reports & Analytics

The system generates useful statistics including:

- Patient urgency distribution
- Patients per ward
- Average patient age by ward
- Gender distribution

Reports are displayed using charts for easier visualization.

---

## 🛠 Technologies Used

- Python 3
- Object-Oriented Programming (OOP)
- CSV File Storage
- Pandas
- Matplotlib

---

## 📁 Project Structure

```
hospital_triage_system/
│
├── data/
│   ├── patients.csv
│   └── users.csv
│
├── models/
│   ├── patient.py
│   └── user.py
│
├── services/
│   ├── auth.py
│   ├── patient_service.py
│   ├── report_service.py
│   └── file_handler.py
│
├── utils/
│   ├── menu.py
│   ├── validation.py
│   └── helpers.py
│
├── reports/
│   └── charts.py
│
├── main.py
├── requirements.txt
└── README.md
```

---

## 🔐 User Roles

### Administrator

Can:

- Manage users
- Add patients
- Edit patients
- Delete patients
- View reports
- Access all system features

---

### Doctor

Can:

- View patients
- Update patient records
- Change urgency level
- View reports

---

### Nurse

Can:

- Register patients
- View patient information
- Update patient observations

---

### Receptionist

Can:

- Register patients
- Search patients
- View patient list

---

## 🚀 Installation

Clone the repository

```bash
git clone https://github.com/yourusername/hospital-triage-system.git
```

Navigate into the project

```bash
cd hospital-triage-system
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the application

```bash
python main.py
```

---

## 📦 Dependencies

Install manually if necessary

```bash
pip install pandas
pip install matplotlib
```

pip install pwinput
---

## 📈 Sample Workflow

1. Login using your assigned role.
2. Register a new patient.
3. Assign urgency level.
4. Assign hospital ward.
5. Save patient information.
6. Search or update patient records.
7. Generate statistical reports.
8. Logout.

---

## 🔑 Demo Login Credentials

Use any of the following accounts to access the system.

| Role | Username | Password |
|------|----------|----------|
| Administrator | admin | admin123 |
| Doctor | doctor | doctor123 |
| Nurse | nurse | nurse123 |
| Receptionist | receptionist | recep123 |

> **Note:** These are sample credentials created for demonstration purposes only.

---
## 🎓 Learning Outcomes

This project demonstrates:

- Python Programming
- Object-Oriented Programming
- File Handling
- CSV Data Management
- Data Analysis with Pandas
- Data Visualization using Matplotlib
- Role-Based Access Control
- Modular Programming
- Healthcare Information Systems

---

## 🔮 Future Improvements

- Database integration (SQLite or PostgreSQL)
- Graphical User Interface (GUI)
- Web-based version
- Appointment scheduling
- Electronic Medical Records (EMR)
- AI-assisted patient prioritization
- Email/SMS notifications
- Audit logs
- Multi-hospital support

---

## 👨‍💻 Authors

**Team Apex Innovators**

Hospital Emergency Triage Management System

Developed as an academic project to demonstrate the application of Python programming in healthcare management.

---

## 📄 License

This project is for educational purposes only.