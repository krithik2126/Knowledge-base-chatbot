from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

def ingest():
    # Load all .txt files from the knowledge_docs folder
    loader = DirectoryLoader('./knowledge_docs', glob="**/*.txt", loader_cls=TextLoader)
    docs = loader.load()

    # Use sentence-transformer for embeddings
    embed_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")

    # Store embeddings using Chroma vector database
    vectordb = Chroma.from_documents(docs, embed_model, persist_directory="./chroma_db")
    vectordb.persist()

if __name__ == "__main__":
    ingest()
