# HCP CRM Interaction Logger

A simple CRM tool for logging healthcare professional interactions using AI. Talk to the assistant in natural language to fill out forms instead of typing everything manually.

## Tech Stack

- **Frontend**: React with Redux Toolkit
- **Backend**: FastAPI with LangGraph
- **AI**: Groq (Llama 3.3)
- **Database**: PostgreSQL

## How it works

The UI has two panels:
- Left side shows the interaction form (read-only)
- Right side is a chat interface with an AI assistant

You just type what happened in the chat, and the AI updates the form for you. For example: "I met Dr. Smith today, shared some brochures, sentiment was positive."

## Getting Started

### Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your values:
```
GROQ_API_KEY=your_key_here
GROQ_MODEL=llama-3.3-70b-versatile
DATABASE_URL=postgresql://user:password@localhost:5432/hcp_crm
```

Start the backend:
```bash
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

### Database Setup

Make sure PostgreSQL is running, then:
```bash
cd backend
python3 init_db.py
```

This creates the tables needed to store interaction data.

## What the AI can do

- Log new interactions
- Edit existing ones
- Add materials or samples shared
- Set outcomes and follow-up actions
- Suggest follow-up tasks
- Validate that required fields are filled
- Clear/reset the form

## Example prompts

Try these in the chat:
- "I met Dr. Smith today to discuss Product X. Sentiment was positive, shared brochures."
- "Actually, the name was Dr. Johnson and it was a call, not a meeting."
- "Add sample pack A and the product brochure to materials shared."
- "The doctor asked for clinical trial data. Follow up next week with the efficacy deck."
- "Suggest some follow-up actions for this interaction."

## Project Structure

```
backend/
  app/
    agent.py          # LangGraph agent logic
    main.py           # FastAPI app
    models.py         # Pydantic models
    tools.py          # AI tools
    database.py       # DB connection
    db_models.py      # SQLAlchemy models
  init_db.py         # DB initialization script
frontend/
  src/
    components/       # React components
    store/           # Redux store
    api.js           # API calls
    App.jsx          # Main app
    styles.css       # Styles
```
