import os
import wave
import json
import logging
import tempfile
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class VoiceService:
    """Offline Hindi STT using Vosk"""

    _instance: Optional["VoiceService"] = None
    _model = None
    _model_loaded: bool = False

    # Supported model paths (checks in order)
    MODEL_SEARCH_PATHS = [
        Path(__file__).parent / "vosk-model-small-hi-0.22",
        Path(__file__).parent / "KisanAPI-Backend" / "vosk-model-small-hi-0.22",
        Path.home() / "vosk-model-small-hi-0.22",
    ]

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load_model(self) -> bool:
        """Load Vosk Hindi model. Returns True if successful."""
        if self._model_loaded:
            return True

        # Allow override via env var
        env_path = os.getenv("VOSK_MODEL_PATH")
        if env_path:
            self.MODEL_SEARCH_PATHS.insert(0, Path(env_path))

        model_path = None
        for path in self.MODEL_SEARCH_PATHS:
            if path.exists():
                model_path = path
                break

        if model_path is None:
            logger.warning(
                "Vosk Hindi model not found. Voice transcription will be unavailable. "
                "Download from: https://alphacephei.com/vosk/models "
                "and place 'vosk-model-small-hi-0.22' in the project root."
            )
            return False

        try:
            from vosk import Model, SetLogLevel
            SetLogLevel(-1)  # Suppress Vosk verbose logs
            self._model = Model(str(model_path))
            self._model_loaded = True
            logger.info(f"Vosk Hindi model loaded from: {model_path}")
            return True
        except ImportError:
            logger.error("vosk package not installed. Run: pip install vosk")
            return False
        except Exception as e:
            logger.error(f"Failed to load Vosk model: {e}")
            return False

    def is_model_loaded(self) -> bool:
        return self._model_loaded

    def transcribe(self, audio_bytes: bytes, sample_rate: int = 16000) -> Optional[str]:
        """
        Transcribe audio bytes to text.

        Args:
            audio_bytes: Raw PCM audio (16-bit, mono) or WAV file bytes
            sample_rate:  Sample rate in Hz (default 16000)

        Returns:
            Transcribed text string, or None on failure
        """
        if not self._model_loaded:
            if not self.load_model():
                return None

        try:
            from vosk import KaldiRecognizer

            # Write to a temp WAV file so we can read it back properly
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                tmp.write(audio_bytes)
                tmp_path = tmp.name

            try:
                with wave.open(tmp_path, "rb") as wf:
                    actual_rate = wf.getframerate()
                    channels = wf.getnchannels()
                    sampwidth = wf.getsampwidth()

                    if channels != 1:
                        logger.warning(f"Audio has {channels} channels; expected mono (1)")
                    if sampwidth != 2:
                        logger.warning(f"Audio sample width is {sampwidth} bytes; expected 2 (16-bit)")

                    rec = KaldiRecognizer(self._model, actual_rate)
                    rec.SetWords(True)

                    results = []
                    while True:
                        data = wf.readframes(4000)
                        if not data:
                            break
                        if rec.AcceptWaveform(data):
                            part = json.loads(rec.Result())
                            if part.get("text"):
                                results.append(part["text"])

                    # Get final result
                    final = json.loads(rec.FinalResult())
                    if final.get("text"):
                        results.append(final["text"])

                transcript = " ".join(results).strip()
                logger.info(f"Transcription result: '{transcript}'")
                return transcript if transcript else None

            finally:
                os.unlink(tmp_path)

        except Exception as e:
            logger.error(f"Transcription failed: {e}", exc_info=True)
            return None


# Global singleton
voice_service = VoiceService()
