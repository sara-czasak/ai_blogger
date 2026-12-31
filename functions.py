from langchain.messages import AIMessageChunk
import os
import py_simple
import smtplib
from dotenv import load_dotenv
from email.message import EmailMessage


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
    else:
        brief = brief[3:]
        brief.insert(0, "SECOND PASS:\n")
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


def email_article() -> None:
    gmail_user = os.getenv("EMAIL_FROM")
    app_password = os.getenv("GMAIL_APP_PASSWORD")

    msg = EmailMessage()
    msg['Subject'] = 'This is a test'
    msg['From'] = gmail_user
    msg['To'] = gmail_user
    msg.set_content('This is the test message.\n')
    with smtplib.SMTP("smtp.gmail.com", 587) as s:
        s.starttls()
        s.login(gmail_user, app_password)
        s.send_message(msg)

email_article()