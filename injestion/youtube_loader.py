from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import urlparse, parse_qs


def loader(url):
    yt = urlparse(url)

    if yt.hostname in ("youtu.be", "www.youtu.be"):
        video_id = yt.path.lstrip("/").split("?")[0]
        return video_id

    if yt.hostname in ("www.youtube.com", "youtube.com"):
        video_id = parse_qs(yt.query).get("v", [None])[0]
        if video_id:
            return video_id

    raise ValueError(f"Could not extract video ID from URL: {url}")


def format_time(seconds):
    seconds = int(seconds)
    mins, secs = divmod(seconds, 60)
    hrs, mins = divmod(mins, 60)
    if hrs:
        return f"{hrs}:{mins:02d}:{secs:02d}"
    return f"{mins}:{secs:02d}"


def Transcript(url):
    v_id = loader(url)
    ytt = YouTubeTranscriptApi()
    transcript_list = ytt.list(v_id)

    try:
        transcript = transcript_list.find_transcript(['en'])
    except Exception:
        transcript = next(iter(transcript_list))

    fetched = transcript.fetch()

    # Return both full text and timestamped segments
    full_text = " ".join([snippet.text for snippet in fetched])
    segments = [{"text": s.text, "start": s.start} for s in fetched]

    return full_text, segments, v_id