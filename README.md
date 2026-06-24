# Support Ticket Classification System (Python 3.14 Compatible)

AI-powered support ticket classification with pure Python ML - no scikit-learn or NLTK needed!

## Features
- Text cleaning & tokenization (pure Python)
- Automatic category classification (5 categories)
- Smart priority tagging (High/Medium/Low)
- Confidence scoring with probability bars
- Real-time analytics dashboard
- Modern responsive UI

## Tech Stack
- **Backend:** FastAPI, custom Naive Bayes, pandas, numpy
- **Frontend:** HTML5, CSS3, Vanilla JS
- **ML:** Custom TF-IDF + Naive Bayes in pure Python

## Setup & Run

### 1. Install Dependencies (Python 3.14 OK!)
```bash
cd backend
python -m pip install fastapi uvicorn pandas numpy python-multipart
```

### 2. Generate Dataset
```bash
python data.py
```

### 3. Train Model
```bash
python train.py
```

### 4. Start Server
```bash
python app.py
```
API runs at `http://localhost:8000`

### 5. Open Frontend
Open `frontend/index.html` in your browser or use Live Server in VS Code.

## API Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/classify` | POST | Classify single ticket |
| `/classify-batch` | POST | Classify multiple tickets |
| `/tickets` | GET | Get all tickets |
| `/stats` | GET | Get analytics |
| `/health` | GET | Health check |

## Categories
- Technical
- Billing
- Account
- Feature Request
- General Inquiry

## Priorities
- High (red) - Critical issues
- Medium (yellow) - Standard issues
- Low (green) - Non-urgent
