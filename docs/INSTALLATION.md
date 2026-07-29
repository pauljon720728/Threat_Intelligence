# Installation Guide (Local Development)

## Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 15+

## Backend Setup
1. Navigate to the `backend` directory.
2. Create a virtual environment: `python -m venv venv`
3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Copy the `.env.example` file in the root to `.env` and configure your local `DATABASE_URL`.
6. Start the server: `uvicorn app.main:app --reload`
*Note: The first time you make a request to an AI endpoint, the backend will download several gigabytes of Transformer models from Hugging Face. Please be patient.*

## Frontend Setup
1. Navigate to the `frontend` directory.
2. Install dependencies: `npm install`
3. Start the Vite dev server: `npm run dev`
4. Access the React app at `http://localhost:3000` (or the port specified by Vite).
