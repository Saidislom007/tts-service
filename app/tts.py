# app/tts.py
from TTS.api import TTS # pyright: ignore[reportMissingImports]
import io
import tempfile
import threading

# global state
_model: TTS | None = None
_available_speakers: list[str] = []
_lock = threading.Lock()

MODEL_NAME = "tts_models/en/vctk/vits"
DEFAULT_SPEAKER = "p225"


def load_model() -> None:
    """
    Server startida modelni 1 marta yuklaydi
    Thread-safe
    """
    global _model, _available_speakers

    if _model is not None:
        return

    with _lock:
        if _model is not None:
            return

        print("🔊 Loading VCTK multi-speaker TTS model...")
        _model = TTS(
            model_name=MODEL_NAME,
            progress_bar=True,
            gpu=False,
        )

        # speaker listni modeldan olish (ENG TO‘G‘RI YO‘L)
        try:
            _available_speakers = list(_model.speakers)
        except Exception:
            _available_speakers = [DEFAULT_SPEAKER]

        print(f"✅ Model loaded. Speakers count: {len(_available_speakers)}")


def get_available_speakers() -> list[str]:
    if _model is None:
        load_model()
    return _available_speakers


def synthesize_to_buffer(text: str, speaker: str | None = None) -> io.BytesIO:
    """
    Text → WAV BytesIO
    """
    if not text.strip():
        raise ValueError("Text is empty")

    if _model is None:
        load_model()

    # speaker validatsiyasi
    if speaker not in _available_speakers:
        speaker = DEFAULT_SPEAKER

    buffer = io.BytesIO()

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as tmpfile:
        _model.tts_to_file(
            text=text,
            speaker=speaker,
            file_path=tmpfile.name,
        )

        tmpfile.seek(0)
        buffer.write(tmpfile.read())

    buffer.seek(0)
    return buffer
