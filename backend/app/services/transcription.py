import torch
import librosa
import os
from pathlib import Path
from typing import List, Dict, Optional
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline
from dotenv import load_dotenv

load_dotenv()


class TranscriptionService:
    """Service for transcribing audio using Whisper model"""

    def __init__(self):
        self.model_id = os.getenv("WHISPER_MODEL_ID", "openai/whisper-large-v3")
        self.device = self._get_device()
        self.min_duration = float(os.getenv("MIN_AUDIO_DURATION", "5.0"))
        self.model = None
        self.processor = None
        self.pipe = None

    def _get_device(self) -> str:
        """Determine the best available device"""
        device_setting = os.getenv("WHISPER_DEVICE", "auto")

        if device_setting == "auto":
            if torch.cuda.is_available():
                return "cuda:0"
            elif torch.backends.mps.is_available():
                return "mps"
            else:
                return "cpu"
        return device_setting

    def _load_model(self):
        """Lazy load the Whisper model"""
        if self.pipe is not None:
            return

        print(f"Loading Whisper model: {self.model_id} on {self.device}")

        torch_dtype = torch.float16 if self.device != "cpu" else torch.float32

        self.model = AutoModelForSpeechSeq2Seq.from_pretrained(
            self.model_id,
            torch_dtype=torch_dtype,
            low_cpu_mem_usage=True,
            use_safetensors=True,
        )
        self.model.to(self.device)

        self.processor = AutoProcessor.from_pretrained(self.model_id)

        self.pipe = pipeline(
            "automatic-speech-recognition",
            model=self.model,
            tokenizer=self.processor.tokenizer,
            feature_extractor=self.processor.feature_extractor,
            max_new_tokens=128,
            chunk_length_s=30,
            batch_size=16,
            return_timestamps=True,
            torch_dtype=torch_dtype,
            device=self.device,
        )

        print("✅ Whisper model loaded successfully")

    def transcribe(
        self,
        audio_path: str,
        return_timestamps: bool = True,
        min_duration: Optional[float] = None
    ) -> Dict:
        """
        Transcribe audio file with anti-hallucination safeguards

        Args:
            audio_path: Path to audio file
            return_timestamps: Whether to return timestamp information
            min_duration: Minimum audio duration in seconds (default 5s)

        Returns:
            Dictionary with transcription results including text and timestamps

        Raises:
            ValueError: If audio is too short or quality is insufficient
        """
        self._load_model()

        # Load audio file
        audio, sample_rate = librosa.load(audio_path, sr=16000)
        duration = len(audio) / sample_rate

        # Use configured minimum duration if not provided
        min_dur = min_duration if min_duration is not None else self.min_duration

        # Validate minimum duration to reduce hallucination risk
        if duration < min_dur:
            raise ValueError(
                f"Audio too short ({duration:.1f}s). Minimum {min_dur}s required. "
                "Short clips are prone to hallucination."
            )

        # Transcribe with anti-hallucination parameters
        result = self.pipe(
            audio,
            return_timestamps=return_timestamps,
            generate_kwargs={
                "task": "transcribe",
                "language": None,  # Auto-detect language
                "condition_on_previous_text": False,  # Reduce hallucination
                "no_speech_threshold": 0.6,  # Skip non-speech segments
                "logprob_threshold": -1.0,  # Filter low-confidence output
                "compression_ratio_threshold": 2.4,  # Detect repetitive hallucination
            }
        )

        # Detect potential hallucination patterns
        text = result.get("text", "").strip()
        if self._is_likely_hallucination(text, duration):
            raise ValueError(
                "Transcription quality check failed. Audio may contain "
                "excessive silence, noise, or non-speech content."
            )

        # Process chunks if timestamps are available
        segments = []
        if return_timestamps and "chunks" in result:
            for idx, chunk in enumerate(result["chunks"]):
                segments.append({
                    "segment_index": idx,
                    "start_time": chunk["timestamp"][0] or 0.0,
                    "end_time": chunk["timestamp"][1] or duration,
                    "text": chunk["text"].strip(),
                })
        else:
            # If no chunks, create single segment
            segments.append({
                "segment_index": 0,
                "start_time": 0.0,
                "end_time": duration,
                "text": text,
            })

        return {
            "text": text,
            "segments": segments,
            "duration": duration,
            "language": result.get("language", "unknown"),
        }

    def _is_likely_hallucination(self, text: str, duration: float) -> bool:
        """
        Detect common hallucination patterns

        Args:
            text: Transcribed text
            duration: Audio duration in seconds

        Returns:
            True if text appears to be hallucinated
        """
        if not text or len(text) < 3:
            return True

        # Check for suspiciously high word rate (hallucination often produces verbose output)
        words = text.split()
        words_per_second = len(words) / max(duration, 1.0)
        if words_per_second > 5.0:  # Human speech rarely exceeds 3-4 words/second
            return True

        # Check for excessive repetition
        if len(set(words)) < len(words) * 0.3:  # Less than 30% unique words
            return True

        return False

    def get_audio_duration(self, audio_path: str) -> float:
        """Get duration of audio file in seconds"""
        audio, sample_rate = librosa.load(audio_path, sr=None)
        return len(audio) / sample_rate


# Global instance
transcription_service = TranscriptionService()
