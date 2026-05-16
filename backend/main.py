from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Car Docs API is working"}

