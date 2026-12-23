from dotenv import load_dotenv
# from langchain_google_genai import ChatGoogleGenerativeAI
from google import genai
import os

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


# 1 list the embedding models
for m in client.models.list():
    if "embedding" in m.name():
        print(m.name)

