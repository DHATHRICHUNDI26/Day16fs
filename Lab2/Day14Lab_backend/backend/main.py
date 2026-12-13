
import asyncio
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from backend.schemas import TicketInput
from backend.ai_service import generate_triage


app = FastAPI(
    title="AI Ticket Triage API",
    description="AI-powered ticket classification with human override",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "AI Ticket Triage API is running"
    }


@app.post("/triage")
async def triage_ticket(ticket: TicketInput):

    try:
        # Run blocking Gemini request without blocking
        # the FastAPI event loop.
        suggestion, metrics = await asyncio.wait_for(
            asyncio.to_thread(generate_triage, ticket),
            timeout=20
        )

        return {
            "status": "success",
            "triage_mode": "ai",
            "suggestion": suggestion.model_dump(mode="json"),
            "metrics": metrics
        }

    except Exception as exc:

        # AI unavailable: provide manual triage fallback.
        return {
            "status": "fallback",
            "triage_mode": "manual",
            "suggestion": None,
            "message": (
                "AI triage is temporarily unavailable. "
                "Please classify the ticket manually."
            ),
            "error_type": type(exc).__name__
        }
