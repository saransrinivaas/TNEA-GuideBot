import faiss
import numpy as np

class RetrievalEngine:
    def __init__(self, dimension):
        self.dimension = dimension
        self.index = faiss.IndexFlatL2(dimension)
        self.documents = []

    def add_documents(self, embeddings, metadata):
        """
        Adds embeddings and corresponding metadata to the FAISS index.
        """
        if len(embeddings) != len(metadata):
            raise ValueError("Size of embeddings and metadata must match.")
        
        self.index.add(np.array(embeddings).astype('float32'))
        self.documents.extend(metadata)

    def search(self, query_embedding, k=5):
        """
        Searches the index for the top k most similar documents.
        """
        D, I = self.index.search(np.array([query_embedding]).astype('float32'), k)
        results = []
        for idx in I[0]:
            if idx != -1 and idx < len(self.documents):
                results.append(self.documents[idx])
        return results

if __name__ == "__main__":
    # Test
    engine = RetrievalEngine(dimension=384)
    dummy_embs = np.random.random((10, 384)).astype('float32')
    dummy_meta = [{"id": i, "text": f"Document {i}"} for i in range(10)]
    engine.add_documents(dummy_embs, dummy_meta)
    
    query = np.random.random((384,)).astype('float32')
    res = engine.search(query, k=3)
    print(f"Top results: {res}")
