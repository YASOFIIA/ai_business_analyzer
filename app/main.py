from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from api.schemas import DomainRequest, AnalyzeRequest
from services.prompts_runner import run_analyze

app = FastAPI(title="Site Advisor API", version="1.0.0")

class SurveyAnswer(BaseModel):
    question_id: int
    answer: str

class SurveyQuestion(BaseModel):
    id: int
    text: str
    options: Optional[List[str]] = None

SURVEY_QUESTIONS = [
    SurveyQuestion(id=1, text="What is the name of your business?"),
    SurveyQuestion(id=2, text="What product or service do you offer?"),
    SurveyQuestion(id=3, text="Who is your target audience?"),
    SurveyQuestion(id=4, text="What is the desired style of your website (creative | serious | minimalist | youthful | expert | premium)?"),
    SurveyQuestion(id=5, text="Please provide relevant keywords, separated by commas (in English)."),
    SurveyQuestion(id=6, text="Please provide URLs of your competitors, separated by commas."),
    SurveyQuestion(id=7, text="Optional: Provide any additional description of your website")
]

user_progress= {}

#next question
@app.get("/survey/{user_id}/next", response_model=SurveyQuestion)
def get_next_question(user_id: str):
    progress = user_progress.get(user_id, {"current": 0, "answers":{}})
    current_index = progress["current"]

    if current_index >= len(SURVEY_QUESTIONS):
        raise HTTPException(status_code=404, detail="Survey is finished.")
    return SURVEY_QUESTIONS[current_index]

#send answer
@app.post("/survey/{user_id}/answer")
def submit_answer(user_id:str, answer: SurveyAnswer):
    progress = user_progress.setdefault(user_id, {"current": 0, "answers":{}})
    current_index = progress["current"]

    if current_index >= len(SURVEY_QUESTIONS):
        raise HTTPException(status_code=400, detail="All questions were answered.")

    progress["answers"][answer.question_id] = answer.answer
    progress["current"] += 1

    if progress["current"] >= len(SURVEY_QUESTIONS):
        answers = progress["answers"]

        domain_req = DomainRequest(
            business_name=answers[1],
            product=answers[2],
            audience=answers[3],
            style=answers[4],
            keywords=[k.strip() for k in answers[5].split(",")] if answers.get(5) else []
        )
        competitor_urls = [u.strip() for u in answers[6].split(",")] if answers.get(6) else []
        site_context_optional = answers.get(7)

        analyze_req = AnalyzeRequest(
            domain=domain_req,
            competitor_urls=competitor_urls,
            site_context_optional=site_context_optional
        )

        results = run_analyze(analyze_req)
        return {"status": "completed", "results": results}
    return{"status": "in_progress", "next_question": SURVEY_QUESTIONS[progress["current"]]}

@app.get("/")
def root():
    return {"message": "Site Advisor API працює! Перейдіть до /survey/{user_id}/next для початку опитування."}



