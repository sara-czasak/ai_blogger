# Configure AI Blogger

## 1. Clone AI Blogger

```sh
git clone https://github.com/sara-czasak/ai_blogger.git
cd ai_blogger
```

Use Python 3.12. Run the remaining commands from this directory in an activated virtual environment.

## 2. Install the dependencies

```sh
python -m pip install "py-simple-wrap[ai]>=0.10.1" langchain requests python-dotenv
```

`py-simple-wrap` is a Python dependency, not the repository the Blogger writes about.

## 3. Set the target repository and API keys

Create a local `.env` file:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GH_TOKEN=your_github_token
REPO_OWNER=example-org
REPO=example-project

# Optional: a source directory relative to the target repository root
SOURCE_ROOT=src/example_package/

# Email delivery
EMAIL_FROM=you@gmail.com
GMAIL_APP_PASSWORD=your_gmail_app_password
USER=Your Name
API_NINJAS_API=your_api_ninjas_key
```

- **GitHub:** `REPO_OWNER` and `REPO` choose the target repository. Use a read-only token with access to it. `SOURCE_ROOT` gives the Editor a path hint in its tool description. Set it to the target repo’s actual layout, or omit it if there isn’t one useful source directory. The Editor still checks the exact file at the release tag.
- **Gemini:** The Blogger and Editor model IDs are set in `main.py`. If a default isn't available to your API key, choose one you have access to. Model calls may incur charges.
- **Gmail:** The app sends its review email **to the same address it sends from**. Use a [Google app password](https://support.google.com/accounts/answer/185833), not your normal password. App passwords require 2-Step Verification and aren't available for every account. `USER` supplies the name in the greeting.
- **Quote of the day:** `API_NINJAS_API` is the [API Ninjas Quotes API](https://api-ninjas.com/api/quotes) key. The current email step needs a successful quote lookup. If it fails, email delivery can fail even though the draft was saved.

Keep `.env` and all credentials out of Git.

## 4. Initialize the topic index

The script reads `resources/topics.txt` before drafting. On a fresh checkout, create it with this command. It won't erase an existing list:

```sh
python -c "from pathlib import Path; Path('resources/topics.txt').touch()"
```

You can seed the index with one previously covered lesson per line. Use a separate checkout for each repository to keep topic histories and outputs apart. The index helps the model avoid repeats; it isn't a guaranteed duplicate check.

## 5. Run it

```sh
python main.py
```

If the Blogger skips or the Editor doesn't accept the article, no review email is sent. The current email subject is `This is a test`; it can be changed in `email_article()` in `functions.py`.

| Path | What it holds |
| --- | --- |
| `drafts/` | Accepted Markdown articles for human review. |
| `editor_briefs/` | Dated review logs, including findings, corrections, and unresolved concerns. |
| `attachments/` | Working copies for email: `article.md` and `editors_notes.md`. Pass one replaces the staged notes; pass two appends to them when needed. |
| `resources/topics.txt` | Lessons recorded from accepted drafts. |
| `resources/editorial_feedback.txt` | Writing and review guidance you can edit without changing the prompts. |
| `resources/email_template.txt` | The plain-text email template. |

Drafts, editor briefs, attachment copies, and the topic index are ignored by Git.