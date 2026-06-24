from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import pandas as pd
from datetime import datetime
from classifier import TicketClassifier

app = FastAPI(title="Support Ticket Classifier API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

classifier = TicketClassifier()
try:
    classifier.load()
    print("Model loaded successfully!")
except:
    print("Training new model...")
    df = pd.read_csv('../dataset/support_tickets.csv')
    classifier.train(df)
    classifier.save()

tickets_db = []
ticket_counter = 1

class TicketRequest(BaseModel):
    text: str
    customer_id: Optional[str] = None
    customer_email: Optional[str] = None

class TicketResponse(BaseModel):
    id: int
    text: str
    category: str
    priority: str
    category_confidence: float
    priority_confidence: float
    all_categories: dict
    all_priorities: dict
    timestamp: str
    status: str

class StatsResponse(BaseModel):
    total_tickets: int
    categories: dict
    priorities: dict
    avg_confidence: float

@app.post("/classify", response_model=TicketResponse)
async def classify_ticket(ticket: TicketRequest):
    global ticket_counter

    if not ticket.text or len(ticket.text.strip()) < 5:
        raise HTTPException(status_code=400, detail="Ticket text too short")

    result = classifier.predict(ticket.text)

    ticket_record = {
        'id': ticket_counter,
        'text': ticket.text,
        'category': result['category'],
        'priority': result['priority'],
        'category_confidence': result['category_confidence'],
        'priority_confidence': result['priority_confidence'],
        'all_categories': result['all_categories'],
        'all_priorities': result['all_priorities'],
        'timestamp': datetime.now().isoformat(),
        'status': 'New',
        'customer_id': ticket.customer_id,
        'customer_email': ticket.customer_email
    }

    tickets_db.append(ticket_record)
    ticket_counter += 1

    return TicketResponse(**ticket_record)

@app.post("/classify-batch")
async def classify_batch(tickets: List[TicketRequest]):
    results = []
    for ticket in tickets:
        result = await classify_ticket(ticket)
        results.append(result)
    return results

@app.get("/tickets")
async def get_tickets():
    return tickets_db

@app.get("/stats", response_model=StatsResponse)
async def get_stats():
    if not tickets_db:
        return StatsResponse(
            total_tickets=0,
            categories={},
            priorities={},
            avg_confidence=0
        )

    categories = {}
    priorities = {}
    total_confidence = 0

    for t in tickets_db:
        cat = t['category']
        pri = t['priority']
        categories[cat] = categories.get(cat, 0) + 1
        priorities[pri] = priorities.get(pri, 0) + 1
        total_confidence += (t['category_confidence'] + t['priority_confidence']) / 2

    avg_confidence = total_confidence / len(tickets_db)

    return StatsResponse(
        total_tickets=len(tickets_db),
        categories=categories,
        priorities=priorities,
        avg_confidence=round(avg_confidence, 2)
    )

@app.get("/health")
async def health_check():
    return {"status": "healthy", "model_loaded": True}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
