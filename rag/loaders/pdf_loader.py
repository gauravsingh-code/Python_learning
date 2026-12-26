from langchain_community.document_loaders import PyPDFLoader

# loader = PyPDFLoader("BOD.pdf")
loader = PyPDFLoader("future-of-india-executive-summary.pdf")

docs = loader.load()

print("Docs: ",docs)

print("Length: ", len(docs))
print("Content:  " , docs[0].page_content)
print("Metadata: ",docs[0].metadata)