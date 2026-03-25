AI Wardrobe Advisor — Prototype (React + Flask)

Run backend:
  cd backend
  python -m venv venv
  source venv/bin/activate  # Windows: venv\Scripts\activate
  pip install -r requirements.txt
  cp .env.example .env
  # add OPENWEATHER_API_KEY in .env
  python app.py

Run frontend:
  cd frontend
  npm install
  npm start

The frontend proxies API calls to http://localhost:5000 via package.json proxy.