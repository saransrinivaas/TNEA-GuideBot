from sentence_transformers import SentenceTransformer
import os
import pickle

class EmbeddingEngine:
    def __init__(self, model_name='all-MiniLM-L6-v2', cache_dir='cache'):
        self.model = SentenceTransformer(model_name)
        self.cache_dir = cache_dir
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir)

    def get_embeddings(self, texts, cache_key=None):
        """
        Generates embeddings for a list of texts.
        If cache_key is provided, attempts to load from/save to cache.
        """
        if cache_key:
            cache_path = os.path.join(self.cache_dir, f"{cache_key}.pkl")
            if os.path.exists(cache_path):
                with open(cache_path, 'rb') as f:
                    return pickle.load(f)
        
        embeddings = self.model.encode(texts, show_progress_bar=True)
        
        if cache_key:
            cache_path = os.path.join(self.cache_dir, f"{cache_key}.pkl")
            with open(cache_path, 'wb') as f:
                pickle.dump(embeddings, f)
                
        return embeddings

if __name__ == "__main__":
    engine = EmbeddingEngine()
    test_texts = ["Anna University CEG Campus", "PSG College of Technology"]
    embs = engine.get_embeddings(test_texts)
    print(f"Generated embeddings of shape: {embs.shape}")
