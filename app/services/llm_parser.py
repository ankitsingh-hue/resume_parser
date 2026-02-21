# from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel
from typing import List, Optional
from app.config import settings


class ResumeSchema(BaseModel):
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    skills: Optional[List[str]]
    education: Optional[List[str]]
    experience: Optional[List[str]]


def parse_resume_with_llm(text):

    parser = JsonOutputParser(pydantic_object=ResumeSchema)

    prompt = PromptTemplate(
        template="""
Extract resume data into JSON:

{text}

{format_instructions}
""",
        input_variables=["text"],
        partial_variables={
            "format_instructions": parser.get_format_instructions()
        },
    )

    model = ChatOpenAI(
         model="gpt-4o-mini",
         temperature=0,
    )
    #model = ChatGoogleGenerativeAI(
    #   model="gemini-2.5-flash",
    #   temperature=1.0,
    #   max_tokens=None,
    #   timeout=None,
    #)

    chain = prompt | model | parser

    return chain.invoke({"text": text[:12000]})