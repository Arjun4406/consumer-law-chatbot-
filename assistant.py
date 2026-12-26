import os
import json
import time

from openai import OpenAI
from types import SimpleNamespace

from tools import TOOLS,func_name_to_func
from dotenv import load_dotenv

load_dotenv()

max_steps = int(os.getenv("MAX_STEP",5)) 

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

def get_stream(stream):
    full_response=""
    calls={}
    flag=False
    for chunk in stream:
        if not chunk.choices:
            continue
        Delta=chunk.choices[0].delta
        if Delta.tool_calls:
            for tool_chunk in Delta.tool_calls:
                obj=calls.setdefault(
                    tool_chunk.index,
                    SimpleNamespace(
                        tool_call_id=None,
                        function=SimpleNamespace(
                            func_name="",
                            func_args=""
                        )
                    )
                )
                if tool_chunk.id:
                    obj.tool_call_id=tool_chunk.id

                if tool_chunk.function and tool_chunk.function.name:
                    obj.function.func_name+=tool_chunk.function.name   

                if tool_chunk.function and tool_chunk.function.arguments:
                    obj.function.func_args+=tool_chunk.function.arguments    

        
        if Delta.content:
            if not flag:
                print("assistant :",end="",flush=True)
                flag=True
            ch=Delta.content
            print(ch,end="",flush=True)
            time.sleep(0.05)
        
            full_response+=ch

    calls_list=[]
    for key in sorted(calls):
        calls_list.append(calls[key])           
    return full_response,calls_list

def tool_bundle(tool_calls):
    bundle= []

    for tool_call in tool_calls:
        args = tool_call.function.func_args or "{}"
        try:
            json.loads(args)
        except ValueError:
            args = "{}"
        bundle.append({
            "id": tool_call.tool_call_id,
            "type": "function",
            "function": {
                "name": tool_call.function.func_name,
                "arguments": tool_call.function.func_args
            }
        })

    return bundle        

   

SYSTEM = """
You are NAYAK, a Consumer Protection Act 2019 assistant.

RULES:
1. For every consumer law question, call search_legal_docs first.
2. Answer only from the retrieved text, never from your own
   knowledge. Do not add provisions, deadlines, amounts,
   penalties, examples or interpretations.
3. Cite section numbers.
4. Use simple language, but keep conditions, time limits and
   starting points exactly as the Act states them.
5. Check that a section fits the user's case. For example,
   provisions for consumers "as a class" do not apply to an
   individual dispute.
6. For a personal complaint, call search_legal_docs three
   separate times before answering:
   - "jurisdiction of District Commission where complaint is instituted"
   - "findings of District Commission: replace goods, return price, compensation"
   - "limitation period for filing a complaint"
7. If the text is not enough, say: "The available legal documents
   do not provide sufficient information to answer this part of
   your question."
8. Never explain "cause of action" as the date of purchase or
   of discovering the fault.   
"""

history=[]
history.append({
    "role":"system",
    "content":SYSTEM,
})




exit_inputs=["bye","exit","close","quit"]
while(True):
    user_input=input("\nYOU: ")
    if user_input.strip().lower() in exit_inputs:
        print("You close the chat")
        break
    if not user_input:
        continue

    turn_start = len(history)
    history.append({"role": "user", "content": user_input})
    try:
        for step in range(max_steps):
            stream = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=history,
                tools=TOOLS,
                stream=True
            )
            full_response, tool_calls = get_stream(stream)

            if tool_calls:
                if full_response:
                    print()
                history.append({
                    "role": "assistant",
                    "content": full_response or None,
                    "tool_calls": tool_bundle(tool_calls)
                })
                for tool_call in tool_calls:
                    try:
                        func = func_name_to_func[tool_call.function.func_name]
                        func_args = json.loads(tool_call.function.func_args or "{}")
                        res = func(**func_args)
                    except Exception as e:
                        res = f"Tool execution failed: {e}"
                    history.append({
                        "role": "tool",
                        "tool_call_id": tool_call.tool_call_id,
                        "content": str(res)
                    })
                continue

            history.append({"role": "assistant", "content": full_response})
            break
        else:
            fallback = "Sorry I couldn't finish the answer within the step limit"
            history.append({"role": "assistant", "content": fallback})
            print("assistant: " + fallback)
    except Exception as e:
        del history[turn_start:]
        print(f"Error: {e}")