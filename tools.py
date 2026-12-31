import requests
from dotenv import load_dotenv
import os
from langchain.tools import tool


load_dotenv()
GH_TOKEN = os.getenv("GH_TOKEN")
REPO_OWNER = os.getenv("REPO_OWNER")
REPO = os.getenv("REPO")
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


@tool
def get_source_file(file_path: str, release_tag: str):
    """Retrieve a source file from a specific release of the configured repository.

    Args:
        file_path: Exact path to the source file, relative to the repository
            root. Use the path as it exists at the requested release tag.
        release_tag: Exact tag for the release you want to inspect.

    Returns:
        The raw source code as text, or an error message if it cannot be retrieved.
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
