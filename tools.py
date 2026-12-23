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
            "description":"return the current time of a city or location",
            "parameter":{
                "type":"object",
                "properties":{
                    "location":{
                        "type":"string",
                        "description":"city name for which user need current time if no location then default Asia/Kolkata"
                    }
                }
            }, 
        }
    }
]


func_name_to_func={
    "get_curr_time":get_time
}
