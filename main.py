import py_simple
from prompts import blogger_system_prompt
from tools import get_repo_releases, get_pull_request
from langchain.agents import create_agent
import os


API_KEY = os.getenv("GEMINI_API_KEY")

model = py_simple.easy_ai.get_model(provider="google", model_name="gemini-3.5-flash", api_key=API_KEY)

# data = str(get_repo_releases())

# chosen_angle = py_simple.ask_ai(model, choose_angle_prompt)[0]['text']
#
# if "skip" in chosen_angle.lower().strip():
#     pass
# else:
#     blog_post_draft = py_simple.ask_ai(model, blog_post_prompt)[0]['text']
#     print(blog_post_draft)
#     print(py_simple.ask_ai(model, proof_reading_prompt)[0]['text'])
