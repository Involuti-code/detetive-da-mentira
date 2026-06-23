import uuid

from fastapi import APIRouter, HTTPException

from backend.agents.llm import evaluate_verdict, interrogate_suspect
from backend.cases.data import get_case, list_cases
from backend.database import (
    close_session,
    create_session,
    get_messages,
    get_session,
    list_sessions,
    save_message,
    update_notes,
)
from backend.models.schemas import (
    ChatRequest,
    NotesRequest,
    StartSessionRequest,
    VerdictRequest,
)

router = APIRouter(prefix="/api")


@router.get("/health")
async def health():
    from backend.config import settings

    return {
        "status": "ok",
        "llm_provider": settings.provider,
        "model": settings.model,
    }


@router.get("/cases")
async def get_cases():
    return list_cases()


@router.get("/cases/{case_id}")
async def get_case_detail(case_id: str):
    case = get_case(case_id)
    if not case:
        raise HTTPException(404, "Caso não encontrado")
    s = case.suspect
    return {
        "id": case.id,
        "title": case.title,
        "difficulty": case.difficulty,
        "briefing": case.briefing,
        "crime_time": case.crime_time,
        "crime_location": case.crime_location,
        "victim": case.victim,
        "stolen_item": case.stolen_item,
        "suspect": {
            "name": s.name,
            "age": s.age,
            "occupation": s.occupation,
            "relationship": s.relationship,
        },
    }


@router.post("/sessions")
async def start_session(body: StartSessionRequest):
    case = get_case(body.case_id)
    if not case:
        raise HTTPException(404, "Caso não encontrado")
    session_id = str(uuid.uuid4())
    session = await create_session(session_id, body.case_id)

    opening = (
        f"*{case.suspect.name} entra na sala de interrogatório e se senta em frente a você.*\n\n"
        f"— Detetive... sei que pareço suspeito, mas estou aqui para cooperar. "
        f"Pode perguntar o que quiser sobre a noite em que {case.stolen_item.split('(')[0].strip()} desapareceu."
    )
    await save_message(session_id, "suspect", opening)

    return {**session, "opening_message": opening}


@router.get("/sessions")
async def get_sessions():
    return await list_sessions()


@router.get("/sessions/{session_id}")
async def get_session_detail(session_id: str):
    session = await get_session(session_id)
    if not session:
        raise HTTPException(404, "Sessão não encontrada")
    messages = await get_messages(session_id)
    case = get_case(session["case_id"])
    return {
        "session": session,
        "messages": messages,
        "case_title": case.title if case else None,
        "suspect_name": case.suspect.name if case else None,
    }


@router.post("/sessions/{session_id}/chat")
async def chat(session_id: str, body: ChatRequest):
    session = await get_session(session_id)
    if not session:
        raise HTTPException(404, "Sessão não encontrada")
    if session["status"] != "active":
        raise HTTPException(400, "Esta sessão já foi encerrada")

    case = get_case(session["case_id"])
    if not case:
        raise HTTPException(404, "Caso não encontrado")

    await save_message(session_id, "detective", body.message)
    history = await get_messages(session_id)
    # Exclude the message we just saved from history passed to LLM
    prior = [m for m in history if m["role"] in ("detective", "suspect")][:-1]

    reply = await interrogate_suspect(case, prior, body.message)
    await save_message(session_id, "suspect", reply)

    return {"reply": reply}


@router.put("/sessions/{session_id}/notes")
async def save_notes(session_id: str, body: NotesRequest):
    session = await get_session(session_id)
    if not session:
        raise HTTPException(404, "Sessão não encontrada")
    await update_notes(session_id, body.notes)
    return {"ok": True}


@router.post("/sessions/{session_id}/verdict")
async def submit_verdict(session_id: str, body: VerdictRequest):
    session = await get_session(session_id)
    if not session:
        raise HTTPException(404, "Sessão não encontrada")
    if session["status"] != "active":
        raise HTTPException(400, "Veredito já foi registrado")

    case = get_case(session["case_id"])
    if not case:
        raise HTTPException(404, "Caso não encontrado")

    messages = await get_messages(session_id)
    summary = "\n".join(
        f"[{m['role']}] {m['content'][:200]}" for m in messages[-12:]
    )

    verdict = await evaluate_verdict(case, body.accusation, summary)
    await close_session(session_id, verdict)

    return {"verdict": verdict}


@router.get("/sessions/{session_id}/hints")
async def get_hints(session_id: str):
    session = await get_session(session_id)
    if not session:
        raise HTTPException(404, "Sessão não encontrada")
    case = get_case(session["case_id"])
    if not case:
        raise HTTPException(404, "Caso não encontrado")

    message_count = len(await get_messages(session_id))
    hints = []
    if message_count >= 3:
        hints.append("Pressione o suspeito sobre o álibi e peça detalhes específicos de horário.")
    if message_count >= 6:
        hints.append(f"Pergunte sobre: {case.suspect.pressure_points[0]}")
    if message_count >= 10:
        hints.append("Confronte o suspeito com contradições entre as respostas dele.")

    return {"hints": hints, "questions_asked": message_count}
