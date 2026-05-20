"""
utils/stt_handler.py
Speech-to-Text using SpeechRecognition library (Google Web Speech API backend).
Accepts uploaded audio file objects from Streamlit.
"""

import io
import os
import tempfile

try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except ImportError:
    SR_AVAILABLE = False

try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False


class STTHandler:
    """Converts audio files to text using SpeechRecognition."""

    def transcribe(self, audio_file, lang: str = "en-US") -> str | None:
        """
        Transcribe an uploaded audio file.
        audio_file: Streamlit UploadedFile object
        Returns transcribed text or None.
        """
        if not SR_AVAILABLE:
            return "[SpeechRecognition not installed — pip install SpeechRecognition]"

        recognizer = sr.Recognizer()

        # Save to temp file
        suffix = os.path.splitext(audio_file.name)[-1].lower()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio_file.read())
            tmp_path = tmp.name

        # Convert non-WAV to WAV if pydub available
        wav_path = tmp_path
        if suffix != ".wav" and PYDUB_AVAILABLE:
            try:
                audio_seg = AudioSegment.from_file(tmp_path)
                wav_path = tmp_path.replace(suffix, ".wav")
                audio_seg.export(wav_path, format="wav")
            except Exception:
                pass

        try:
            with sr.AudioFile(wav_path) as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data, language=lang)
            return text
        except sr.UnknownValueError:
            return "[Could not understand audio]"
        except sr.RequestError as e:
            return f"[API error: {e}]"
        except Exception as e:
            return f"[Error: {e}]"
        finally:
            # Clean up temp files
            for p in [tmp_path, wav_path]:
                try:
                    os.unlink(p)
                except Exception:
                    pass
