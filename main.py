import py_simple
from prompts import blogger_system_prompt, editor_system_prompt
from tools import get_repo_releases, get_pull_request, get_source_file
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

blogger_model = py_simple.easy_ai.get_model(provider="google", model_name="gemini-3.5-flash", api_key=API_KEY)

editor_model = py_simple.easy_ai.get_model(provider="google", model_name="gemini-helium", api_key=API_KEY)


blogger_agent = create_agent(
    model=blogger_model,
    tools=[get_repo_releases, get_pull_request],
    system_prompt = blogger_system_prompt,
    middleware=middleware,
)

blog_post_draft = ""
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
        blog_post_draft += message.text

if blog_post_draft.strip() and blog_post_draft.lower().strip() != "skip":

    editor_agent = create_agent(
        model=editor_model,
        tools=[get_repo_releases, get_pull_request, get_source_file],
        system_prompt = editor_system_prompt,
        middleware=middleware,
    )

    for message, metadata in editor_agent.stream(
        {
            "messages": [
                {
                    "role": "user",
                    "content": f"""
                    Review the following draft blog post for technical accuracy,
                    clarity, readability and adherence to the editorial standards.
                    
                    Independently verify its claims using your available tools.
                    Apply minor corrections where appropriate and return your
                    review using the required output format.
                    
                    Editorial feedback from the human editor:
                    {editorial_feedback}
                    
                    Article to review:
                    {blog_post_draft}
                    """
                }
            ]
        },
        stream_mode="messages",
    ):
        if isinstance(message, AIMessageChunk) and message.text:
            print(message.text, end="", flush=True)
