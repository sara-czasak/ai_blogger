# Configure AI Blogger

## 1. Clone AI Blogger

```sh
git clone https://github.com/sara-czasak/ai_blogger.git
cd ai_blogger
```

Use Python 3.12 and run the remaining commands from this directory in an activated virtual environment.

Use Python 3.12. Run the commands below from the repository root in an activated virtual environment.

## 2. Install the dependencies

```sh
python -m pip install "py-simple-wrap[ai]>=0.10.1" langchain requests python-dotenv
```

`py-simple-wrap` is a Python dependency, not the repository the Blogger writes about.

## 3. Set your keys and target repository

Create a local `.env` file:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GH_TOKEN=your_github_token
REPO_OWNER=example-org
REPO=example-project
```

Those last two settings target `https://github.com/example-org/example-project`. Set them to the owner and name of the repository you want to cover. Use a read-only GitHub token with access to that repo. Keep both keys out of Git.

The Gemini model IDs are set in `main.py`. If a default model isn't available to your API key, choose one you have access to. Model calls may incur charges.

## 4. Initialize the topic index

The current version reads `resources/topics.txt` before writing its first draft. On a fresh checkout, create an empty file with this command. It won't erase an existing list:

```sh
python -c "from pathlib import Path; Path('resources/topics.txt').touch()"
```

You can seed the index with one previously covered lesson per line. If you use AI Blogger for multiple repositories, use a separate checkout for each to keep their topic histories apart.

## 5. Run it

```sh
python main.py
```

- `drafts/` holds accepted articles for human review.
- `editor_briefs/` holds dated review notes, including what was caught, corrected, or left unresolved.
- `resources/topics.txt` holds the topics of accepted drafts. The model uses it to avoid repeats, but it doesn't guarantee that every duplicate will be caught.
- `resources/editorial_feedback.txt` ships with the project. Edit it to tailor the writing and review guidance.

Drafts, editor briefs, and the topic index are ignored by Git.