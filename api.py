from fastapi import FastAPI
from pydantic import BaseModel
from chatbot import MedicalAssistant 

app = FastAPI()
assistant = MedicalAssistant()

class Query(BaseModel):
    text: str

@app.post("/ask")
async def ask_ai(query: Query):
    # Logic RAG từ code cũ của bạn
    docs = assistant.find_knowledge(query.text)
    response = assistant.get_ai_response(query.text, docs)
    
    # Trả về JSON cho Node.js xử lý
    return {
        "answer": response,
        "sources": [d['source'] for d in docs]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)