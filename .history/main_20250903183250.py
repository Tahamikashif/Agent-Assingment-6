# from agents import Agent,Runner,OpenAIChatCompletionsModel,AsyncOpenAI,set_tracing_disabled,function_tool
# from dotenv import load_dotenv
# import requests
# import asyncio
# import os


# load_dotenv(override=True)
# set_tracing_disabled(disabled=True)
# gemini_api = os.getenv("GEMINI_API_KEY")
# weather_api = os.getenv("WEATHER_API_KEY")
# if not gemini_api:
#     raise ValueError("Gemini api is not found")

# names = ["Karachi","Lahore","Islamabad","Pindi","Sindh","Peshawar","Kashmir"]

# @function_tool
# def get_weather(city:str = names) -> str :
#     print("Weather Tool Fire...")

#     url = " http://api.weatherapi.com/v1/current.json"

#     params = {
       
#        "q":city,
#         "key":weather_api


#   }
     
#     try:
     
#      Response = requests.get(url,params=params)
#      Response.raise_for_status()
#      data = Response.json()


#      temp = data["current"]["temp_c"]
#      des = data["current"]["condition"]["text"]

#      return f"The Current {city} temperature {temp} is {des}"
    
#     except Exception :
#        return f"The current temperature not found"
    

# @function_tool
# def plus(a,b):
#    print("Plus Tool Fire...")
#    return f"The answer is {a + b}"
   
    

# client = AsyncOpenAI(api_key=gemini_api,base_url="https://generativelanguage.googleapis.com/v1beta/openai/")

# Model = OpenAIChatCompletionsModel(model="gemini-2.5-flash",openai_client=client)

# agent = Agent(name="Ratan lal",instructions="You are a helpful Assistant",model=Model,tools=[get_weather,plus])

# async def main():
#     result = await Runner.run(starting_agent=agent,input=input("Enter your Sentences::"))
#     print(result.final_output)

# if __name__ == "__main__":
#     asyncio.run(main())



from openai import OpenAI
from agents import Agent,Runner,OpenAIChatCompletionsModel,AsyncOpenAI,set_tracing_disabled,function_tool,RunContextWrapper
from dotenv import load_dotenv
import os,time
from pydantic import BaseModel



load_dotenv(override=True)
set_tracing_disabled(disabled=True)
gemini_api = os.getenv("GEMINI_API_KEY")
weather_api = os.getenv("WEATHER_API_KEY")
if not gemini_api:
    raise ValueError("Gemini api is not found")
  
client = AsyncOpenAI(api_key=gemini_api,base_url="https://generativelanguage.googleapis.com/v1beta/openai/")

Model = OpenAIChatCompletionsModel(model="gemini-2.5-flash",openai_client=client)


def order_error_function(input_text: str) -> str:
    return f"⚠️ Sorry, I couldn’t find details for your order. Please check the order ID and try again."



def get_order_status(order_id: str) -> str:
    """Track order status by order ID"""
    
  
    orders = {
        "1001": {"status": "Processing", "eta": "3 days"},
        "1002": {"status": "Shipped", "eta": "2 days"},
        "1003": {"status": "Delivered", "eta": "Yesterday"},
        "1004": {"title":"UrbanFlex Tee","message":"This is Mens shirt","stock":"12","price":2000,"dis":20,"eta":"Tomorrow","status":"Processing"},
        "1005": {"title":"AeroDrip T-Shirt","message":"This is Mens T-shirt","stock":"18","price":1200,"dis":30},
    }

    # Simulate network delay
    time.sleep(1)


    return orders.get(order_id, "Sorry, order not found.")





# get_order_status =  function_tool(  is_enabled=get_order_status,
#                                    failure_error_function=order_error_function )

get_order_status = function_tool(
    is_enabled=lambda query, ctx: any(word in str(query).lower() for word in ["order", "id", "track"]),
    failure_error_function=order_error_function
)(get_order_status)



@function_tool
def fetch_faq(query: str) -> str:
    """Answer common customer questions"""
    faqs = {
        "return policy": "You can return items within 30 days.",
        "shipping": "Standard shipping takes 3-5 business days.",
    }
    for key, value in faqs.items():
        if key in query.lower():
            return value
    return "No matching FAQ found."

# @function_tool
# def escalate_to_human(issue: str) -> str:
#     """Escalate to human support agent"""
#     return f"Escalating to a human agent. [ISSUE: {issue}]"



Escalated_to_human_agent = Agent(name="Human Agent",
                     instructions="You are Human Support Agent ",
                     model=Model)


support_agent = Agent(
    name="Customer Support Bot",
    instructions=(
        "You are a helpful support FAQs bot. "
        "Answer simple queries with FAQ tool, use order tracking tool if order ID given, "
        "give always answer within Structured format"
        "if user ask Track order id give answer use tool call"
          "and Escalate if the query is complex or negative sentiment please handoff to Escalated_to_human_agent."
    ),
    tools=[get_order_status, fetch_faq], 
    model=Model ,
    handoffs=[Escalated_to_human_agent]
)


if __name__ == "__main__":
  
    response = Runner.run_sync(starting_agent=support_agent, input=input("Enter your Sentences "))
    print(f"Bot: {response.final_output}")
    print("-" * 40)
