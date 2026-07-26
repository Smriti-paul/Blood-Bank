# 🩸 BloodBridge

> A modern blood donation and blood request platform built with **React Native (Expo)** and **Django REST Framework**, connecting blood donors with people in need through a simple, role-based mobile experience.

---

## 📖 Overview

BloodBridge is a mobile-first platform that simplifies the process of requesting and donating blood. The application provides two dedicated user experiences:

- **Donors** can discover active blood requests and mark requests as fulfilled after donating.
- **Receivers** can create blood requests, manage their requests, and monitor their activity.

The project follows a client-server architecture consisting of:

- **Frontend:** React Native (Expo)
- **Backend:** Django REST Framework (REST API)

---

## ✨ Features

### 🔐 Authentication

- User registration
- Secure login using email or phone number
- JWT authentication
- Automatic token refresh
- Persistent login using Async Storage

---

### 👥 Role-Based Experience

Users choose their role during onboarding.

#### Donor

- Browse open blood requests
- View request details
- Mark requests as fulfilled
- Manage donor profile

#### Receiver

- Create blood requests
- Track submitted requests
- Manage personal information

---

### 🩸 Blood Request Management

Receivers can create detailed blood requests including:

- Blood group
- Required units
- Hospital / location
- Needed date
- Additional notes

Donors can:

- Browse available requests
- View request information
- Fulfill requests

---

### 🏠 Home Dashboard

- Personalized welcome section
- Role-aware dashboard
- Blood availability overview
- Recent activity

---

### 👤 Profile Management

Users can:

- Update profile information
- Upload profile photo
- Upload ID verification document (PDF)
- Edit account details

---

## 🚧 Current Development Status

The project has successfully reached the **Core MVP** stage.

### ✅ Completed

- Authentication system
- User onboarding
- Role-based navigation
- Dashboard
- Blood request workflow
- Profile management
- Django REST APIs
- JWT authentication
- File upload support
- API routing

### 🚧 In Progress

- Notifications and alerts
- Donor finder
- Location-based matching
- Real-time availability updates
- UI refinement
- Testing
- Deployment preparation

---

# 🛠 Tech Stack

## Frontend

- React Native
- Expo
- Expo Router
- TypeScript
- NativeWind
- Async Storage
- Expo Image Picker
- Expo Document Picker

---

## Backend

- Django
- Django REST Framework
- SimpleJWT
- SQLite (Development)

---

# 📂 Project Structure

```
BloodBridge
│
├── backend/
│   ├── core/
│   ├── users/
│   ├── requests/
│   ├── notifications/
│   ├── donors/
│   └── manage.py
│
├── blood_bridge/
│   ├── app/
│   │   ├── auth/
│   │   ├── tabs/
│   │   └── ...
│   ├── assets/
│   ├── components/
│   ├── lib/
│   └── package.json
│
└── README.md
```

---

# ⚙️ Backend Setup

Clone the repository

```bash
git clone https://github.com/yourusername/BloodBridge.git
cd BloodBridge
```

Create a virtual environment

```bash
cd backend

python -m venv env
```

Activate the environment

### Windows

```bash
env\Scripts\activate
```

### Linux / macOS

```bash
source env/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run migrations

```bash
python manage.py migrate
```

Start the backend server

```bash
python manage.py runserver
```

The backend will be available at

```
http://127.0.0.1:8000/api/
```

---

# 📱 Frontend Setup

Navigate to the mobile application

```bash
cd blood_bridge
```

Install packages

```bash
npm install
```

Run Expo

```bash
npx expo start
```

---

### Android Emulator

Use

```
http://10.0.2.2:8000/api
```

instead of

```
http://127.0.0.1:8000/api
```

for API requests.

---

# 🔗 API Modules

The backend is organized into dedicated Django apps.

| Module | Description |
|---------|-------------|
| Users | Authentication & profile management |
| Requests | Blood request creation and management |
| Donors | Donor profiles and matching |
| Notifications | Alerts and notification APIs |
| Core | Project settings and URL routing |

---

# 📱 Application Flow

```text
Onboarding
      │
      ▼
Authentication
      │
      ▼
Choose Role
      │
 ┌───────────────┐
 │               │
 ▼               ▼
Donor         Receiver
 │               │
 ▼               ▼
Browse       Create
Requests     Request
 │               │
 ▼               ▼
Fulfill      Manage
Request      Requests
```

---

# 🎯 Upcoming Features

- Push notifications
- Blood donor finder
- Google Maps integration
- Nearby donor matching
- Live availability updates
- Search & filtering
- Admin dashboard
- Production deployment
- Performance optimization
- Unit & integration testing

---

# 📸 Screenshots

Add screenshots here.

```
screenshots/
├── login.png
├── dashboard.png
├── create-request.png
├── requests.png
└── profile.png
```

Example:

| Login | Dashboard |
|-------|-----------|
| ![](screenshots/login.png) | ![](screenshots/dashboard.png) |

---

# 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch

```bash
git checkout -b feature/new-feature
```

3. Commit your changes

```bash
git commit -m "Add new feature"
```

4. Push the branch

```bash
git push origin feature/new-feature
```

5. Open a Pull Request

---

# 📄 License

This project is licensed under the MIT License.

---

# 👨‍💻 Authors

Developed by the BloodBridge Team.

If you found this project helpful, consider giving it a ⭐ on GitHub.
