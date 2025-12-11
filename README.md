# AI-Powered Medicine Scheduler Full Stack Application

A full-stack web application that uses Google's Gemini 1.5 Pro AI model to analyze images of medicine labels or prescriptions. It intelligently parses complex schedules (including tapering doses or changing frequencies over different phases), generates a specific timetable, and saves individual doses to a PostgreSQL database for daily management.

## ✨ Features

* **AI Image Analysis:** Upload an image of a medicine list, and Gemini AI extracts medicine names, general notes, and complex schedule structures.
* **Complex Schedule Support:** Handles varying frequencies across different duration phases (e.g., "Phase 1: Every 8 hours for 3 days", followed by "Phase 2: Every 12 hours for 5 days").
* **Interactive Review Drafts:** Review and modify the AI's findings before generating the final schedule. You can add, edit, or remove schedule phases.
* **Full Calendar Generation:** Generates specific dose times based on a user-defined start date and time.
* **Persistent Storage:** Saves all generated individual doses to a PostgreSQL database.
* **Daily Dashboard View:** View scheduled doses for any specific date.
* **Dose Management (CRUD):** Edit the specific time of a dose or delete individual doses directly from the UI.

## 🛠️ Tech Stack

| Component | Technology | Description |
|:---|:---|:---|
| **Frontend** | Next.js (React) | App Router framework using TypeScript. |
| **Styling** | Tailwind CSS | Utility-first CSS framework. |
| **Backend** | FastAPI (Python) | High-performance async web framework. |
| **Database** | PostgreSQL | Robust relational database run via Docker. |
| **ORM** | SQLAlchemy (Async) | Python SQL toolkit and Object Relational Mapper (using `asyncpg`). |
| **AI Model** | Google Gemini 1.5 Pro | Multimodal AI for image analysis. |

---

## 📋 Prerequisites

Before starting, ensure you have the following installed on your machine:

1. **Docker Desktop** (running)
2. **Node.js** (v20.9.0 or higher)
3. **Python** (v3.9 or higher)
4. A **Google AI Studio API Key** ([Get one here](https://aistudio.google.com/))

---

## 🚀 Installation & Setup Guide

Follow these steps in order to get the application running.

### Step 1: Start the Database (Docker)

Open a terminal and run this command to start a PostgreSQL container with persistent volume storage.

*Note: If port 5432 is already in use on your machine, change `-p 5432:5432` to something like `-p 5433:5432` and update the backend `.env` file accordingly later.*

```bash
docker run -d \
  --name med-postgres-db \
  -p 5432:5432 \
  -e POSTGRES_USER=med_user \
  -e POSTGRES_PASSWORD=med_password \
  -e POSTGRES_DB=med_scheduler \
  -v med_pgdata:/var/lib/postgresql/data \
  postgres:15-alpine
```

### Step 2: Set up the Backend (FastAPI)

1. Open a new terminal and navigate to the `backend` directory.

   ```bash
   cd backend
   ```

2. **Create and activate a Python virtual environment:**

   ```bash
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate

   # Windows
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Create the `.env` file:**
   Create a file named `.env` inside the `backend` folder and add your configuration. **Replace `YOUR_GOOGLE_API_KEY` with your actual key.** Ensure the database credentials match the Docker command in Step 1.

   ```env
   GOOGLE_API_KEY=YOUR_GOOGLE_API_KEY

   # Database credentials
   POSTGRES_USER=med_user
   POSTGRES_PASSWORD=med_password
   POSTGRES_SERVER=localhost
   POSTGRES_PORT=5432
   POSTGRES_DB=med_scheduler
   ```

5. **Start the backend server:**

   ```bash
   uvicorn main:app --reload --port 8000
   ```

   *The backend will automatically connect to Docker and create the necessary database tables on the first startup.*

### Step 3: Set up the Frontend (Next.js)

1. Open a **third** terminal and navigate to the `frontend` directory.

   ```bash
   cd frontend
   ```

2. **Install dependencies:**

   ```bash
   npm install
   ```

3. **Start the development server:**

   ```bash
   npm run dev
   ```

---

## 🖥️ How to Use

1. Open your browser and navigate to `http://localhost:3000`.
2. **Stage 1: Upload:** Click the upload area and select an image of a medicine label or list.
3. **Stage 2: Review & Configure:**
   * Wait for Gemini AI to analyze the image.
   * Review the drafted medicines. You can edit names, notes, add new schedule phases, or adjust frequencies/durations for existing phases.
   * Set the master **Plan Start Date** and **First Dose Time**.
   * Click **"Generate & Save Schedule"**. This saves individual doses to the PostgreSQL database.
4. **Stage 3: Dashboard:**
   * Once saved, the app switches to the database view.
   * Use the date picker at the top right to view doses for different days.
   * Use the **Pencil icon** to edit a specific dose's time.
   * Use the **Trash icon** to delete a specific dose.

---

## 📂 Project Structure

```
med-scheduler-full/
├── backend/                 # FastAPI Backend
│   ├── venv/                # Python virtual environment
│   ├── .env                 # Environment variables (API keys, DB creds)
│   ├── database.py          # SQLAlchemy async connection setup
│   ├── main.py              # API Endpoints and app configuration
│   ├── models.py            # SQLAlchemy DB Database Models
│   ├── requirements.txt     # Python dependencies
│   └── schemas.py           # Pydantic data validation models
│
└── frontend/                # Next.js Frontend
    ├── node_modules/        # Node dependencies
    ├── public/              # Static assets
    ├── src/
    │   └── app/
    │       ├── globals.css  # Global styles and Tailwind directives
    │       ├── layout.tsx   # Root layout definition
    │       ├── page.tsx     # Main application logic and UI components
    │       └── types.ts     # TypeScript interfaces shared across the app
    ├── package.json         # Node.js dependencies and scripts
    └── tailwind.config.ts   # Tailwind configuration
```

## 🔧 Troubleshooting

**Database connection errors:**

* Ensure the Docker container is running: `docker ps`
* Ensure the credentials in `backend/.env` exactly match the values used in the `docker run` command.
* Ensure no other service is using port 5432 on your host machine.

**Timezone errors (e.g., "can't subtract offset-naive..."):**

If you encounter timezone errors in the backend logs during development, it means the database schema might have gotten out of sync with the SQLAlchemy model definitions regarding timezone awareness.

1. Stop the backend server (`Ctrl+C`).
2. Stop and force-remove the docker container: `docker rm -f med-postgres-db`
3. Delete the data volume to reset the DB completely: `docker volume rm med_pgdata`
4. Rerun the Docker run command from Step 1.
5. Restart the backend server. It will recreate the tables correctly.

---

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the issues page.

## 📧 Support

If you have any questions or need help getting started, please open an issue in the repository.