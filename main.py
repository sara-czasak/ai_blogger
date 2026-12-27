import py_simple
from prompts import blogger_system_prompt
from tools import get_repo_releases, get_pull_request
from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware
import os
from pprint import pprint
from langchain.messages import AIMessageChunk


API_KEY = os.getenv("GEMINI_API_KEY")

with open("editorial_feedback.txt", "r", encoding="utf-8") as file:
    editorial_feedback = file.read()


middleware = [
    ModelCallLimitMiddleware(run_limit=5, exit_behavior="error"),
    ToolCallLimitMiddleware(run_limit=5, exit_behavior="error"),
]

model = py_simple.easy_ai.get_model(provider="google", model_name="gemini-3.5-flash", api_key=API_KEY)

blogger_agent = create_agent(
    model=model,
    tools=[get_repo_releases, get_pull_request],
    system_prompt = blogger_system_prompt,
    middleware=middleware,
)

for message, metadata in blogger_agent.stream(
    {
        "messages": [
            {
                "role": "user",
                "content": f"Find a worthwhile story about py-simple-wrap and write a blog post. Editorial Feedback: {editorial_feedback}"
            }
        ]
    },
    stream_mode="messages",
):
    if isinstance(message, AIMessageChunk) and message.text:
        print(message.text, end="", flush=True)


# response = blogger_agent.invoke(
#     {
#         "messages": [
#         {
#             "role": "user",
#             "content": "Find a worthwhile story about py-simple-wrap and write a blog post."
#             }
#         ], "stream_mode": "updates",
#     },
# )
#
# pprint(response)

# data = str(get_repo_releases())

# chosen_angle = py_simple.ask_ai(model, choose_angle_prompt)[0]['text']
#
# if "skip" in chosen_angle.lower().strip():
#     pass
# else:
#     blog_post_draft = py_simple.ask_ai(model, blog_post_prompt)[0]['text']
#     print(blog_post_draft)
#     print(py_simple.ask_ai(model, proof_reading_prompt)[0]['text'])
