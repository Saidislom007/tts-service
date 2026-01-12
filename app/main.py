# app/main.py
from fastapi import FastAPI, HTTPException, Query# pyright: ignore[reportMissingImports]
from fastapi.responses import StreamingResponse# pyright: ignore[reportMissingImports]
from fastapi.concurrency import run_in_threadpool # pyright: ignore[reportMissingImports]
from fastapi.middleware.cors import CORSMiddleware

from app.schemas import TTSRequest
from app.tts import (
    synthesize_to_buffer,
    load_model,
    get_available_speakers,
)

app = FastAPI(title="Multi-speaker TTS Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 🔥 Modelni FastAPI startup paytida yuklash
@app.on_event("startup")
def startup_event():
    load_model()


@app.post("/tts")
async def tts(
    payload: TTSRequest,
    speaker: str = Query(
        default="p225",
        description="Speaker ID (multi-speaker VCTK model)",
    ),
):
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Empty text")

    speakers = get_available_speakers()
    if speaker not in speakers:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "Invalid speaker",
                "available_speakers": speakers,
            },
        )

    audio_buffer = await run_in_threadpool(
        synthesize_to_buffer,
        text,
        speaker,
    )

    return StreamingResponse(
        audio_buffer,
        media_type="audio/wav",
        headers={
            "Content-Disposition": 'inline; filename="speech.wav"',
        },
    )


@app.get("/voices")
def voices():
    """
    Frontend uchun barcha mavjud speakerlar
    """
    return {
        "model": "vctk-vits",
        "count": len(get_available_speakers()),
        "speakers": get_available_speakers(),
    }


@app.get("/health")
def health():
    return {"status": "alive"}


@app.get("/readiness")
def readiness():
    from app.tts import _model
    return {
        "model_loaded": _model is not None,
        "speakers_loaded": len(get_available_speakers()) if _model else 0,
    }
