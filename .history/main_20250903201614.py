

#   Build a simple agent using
# tahamikashif909@gmail.com Switch account
 
# Not shared
 
# Assignment 6: Build a Smart Customer Support Bot using OpenAI Agent SDK
# Objective
# Create a customer support bot using OpenAI's Agent SDK that can handle basic FAQs, fetch order statuses, and escalate to a human agent when necessary. The bot should also implement guardrails to ensure positive interactions and showcase advanced features of the SDK.

# Requirements
# You will build a bot that can assist customers with common queries and order tracking. The bot should be able to handle simple requests autonomously, use function tools to fetch data, and escalate to a human agent for complex queries or negative sentiment.

# Answer basic product FAQs
# Fetch order status using a simulated API (function tool)
# Escalate to a human agent if the query is complex or sentiment is negative (handoff)
# Enforce a simple guardrail: block or rephrase negative/offensive user input
# Showcase usage of model_settings (tool_choice, metadata, etc.)
# Showcase advanced use of @function_tool decorator, including is_enabled and error_function
# Breakdown of Required Elements
# 1. Create Two Agents
# BotAgent: Handles FAQs, order lookup (function tools).
# HumanAgent: For escalation (handoff).
# 2. Implement Function Tools
# @function_tool: get_order_status(order_id): Simulates fetching order status.

# Use is_enabled to toggle the tool (e.g., only enabled for "order" queries).
# Use error_function to return a friendly error if order_id not found.
# 3. Guardrails
# Use @guardrail to check for offensive or negative language. If detected, return a warning or rephrase the response.
# 4. Agent Handoff
# If the bot detects a query it can’t handle or sentiment is negative, handoff to the HumanAgent.
# 5. ModelSettings Usage
# Set tool_choice="auto" or "required" and pass custom metadata (e.g., store customer ID).
# Experiment with the effect of tool_choice and metadata in responses.
# 6. Bonus: Logging
# Log all tool in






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
from agents import Agent,Runner,OpenAIChatCompletionsModel,AsyncOpenAI,set_tracing_disabled,function_tool,RunContextWrapper,GuardrailFunctionOutput,input_guardrail,InputGuardrailTripwireTriggered
from dotenv import load_dotenv
import os,time,asyncio
from pydantic import BaseModel




load_dotenv(override=True)
set_tracing_disabled(disabled=True)
gemini_api = os.getenv("GEMINI_API_KEY")
weather_api = os.getenv("WEATHER_API_KEY")
if not gemini_api:
    raise ValueError("Gemini api is not found")
  
client = AsyncOpenAI(api_key=gemini_api,base_url="https://generativelanguage.googleapis.com/v1beta/openai/")

Model = OpenAIChatCompletionsModel(model="gemini-2.5-flash",openai_client=client)






# Check_language = Agent(name="Checker Assistant",instructions="""

#     please check and verify if language is English then response
#     -if another language is rejected


# """,model=Model)


Check_language = Agent(
    name="Checker Assistant",
    instructions="""
    You are a language detector.
    - If the input is in English, answer only: "English".
    - If the input is in any other language (Spanish, French, Urdu, etc.), answer only: "Not English".
    Do not explain anything else.
    """,
    model=Model
)




@input_guardrail
async def Language_checker(ctx:RunContextWrapper,agent:Agent,input:str) -> GuardrailFunctionOutput:
    print(input)

    result = await Runner.run(Check_language,input,context=ctx.context)

    

    if "english" in result.final_output.lower():
        return GuardrailFunctionOutput(
            output_info="✅ Input is English",
            tripwire_triggered=False
        )
    # else:
    #     return GuardrailFunctionOutput(
    #     output_info=result.final_output,
    #     tripwire_triggered=True
    # )





# @input_guardrail
# async def Language_checker(ctx: RunContextWrapper, agent: Agent, input: str) -> GuardrailFunctionOutput:
#     # Run language checker agent
#     result = await Runner.run(Check_language, input, context=ctx.context)

#     print(f"🔎 Language check result: {result.final_output}")

    # if "english" in result.final_output.lower():
    #     return GuardrailFunctionOutput(
    #         output_info="✅ Input is English",
    #         tripwire_triggered=False
    #     )
#     else:
#         return GuardrailFunctionOutput(
#             output_info="🚨 Input is not English. Only English allowed.",
#             tripwire_triggered=True
#         )





def order_error_function(input_text: str) -> str:
    return f"⚠️ Sorry, I couldn’t find details for your order. Please check the order ID and try again."


@function_tool(is_enabled=lambda query,ctx:"order",
                failure_error_function=order_error_function)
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







# get_order_status = function_tool(
#     is_enabled=lambda query, ctx:"order",
#     failure_error_function=order_error_function
# )(get_order_status)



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



Escalated_to_human_agent = Agent(name="Human Agent",
                     instructions="You are Human Support Agent ",
                     model=Model)


support_agent = Agent(
    name="Customer Support Bot",
    instructions=(
        "You are a helpful support FAQs bot. "
        "Answer simple queries with FAQ tool, use order tracking tool if order ID given, "
        "give always answer within Structured format,"
        "and Escalate if the query is complex or negative sentiment please handoff to Escalated_to_human_agent."
      
    ),
    tools=[get_order_status, fetch_faq], 
    model=Model ,
    handoffs=[Escalated_to_human_agent],
    input_guardrails=[Language_checker]
)

async def main():
 try:
    response = await Runner.run(starting_agent=support_agent, input=input("Enter your Sentences "))
    print(f"Bot: {response.final_output}")
    print("-" * 40)

 except InputGuardrailTripwireTriggered:
      print("🚨 Guardrail tripped! only English are allow")

asyncio.run(main())