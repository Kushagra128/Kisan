from sentence_transformers import SentenceTransformer
from typing import List, Optional
import logging
import os
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Singleton service for generating text embeddings using Sentence Transformers"""

    _instance: Optional['EmbeddingGenerator'] = None
    _model: Optional[SentenceTransformer] = None

    # Using multilingual model for proper Hindi support
    # Model size: ~420MB, supports 50+ languages including Hindi
    MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    EMBEDDING_DIMENSION = 384
    
    # Memory limit flag - set to True to disable model loading on memory-constrained environments
    DISABLE_MODEL_LOADING = os.getenv('DISABLE_EMBEDDINGS', 'false').lower() == 'true'

    def __new__(cls):
        """Implement singleton pattern - only one instance exists"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """Initialize but don't load model yet (lazy loading)"""
        # Model will be loaded on first use to save memory
        pass

    def load_model(self) -> None:
        """Load the Sentence Transformer model (called once at startup)
        
        Uses CACHE_DIR environment variable or default path for model caching.
        Sets _model to None on failure to enable fallback search.
        """
        # Check if embeddings are disabled (for memory-constrained environments)
        if self.DISABLE_MODEL_LOADING:
            logger.warning("Embedding model loading is disabled (DISABLE_EMBEDDINGS=true)")
            logger.warning("Using keyword-based search only")
            self._model = None
            return
            
        try:
            # Get cache directory from environment variable or use default
            cache_dir = os.getenv('CACHE_DIR', os.path.join(os.path.expanduser('~'), '.cache', 'sentence_transformers'))
            
            logger.info(f"Loading Sentence Transformer model: {self.MODEL_NAME}")
            logger.info(f"Using cache directory: {cache_dir}")
            
            # Load model with cache_folder parameter and device='cpu' to reduce memory
            self._model = SentenceTransformer(
                self.MODEL_NAME, 
                cache_folder=cache_dir,
                device='cpu'
            )
            
            # Move model to CPU and set to eval mode to reduce memory
            self._model.eval()
            
            logger.info(f"Model {self.MODEL_NAME} loaded successfully on CPU")
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}", exc_info=True)
            self._model = None
            logger.warning("Model set to None - fallback search will be used")

    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding for a single text string

        Args:
            text: Input text (up to 512 tokens)

        Returns:
            List of 384 floats representing the embedding, or None if generation fails
        """
        # If embeddings are disabled, return None immediately
        if self.DISABLE_MODEL_LOADING:
            return None
            
        start_time = time.time()
        try:
            # Lazy load model on first use
            if self._model is None:
                logger.info("Model not loaded, loading now...")
                self.load_model()
                
            # Validate input
            if not text or not text.strip():
                logger.warning("Empty text provided for embedding")
                return None

            # Check if model is loaded
            if self._model is None:
                logger.error("Model not loaded, cannot generate embedding")
                return None

            # Truncate if necessary (character limit as safety measure)
            if len(text) > 10000:
                text = text[:10000]
                logger.warning(f"Text truncated to 10000 characters")

            # Generate embedding with normalization
            embedding = self._model.encode(text, convert_to_numpy=True, normalize_embeddings=True)
            
            # Log performance
            elapsed_time = (time.time() - start_time) * 1000  # Convert to milliseconds
            logger.info(f"Embedding generation took {elapsed_time:.2f}ms")
            if elapsed_time > 200:
                logger.warning(f"Embedding generation exceeded 200ms threshold: {elapsed_time:.2f}ms")
            
            return embedding.tolist()

        except Exception as e:
            logger.error(f"Embedding generation failed: {str(e)}", exc_info=True)
            return None

    def generate_embeddings_batch(self, texts: List[str]) -> List[Optional[List[float]]]:
        """
        Generate embeddings for multiple texts efficiently

        Args:
            texts: List of input texts

        Returns:
            List of embeddings (each is a list of 384 floats or None if generation fails)
        """
        try:
            # Check if model is loaded
            if self._model is None:
                logger.error("Model not loaded, cannot generate embeddings")
                return [None] * len(texts)

            # Filter and validate texts
            valid_texts = []
            valid_indices = []
            for i, text in enumerate(texts):
                if text and text.strip():
                    # Truncate if necessary
                    if len(text) > 10000:
                        text = text[:10000]
                        logger.warning(f"Text at index {i} truncated to 10000 characters")
                    valid_texts.append(text)
                    valid_indices.append(i)
                else:
                    logger.warning(f"Empty text at index {i}, skipping")

            # Generate embeddings for valid texts
            if not valid_texts:
                logger.warning("No valid texts to process")
                return [None] * len(texts)

            embeddings_array = self._model.encode(valid_texts, convert_to_numpy=True, normalize_embeddings=True)

            # Map embeddings back to original indices
            results = [None] * len(texts)
            for i, embedding in zip(valid_indices, embeddings_array):
                results[i] = embedding.tolist()

            return results

        except Exception as e:
            logger.error(f"Batch embedding generation failed: {str(e)}", exc_info=True)
            return [None] * len(texts)

    def is_model_loaded(self) -> bool:
        """
        Check if model is loaded and ready

        Returns:
            True if model is loaded, False otherwise
        """
        return self._model is not None


# Global instance
embedding_generator = EmbeddingGenerator()
