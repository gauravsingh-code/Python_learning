from langchain_community.document_loaders import WebBaseLoader
from langchain_google_genai  import ChatGoogleGenerativeAI
import os
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv()

model = ChatGoogleGenerativeAI(
    model = "gemini-3.5-flash-lite",
    api_key = os.getenv("GEMINI_API_KEY")
)

prompt = PromptTemplate(
    template="Answer the following {questions} based on this : \n {text}",
    input_variables=['quesstions', 'text']
)

parser = StrOutputParser()

# this require a beautifulsoup4 to work
loader = WebBaseLoader("https://www.paulgraham.com/articles.html")

docs = loader.load()

chain = prompt | model | parser

print(len(docs))
# print(docs)

quesstions = input("Enter your question: ")

result = chain.invoke({"questions":quesstions, "text":docs})
print(result)