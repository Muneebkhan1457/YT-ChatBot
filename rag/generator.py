from langchain_core.prompts import PromptTemplate
from langchain_mistralai import ChatMistralAI
from dotenv import load_dotenv
import os

load_dotenv()

client = ChatMistralAI(
    api_key=os.getenv("MISTRAL_API_KEY"),
    model="mistral-large-latest"
)


def prpt(context, question, chat_history=[]):
    # Format chat history into readable string
    history_str = ""
    for msg in chat_history[-6:]:  # last 3 exchanges
        history_str += f"User: {msg['user']}\nAssistant: {msg['assistant']}\n\n"

    prompt = PromptTemplate(
        template="""
You are a precise video analysis assistant.

Previous Conversation:
{history}

Context from video transcript:
{context}

Question:
{question}

Instructions:
- Answer using only the context provided.
- If the context doesn't contain the answer, say "I couldn't find that in the video."
- Be concise and direct.
- Reference timestamps when relevant.
""",
        input_variables=["history", "context", "question"],
    )

    formatted_prompt = prompt.format(
        history=history_str,
        context=context,
        question=question
    )

    response = client.invoke(formatted_prompt)
    return response.content