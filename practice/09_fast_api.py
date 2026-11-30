from fastapi import FastAPI

app = FastAPI(title = "Python Leanring API")

@app.get("/")
def home():
    return {"message" : "Hello everyone"}


