from dotenv import load_dotenv
# from langchain_google_genai import ChatGoogleGenerativeAI
from google import genai
import os
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter


load_dotenv()
# gemini = os.getenv("GEMINI_API_KEY")
# chat = ChatGoogleGenerativeAI(api_key=gemini, model="gemini-3.5-flash-lite")
# response = chat.invoke("How are you")
# print(response.text)

client = genai.Client()  #reads GEMINI_API_KEY automatically
# print(client)

#list the all models available in the client
# for m in client.models.list():
    # print(m.name)


# models/gemini-embedding-001
# models/gemini-embedding-2

# 1 list the embedding models
# for m in client.models.list():
#     if "embedding" in m.name:
#         print(m.name)


# Option A: Quick sample text (no file needed)
sample_text = """
Retrieval-Augmented Generation (RAG) improves LLM answers by searching your own documents first.
Instead of relying only on what the model memorized during training, RAG fetches relevant passages
and puts them directly into the prompt.

Chunking is one of the most important steps in RAG.
If chunks are too small, important context is lost.
If chunks are too large, unrelated sentences add noise and make retrieval less accurate.

Overlap repeats a small tail of the previous chunk at the start of the next chunk.
This protects sentences and ideas that sit right on the boundary between two chunks.
"""

docs = [
    Document(
        page_content=sample_text.strip(),
        metadata={"source":"rag_notes.txt", "page":1},
    )
]

# loader = PyPDFLoader("your_file.pdf")
# docs = loader.load()

print(f"Loaded {len(docs)} documents")
print(f"First document length: {len(docs[0].page_content)} characters")
print(f"Metadata preserved: {docs[0].metadata}")


splitter = RecursiveCharacterTextSplitter(
    chunk_size=150,
    chunk_overlap=40
)
print(splitter)
print(splitter.atransform_documents)