from langchain.messages import AIMessageChunk
import os
import py_simple
import smtplib
from dotenv import load_dotenv
from email.message import EmailMessage
import requests


load_dotenv()


def stream_messages_from_agents(prompt: str, agent) -> str:
    data = ""
    for message, metadata in agent.stream(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            },
            stream_mode="messages",
    ):
        if isinstance(message, AIMessageChunk) and message.text:
            print(message.text, end="", flush=True)
            data += message.text
    return data


def save_article_draft(filename: str, article: str) -> None:
    if not os.path.exists("drafts"):
        os.makedirs("drafts")
    path = f"drafts/{filename}.md"
    with open(path, "w", encoding="utf-8") as file:
        file.write(article)
    save_attachment(article, "ARTICLE")


def save_attachment(attachment: str, attachment_type: str, mode: str = "w") -> None:
    if not os.path.exists("attachments"):
        os.makedirs("attachments")
    if attachment_type == "ARTICLE":
        path = "attachments/article.md"
        with open(path, mode, encoding="utf-8") as file:
            file.write(attachment)
    elif attachment_type == "EDITORS_NOTES":
        path = "attachments/editors_notes.md"
        with open(path, mode, encoding="utf-8") as file:
            file.write(attachment)


def save_editor_brief(brief: list[str]) -> None:
    if not os.path.exists("editor_briefs"):
        os.makedirs("editor_briefs")
    date = py_simple.dd_mm_yyyy()
    if not os.path.exists(f"editor_briefs/{date}.md"):
        path = f"editor_briefs/{date}.md"
        with open(path, "w", encoding="utf-8") as file:
            for line in brief:
                file.write(f"{line}\n")
    else:
        path = f"editor_briefs/{date}.md"
        with open(path, "a", encoding="utf-8") as file:
            for line in brief:
                file.write(f"{line}\n")


def get_editors_brief(editors_output: str, pass_num: int) -> None:
    get_brief = editors_output.partition("EDITORIAL BRIEF:")[
        2].strip().splitlines()

    stop_index = get_brief.index("FINAL ARTICLE:")
    brief = get_brief[0:stop_index]

    if pass_num == 1:
        get_brief_start = brief[:3]
        get_brief_end = brief[3:]
        get_brief_end.insert(0, "FIRST PASS:\n")
        brief = get_brief_start + get_brief_end
        editor_notes = "\n".join(brief)
        save_attachment(editor_notes, "EDITORS_NOTES")
    else:
        brief = brief[3:]
        brief.insert(0, "SECOND PASS:\n")
        editor_notes = "\n" + "\n".join(brief)
        save_attachment(editor_notes, "EDITORS_NOTES", "a")
    save_editor_brief(brief)


def check_if_article_approved(post_draft: str, editors_response: str) -> str | None:
    editors_verdict = editors_response.partition("VERDICT:")[2].strip().splitlines()
    editors_verdict = editors_verdict[0].strip().upper() if editors_verdict else ""

    date = py_simple.dd_mm_yyyy()

    if editors_verdict == "APPROVED":
        title = py_simple.to_snake_case(post_draft.strip().splitlines()[0])
        final_title = date + "_" + title
        save_article_draft(final_title, post_draft)
        return post_draft
    elif editors_verdict == "CORRECTED":
        article = editors_response.partition("FINAL ARTICLE:")[
            2].strip()
        if article == "":
            return None
        title = py_simple.to_snake_case(article.split("\n")[0])
        final_title = date + "_" + title
        save_article_draft(final_title, article)
        return article
    else:
        return None


def get_topic_and_post(output: str) -> tuple:
    topic = output.partition("\n")[0].partition("TOPIC: ")[-1].strip()

    post = output.partition("\n")[2]
    return topic, post


def save_topic(topic: str) -> None:
    if not os.path.exists("resources"):
        os.makedirs("resources")
    path = f"resources/topics.txt"
    with open(path, "a", encoding="utf-8") as file:
        file.write(f"{topic}\n")


def get_quote_of_the_day():
    api_ninjas_api = os.getenv("API_NINJAS_API")
    r = requests.get(
    "https://api.api-ninjas.com/v2/quoteoftheday",
    headers={'X-Api-Key': api_ninjas_api},
    timeout=30,
)
    r.raise_for_status()
    quote = r.json()[0]['quote']
    author = r.json()[0]['author']
    return quote, author


def prepare_email_body(title, review_count, editorial_verdict):
    with open("resources/email_template.txt", "r", encoding="utf-8") as file:
        email_template = file.read()

    user = os.getenv("USER")
    quote, author = get_quote_of_the_day()
    repo = os.getenv("REPO")

    email_template = (email_template
                      .replace("[USER]", user)
                      .replace("[POST-TITLE]", title)
                      .replace("[REVIEW-ROUNDS]", review_count)
                      .replace("[EDITORIAL-VERDICT]", editorial_verdict)
                      .replace("[QUOTE-OF-THE-DAY]", quote)
                      .replace("[QUOTE-AUTHOR]", author)
                      .replace("[REPO-NAME]", repo))
    return email_template


def email_article(title, review_count, editorial_verdict) -> None:
    gmail_user = os.getenv("EMAIL_FROM")
    app_password = os.getenv("GMAIL_APP_PASSWORD")

    msg = EmailMessage()
    msg['Subject'] = f"New Article: {title}"
    msg['From'] = gmail_user
    msg['To'] = gmail_user
    msg.set_content(prepare_email_body(title, review_count, editorial_verdict))

    with open("attachments/article.md", "r", encoding="utf-8") as file:
        msg.add_attachment(file.read(), filename="article.md", subtype="markdown")
    with open("attachments/editors_notes.md", "r", encoding="utf-8") as file:
        msg.add_attachment(file.read(), filename="editors_notes.md", subtype="markdown")

    with smtplib.SMTP("smtp.gmail.com", 587) as s:
        s.starttls()
        s.login(gmail_user, app_password)
        s.send_message(msg)
