from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader

loader = DirectoryLoader(
    path='books',
    glob='*.pdf',
    loader_cls=PyPDFLoader
)

# this will load the whole into ram and extremely slow
# docs = loader.load()

docs = loader.lazy_load()

for document in docs:
    print(document.metadata)
