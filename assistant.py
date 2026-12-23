import os
import json

from tools import TOOLS,func_name_to_func

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
SYSTEM=" you are a helpful assistant"
history=[]
history.append({
    "role":"system",
    "content":SYSTEM,
})

exit_inputs=["bye","exit","close","exit"]
while(True):
    user_input=input("YOU: ")
    if user_input.strip().lower() in exit_inputs:
        print("You close the chat")
        break
    history.append({
        "role":"user",
        "content":user_input
    })
    try:
        RESPONSE=client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=history,
            tools=TOOLS
            
        )
        result=RESPONSE.choices[0].message
        if result.tool_calls:
            history.append(result)

        answer=result.content
        history.append({
            "role":"assistant",
            "content":answer
        })

        print(answer)
    except:
        print("Something went wrong")    