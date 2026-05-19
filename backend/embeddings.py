from langchain_huggingface import HuggingFaceEmbeddings

def get_embedding_model():
    """
    Returns the embedding model instance.
    This centralized function makes it easy to switch between local models 
    and API-based models (like OpenAI or Hugging Face Inference API) in the future.
    """
    print("Initializing embedding model...")
    
    # Current implementation: Local Sentence Transformers model
    model = HuggingFaceEmbeddings(
        model_name=r"D:\huggingface_models\hub\models--sentence-transformers--all-MiniLM-L6-v2\snapshots\c9745ed1d9f207416be6d2e6f8de32d1f16199bf",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
    
    return model
