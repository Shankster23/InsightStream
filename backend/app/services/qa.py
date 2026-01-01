import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Tuple, Dict, Optional
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class QAService:
    """Service for question answering using embeddings and FAISS"""

    def __init__(self):
        self.embedding_model_id = os.getenv("EMBEDDING_MODEL_ID", "sentence-transformers/all-MiniLM-L6-v2")
        self.embedding_model = None
        self.embeddings_dir = Path(os.getenv("EMBEDDINGS_DIR", "./embeddings"))
        self.embeddings_dir.mkdir(parents=True, exist_ok=True)

    def _load_embedding_model(self):
        """Lazy load the embedding model"""
        if self.embedding_model is not None:
            return

        print(f"Loading embedding model: {self.embedding_model_id}")
        self.embedding_model = SentenceTransformer(self.embedding_model_id)
        print("✅ Embedding model loaded successfully")

    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        Split text into overlapping chunks

        Args:
            text: Text to chunk
            chunk_size: Number of words per chunk
            overlap: Number of words to overlap between chunks

        Returns:
            List of text chunks
        """
        words = text.split()
        chunks = []

        for i in range(0, len(words), chunk_size - overlap):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk:  # Only add non-empty chunks
                chunks.append(chunk)

        return chunks

    def create_index(self, meeting_id: int, segments: List[Dict]) -> str:
        """
        Create FAISS index from transcript segments

        Args:
            meeting_id: Meeting ID
            segments: List of transcript segment dicts with 'text' field

        Returns:
            Path to the saved index file
        """
        self._load_embedding_model()

        # Combine all segment texts
        full_text = ' '.join([seg['text'] for seg in segments])

        # Chunk the text
        chunks = self.chunk_text(full_text)

        if not chunks:
            raise ValueError("No text chunks to index")

        # Generate embeddings
        print(f"Generating embeddings for {len(chunks)} chunks...")
        embeddings = self.embedding_model.encode(chunks)

        # Create FAISS index
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatL2(dimension)
        index.add(embeddings.astype('float32'))

        # Save index and chunks
        index_path = self.embeddings_dir / f"meeting_{meeting_id}.index"
        chunks_path = self.embeddings_dir / f"meeting_{meeting_id}_chunks.txt"

        faiss.write_index(index, str(index_path))

        # Save chunks for retrieval
        with open(chunks_path, 'w') as f:
            for chunk in chunks:
                f.write(chunk + '\n---CHUNK---\n')

        print(f"✅ Index created with {len(chunks)} chunks")
        return str(index_path)

    def search(
        self,
        meeting_id: int,
        query: str,
        top_k: int = 3
    ) -> List[Tuple[str, float]]:
        """
        Search for relevant text chunks using semantic search

        Args:
            meeting_id: Meeting ID
            query: Search query
            top_k: Number of top results to return

        Returns:
            List of (chunk_text, distance) tuples
        """
        self._load_embedding_model()

        index_path = self.embeddings_dir / f"meeting_{meeting_id}.index"
        chunks_path = self.embeddings_dir / f"meeting_{meeting_id}_chunks.txt"

        if not index_path.exists() or not chunks_path.exists():
            raise FileNotFoundError(f"Index not found for meeting {meeting_id}")

        # Load index
        index = faiss.read_index(str(index_path))

        # Load chunks
        with open(chunks_path, 'r') as f:
            chunks = f.read().split('\n---CHUNK---\n')
            chunks = [c.strip() for c in chunks if c.strip()]

        # Generate query embedding
        query_embedding = self.embedding_model.encode([query])

        # Search
        distances, indices = index.search(query_embedding.astype('float32'), top_k)

        # Return results
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(chunks):
                results.append((chunks[idx], float(distance)))

        return results

    def answer_question(
        self,
        meeting_id: int,
        question: str,
        top_k: int = 3
    ) -> Dict:
        """
        Answer a question about a meeting using RAG

        Args:
            meeting_id: Meeting ID
            question: Question to answer
            top_k: Number of context chunks to use

        Returns:
            Dict with answer and sources
        """
        # Search for relevant context
        results = self.search(meeting_id, question, top_k)

        if not results:
            return {
                "answer": "No relevant information found in the meeting.",
                "sources": []
            }

        # For now, return the most relevant chunks as the answer
        # In a full implementation, you'd pass this to an LLM to generate a coherent answer
        context_chunks = [chunk for chunk, _ in results]

        # Simple answer: combine relevant chunks
        answer = "\n\n".join(f"• {chunk}" for chunk in context_chunks[:2])

        return {
            "answer": answer,
            "sources": [
                {"text": chunk, "relevance_score": float(1.0 / (1.0 + distance))}
                for chunk, distance in results
            ]
        }


# Global instance
qa_service = QAService()
