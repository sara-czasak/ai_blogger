import requests
from dotenv import load_dotenv
import os
from langchain.tools import tool


load_dotenv()
GH_TOKEN = os.getenv("GH_TOKEN")
REPO_OWNER = os.getenv("REPO_OWNER")
REPO = os.getenv("REPO")
SOURCE_ROOT = os.getenv("SOURCE_ROOT")
RELEASES_ENDPOINT = f'https://api.github.com/repos/{REPO_OWNER}/{REPO}/releases'


@tool
def get_repo_releases():
    """ Returns a dictionary of releases. Each release in the dictionary contains:
    - tag name,
    - published at (date),
    - body
    - html url
    """
    data = {}
    try:
        headers = {
            'Authorization': f'token {GH_TOKEN}',
            'Accept': 'application/vnd.github.v3+json'
        }
        response = requests.get(RELEASES_ENDPOINT, headers=headers)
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


@tool
def get_pull_request(pull_request_number: int):
    """Takes a pull request number (integer) and returns details of that pull request including:
    - title: pull request title
    - merged_at: Time when pull request was merged
    - body: The pull request body
    - html_url: The pull request url
    - author: The pull request author
    """
    pull_request_endpoint = f'https://api.github.com/repos/{REPO_OWNER}/{REPO}/pulls/{pull_request_number}'

    data = {}
    try:
        headers = {
            'Authorization': f'token {GH_TOKEN}',
            'Accept': 'application/vnd.github.v3+json'
        }
        response = requests.get(pull_request_endpoint, headers=headers)
        response.raise_for_status()
        all_data = response.json()
        data['title'] = all_data['title']
        data['merged_at'] = all_data['merged_at']
        data['body'] = all_data["body"]
        data['html_url'] = all_data["html_url"]
        data["author"] = all_data['user']['login']
        return data
    except Exception as e:
        return str(e)


source_file_description = (
    "Retrieve Python source code from a specific release of the configured repository. "
    "For file_path, use the exact path relative to the repository root. "
    "For release_tag, use the exact tag for the release you are checking."
)

if SOURCE_ROOT:
    source_file_description += (
        f" In this repository, look for Python implementation files under {SOURCE_ROOT}."
    )

@tool(description=source_file_description)
def get_source_file(file_path: str, release_tag: str):
    """Retrieve Python source code from a specific py-simple-wrap release.

    Args:
        file_path: Full repository-relative path to the source file.
            Python modules are located under py_simple_package/src/py_simple/.
            Example: py_simple_package/src/py_simple/easy_terminal.py
        release_tag: The exact release tag, e.g. v0.10.1.

    Returns:
        The raw source code as text, or an error message.
    """
    try:
        headers = {
            'Authorization': f'token {GH_TOKEN}',
            "Accept": "application/vnd.github.raw+json"
        }
        endpoint = f"https://api.github.com/repos/{REPO_OWNER}/{REPO}/contents/{file_path}?ref={release_tag}"
        response = requests.get(endpoint, headers=headers)
        response.raise_for_status()
        return response.text
    except Exception as e:
        return str(e)
