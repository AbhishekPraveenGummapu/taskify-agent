import os
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from google.adk.runners import Runner
from agent import root_agent

app = FastAPI()
runner = Runner(agent=root_agent)

class Request(BaseModel):
    user_input: str

@app.post("/run")
async def run_agent(req: Request):
    try:
        response = runner.run(req.user_input)
        return {"response": str(response)}
    except Exception as e:
        return {"error": str(e)}

@app.get("/")
def health():
    return {"status": "Online"}

if __name__ == "__main__":
    # IMPORTANT: Cloud Run provides a $PORT environment variable. 
    # If we don't use it, the deployment fails.
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)