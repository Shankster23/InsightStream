import torch
from transformers import pipeline
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class SummarizationService:
    """Service for summarizing meeting transcripts using BART"""

    def __init__(self):
        self.model_id = os.getenv("SUMMARIZATION_MODEL_ID", "facebook/bart-large-cnn")
        self.device = self._get_device()
        self.pipeline = None

    def _get_device(self) -> str:
        """Determine the best available device"""
        device_setting = os.getenv("SUMMARIZATION_DEVICE", "auto")

        if device_setting == "auto":
            if torch.cuda.is_available():
                return "cuda:0"
            elif torch.backends.mps.is_available():
                return "mps"
            else:
                return "cpu"
        return device_setting

    def _load_model(self):
        """Lazy load the summarization model"""
        if self.pipeline is not None:
            return

        print(f"Loading summarization model: {self.model_id} on {self.device}")

        self.pipeline = pipeline(
            "summarization",
            model=self.model_id,
            device=self.device if self.device != "mps" else -1,  # MPS not supported by pipeline
        )

        print("✅ Summarization model loaded successfully")

    def summarize(self, text: str, max_length: Optional[int] = 150, min_length: Optional[int] = 50) -> str:
        """
        Summarize text using BART

        Args:
            text: Text to summarize
            max_length: Maximum length of summary
            min_length: Minimum length of summary

        Returns:
            Summarized text
        """
        self._load_model()

        # BART has a max input length of ~1024 tokens
        # For longer texts, we'll chunk and summarize
        if len(text.split()) > 900:
            # Split into chunks
            words = text.split()
            chunk_size = 800
            chunks = [' '.join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]

            # Summarize each chunk
            summaries = []
            for chunk in chunks:
                result = self.pipeline(
                    chunk,
                    max_length=max_length,
                    min_length=min_length,
                    do_sample=False
                )
                summaries.append(result[0]['summary_text'])

            # If we have multiple summaries, combine and summarize again
            if len(summaries) > 1:
                combined = ' '.join(summaries)
                if len(combined.split()) > 900:
                    # Just concatenate if still too long
                    return ' '.join(summaries)
                else:
                    result = self.pipeline(
                        combined,
                        max_length=max_length,
                        min_length=min_length,
                        do_sample=False
                    )
                    return result[0]['summary_text']
            else:
                return summaries[0]
        else:
            result = self.pipeline(
                text,
                max_length=max_length,
                min_length=min_length,
                do_sample=False
            )
            return result[0]['summary_text']


# Global instance
summarization_service = SummarizationService()
