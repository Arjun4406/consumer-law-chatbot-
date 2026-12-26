import os
from datetime import datetime
from zoneinfo import ZoneInfo
from dotenv import load_dotenv 

load_dotenv()

TOP_K = int(os.getenv("top_chunks", "3"))

from rag_file import search_knowledge_base

def get_time(location="Asia/Kolkata"):
    current_time = datetime.now(ZoneInfo(location))
    return current_time.strftime("%d-%m-%Y %I:%M:%S %p")


def search_legal_docs(query):
    return search_knowledge_base(query, k=TOP_K)




TOOLS=[
    {
        "type":"function",
        "function":{
            "name":"get_curr_time",
            "description":"Returns the current local time of a city or location. Defaults to India if no location is provided.",
            "parameters":{
                "type":"object",
                "properties":{
                    "location":{
                        "type":"string",
                        "description":"IANA timezone name, e.g. Asia/Kolkata, America/Los_Angeles, America/New_York"
                    }
                }
            }, 
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_legal_docs",
            "description": (
                "Searches the Consumer Protection Act 2019 knowledge base. "
                "Use this tool to retrieve relevant legal information "
                "when the user asks questions about consumer rights, "
                "complaints, defective products, refunds, compensation, "
                "or other topics covered by the Act."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The legal question to search for."
                    }
                },
                "required": ["query"],
                "additionalProperties": False
            }
        }
    }
    
]


func_name_to_func={
    "get_curr_time":get_time,
    "search_legal_docs":search_legal_docs
}







#-----------------------------------------------testing-sec-------------------------------------------
# query="What are my rights if a defective product causes me harm?"

# search_legal_docs(query)
