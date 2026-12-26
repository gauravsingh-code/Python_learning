from langchain_community.document_loaders import TextLoader
from dotenv import load_dotenv
from google import genai
import os
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

# model = genai.Model()
# print("Model: ", model)
# model = genai.Client()
# print("Client: ", model)

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    api_key=os.getenv("GEMINI_API_KEY")
)

# 1. creating the prompt 
prompt = PromptTemplate(
    template='Write a summary for the following text: {text}',
    input_variables=['text']
)


# 2. Parser 
parser = StrOutputParser()

# 3. Loading the text document
loader = TextLoader("cricket.txt", encoding="utf-8") 
docs = loader.load()


# print(docs)
print("Type: ", type(docs))
print("Length: ", len(docs))
# print("Page contetn : ", docs[0].page_content)
print("metadata: ", docs[0].metadata)

# this requires a langchain runnable because this is langchain
chain = prompt | model | parser

print(chain.invoke({"text": docs[0].page_content}))



# for d in docs:
#     if not d.page_content.strip():
#         print(f"⚠️ Empty page: {d.metadata}")