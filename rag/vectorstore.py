from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_mistralai import MistralAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document  # ← fix this line
from dotenv import load_dotenv
import os 

load_dotenv()


def format_time(seconds):
    seconds = int(seconds)
    mins, secs = divmod(seconds, 60)
    hrs, mins = divmod(mins, 60)
    if hrs:
        return f"{hrs}:{mins:02d}:{secs:02d}"
    return f"{mins}:{secs:02d}"


def vectorstore(full_text, segments, video_id):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=200,
        separators=["\n\n", "\n", " ", ""],
    )

    chunks = splitter.split_text(full_text)

    # Map each chunk back to the closest segment timestamp
    docs = []
    seg_index = 0
    char_pos = 0

    for chunk in chunks:
        # Find approximate position in original text
        pos = full_text.find(chunk[:50], char_pos)
        if pos > 0:
            char_pos = pos

        # Find closest segment by character position
        approx_seg = min(
            range(len(segments)),
            key=lambda i: abs(len(" ".join(
                [s["text"] for s in segments[:i+1]]
            )) - char_pos)
        )

        timestamp = format_time(segments[approx_seg]["start"])
        yt_link = f"https://www.youtube.com/watch?v={video_id}&t={int(segments[approx_seg]['start'])}"

        docs.append(Document(
            page_content=chunk,
            metadata={"timestamp": timestamp, "url": yt_link}
        ))

    embeddings = MistralAIEmbeddings(
        api_key=os.getenv("MISTRAL_API_KEY"),
        model="mistral-embed"
    )

    database = FAISS.from_documents(docs, embeddings)
    return database