# 🚀 QuestionForge AI

[![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev/)

**QuestionForge AI** is a sophisticated full-stack platform designed for AI-assisted pedagogical assessment. It streamlines the creation of application-based question papers, provides deep analysis of exam content based on Bloom's Taxonomy, and automates the evaluation of student answer sheets.

---

## ✨ Key Features

- **🎯 Question Generation**: Automatically generate application-based question papers tailored to MU level standards.
- **📊 Pedagogical Analysis**: Analyze question papers for:
  - Bloom's Taxonomy levels
  - Difficulty distribution
  - Estimated completion time
  - Student readiness metrics
- **📝 Automated Evaluation**: Evaluate scanned PDF answer sheets or text submissions with detailed feedback.
- **📂 PDF Integration**: Native support for uploading and parsing PDF question papers and answer sheets.
- **⚡ Hybrid AI Logic**: Utilizes advanced LLMs (Gemini/GPT) with robust fallback heuristics for offline or quota-limited scenarios.

---

## 🏗️ Project Structure

```text
├── app/        # React + TypeScript + Vite Frontend
├── backend/    # FastAPI Python Backend
├── model/      # Data science notebooks and experimentation
└── tests/      # Comprehensive E2E and unit testing suite
```

---

## 🛠️ Tech Stack

- **Frontend**: React 18, TypeScript, Tailwind CSS, Vite, Lucide React (Icons).
- **Backend**: FastAPI, Pydantic, Python 3.12, PDFPlumber (Parsing).
- **AI/ML**: Google Gemini API integration with local fallback logic.

---

## 🚀 Getting Started

### Prerequisites

- **Node.js**: v18 or higher
- **Python**: v3.12 or higher
- **Git**: For version control

### 📦 Installation

#### 1. Clone the Repository
```bash
git clone https://github.com/RalphJosehDsouza/QuesitongenAI.git
cd QuesitongenAI
```

#### 2. Frontend Setup
```bash
cd app
npm install
```

#### 3. Backend Setup
```bash
cd ../backend
python -m venv .venv
# Windows
.\.venv\Scripts\Activate.ps1
# Unix/macOS
source .venv/bin/activate

pip install -e .
```

---

## 🏃 Running the Application

### 🟢 Start Backend
```bash
cd backend
# Ensure venv is active
uvicorn app.main:app --reload
```
*API Documentation available at: `http://localhost:8000/docs`*

### 🔵 Start Frontend
```bash
cd app
npm run dev
```
*Access the UI at: `http://localhost:5173`*

---

## 🧪 Testing

The project includes a comprehensive test suite to ensure reliability.

```bash
# Run backend tests
cd backend
pytest
```

---

## 📄 License

This project is licensed under the MIT License.

---
*Developed with ❤️ for modern education.*
