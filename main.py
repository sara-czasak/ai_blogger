import py_simple
import os
import requests
from prompts import *
from dotenv import load_dotenv


load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
GH_TOKEN = os.getenv("GH_TOKEN")
REPO_OWNER = 'sara-czasak'
REPO_NAME = 'py-simple-wrap'
GH_ENDPOINT= f'https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/releases'


model = py_simple.easy_ai.get_model(provider="google", model_name="gemini-3.5-flash", api_key=API_KEY)


def get_repo_data(ENDPOINT):
    data = {}
    try:
        headers = {
            'Authorization': f'token {GH_TOKEN}',
            'Accept': 'application/vnd.github.v3+json'
        }
        response = requests.get(ENDPOINT, headers=headers)
        response.raise_for_status()
        all_data = response.json()
        for i in range(len(all_data)):
            data[i] = {
                "tag_name": all_data[i]['tag_name'],
                "published_at": all_data[i]['published_at'],
                "body": all_data[i]["body"],
                "html_url": all_data[i]["html_url"],
            }
        return data
    except Exception as e:
        return str(e)

data = str(get_repo_data(GH_ENDPOINT))
# pprint(data)

chosen_angle = py_simple.ask_ai(model, choose_angle_prompt)[0]['text']

if "skip" in chosen_angle.lower().strip():
    pass
else:
    blog_post_draft = py_simple.ask_ai(model, blog_post_prompt)[0]['text']
    print(blog_post_draft)
    print(py_simple.ask_ai(model, proof_reading_prompt)[0]['text'])
