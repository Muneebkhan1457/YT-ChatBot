import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from injestion.youtube_loader import Transcript
from rag.vectorstore import vectorstore
from rag.retreval import retreive
from rag.generator import prpt


def main():
    url = input("Enter Youtube Video Link: ")

    full_text, segments, video_id = Transcript(url)

    vs = vectorstore(full_text, segments, video_id)

    retriever = retreive(vs)

    chat_history = []

    while True:
        question = input("You: ")

        if question.lower() in ["quit", "exit"]:
            break

        docs = retriever.invoke(question)

        context = "\n\n".join([d.page_content for d in docs])

        answer = prpt(context, question, chat_history)

        print("Bot:", answer)

        # Show citations in terminal
        print("\n📎 Sources:")
        for i, doc in enumerate(docs, 1):
            ts = doc.metadata.get("timestamp", "N/A")
            url = doc.metadata.get("url", "")
            print(f"  [{i}] ⏱ {ts} — {url}")
        print()

        # Save to history
        chat_history.append({
            "user": question,
            "assistant": answer
        })


if __name__ == "__main__":
    main()