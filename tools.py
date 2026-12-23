from datetime import datetime
from zoneinfo import ZoneInfo

def get_time(location="Asia/Kolkata"):
    current_time = datetime.now(ZoneInfo(location))
    return current_time.strftime("%d-%m-%Y %I:%M:%S %p")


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
    }
]


func_name_to_func={
    "get_curr_time":get_time
}
