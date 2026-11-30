from fastapi import FastAPI

app = FastAPI(title="Learning FatApi")

@app.get("/")
def home():
    # here returning the json
    return {"message": "Hello, FastAPI!"}