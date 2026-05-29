from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
from dotenv import load_dotenv

load_dotenv()

llm = ChatGoogleGenerativeAI(model='gemini-2.5-flash-lite')

# 1st agent
def build_search_agent():
    return create_agent(
        model= llm,
        tools=[web_search]
    )


# 2nd agent
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url]
    )


# writer chain

writer_prompt = ChatPromptTemplate.from_messages([
    ("system",
     """You are an expert research writer.

     Write detailed, professional reports.

     IMPORTANT:
     - Preserve all URLs found in the research.
     - Never use placeholder text.
     - In the Sources section, include every URL found in the research data.
     - If no URLs are present, write 'No URLs available'.
     """),

    ("human",
     """Write a detailed research report on the topic below.

     Topic:
     {topic}

     Research Gathered:
     {research}

     Structure the report as:

     # Introduction

     # Key Findings
     (minimum 3 detailed points)

     # Conclusion

     # Sources
    List these URLs exactly:

     Be detailed, factual, and professional.
     """),
])

writer_chain = writer_prompt | llm | StrOutputParser()

# critic chain

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it stricitly.
     Report:
     {report}
     
     Respond in this exact format:

     Score: X/10

     Strengths:
     - ...
     - ... 

     Area to Improve:
     - ...
     - ...

     One line Verdict:
     ..."""),
])

critic_chain = critic_prompt | llm | StrOutputParser()

