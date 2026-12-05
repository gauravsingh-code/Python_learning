from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator

app = FastAPI(title="AI Inferce API")


# 2 . Structureal AI Outputs
class ActionItem(BaseModel):
    task : str
    priority : Literal["low", "medium", "high"]

class TicketAnalysis(BaseModel):
    summary: str = Field(max_length=200)
    sentiment: Literal["positive", "neutral", "negative"]
    confidence: float = Field(ge=0.0, le=1.0)
    action_items: list[ActionItem] = []


class TextInput(BaseModel):
    message:str = Field(min_length=5)

@app.post("/analyze")
def analyze_ticket(req:TextInput) -> TicketAnalysis:
    raw_llm_output = """
    {
      "summary": "User cannot log in after password reset",
      "sentiment": "negative",
      "confidence": 0.92,
      "action_items": [
        {"task": "Check reset token expiry", "priority": "high"},
        {"task": "Reply to customer", "priority": "medium"}
      ]
    }
    """
    try:
        return TicketAnalysis.model_validate_json(raw_llm_output)
    except ValidationError as e :
        raise HTTPException(status_code=502, details=f"Bad AI output : {e.errors()}")



#1 . Guardrails , Field, filed_validator

class PromptRequest(BaseModel):
    prompt : str = Field(min_length=2 , max_length=2000)
    model : Literal["gpt-40-mini", "gemini-flash", "llama-3"] = "gemini-flash"
    temperature : float = Field(default=0.7 , ge=0.0, le=2.0)
    max_token : int = Field(default=256, gt=0, le=4096)

    @field_validator("prompt")
    @classmethod
    def clean_prompt(cls,value:str) -> str :
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Prompt ccannot be only spaces")
        return cleaned
    
@app.post("/generate")
def generate(req : PromptRequest):
    # by the time code reqaches here our prompt will be safe and clean
    return {
        "model_used" : req.model,
        "clean_prompt" : req.prompt,
        "temperature" : req.temperature
    }


