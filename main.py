from fastapi import FastAPI, HTTPException
import subprocess
import time

app = FastAPI()
cache = {}
CACHE_DURATION = 2 * 60 * 60

@app.get("/stream-url/{youtube_id}")
def get_stream_url(youtube_id: str):
    now = time.time()
    if youtube_id in cache and cache[youtube_id]["expires"] > now:
        return {"url": cache[youtube_id]["url"]}
    
    try:
        result = subprocess.run(
            ["yt-dlp", "-f", "18", "--get-url", f"https://youtube.com/watch?v={youtube_id}"],
            capture_output=True, text=True, timeout=30
        )
        url = result.stdout.strip().split("\n")[0]
        if not url.startswith("http"):
            raise HTTPException(status_code=500, detail=f"yt-dlp error: {result.stderr}")
        
        cache[youtube_id] = {"url": url, "expires": now + CACHE_DURATION}
        return {"url": url}
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="yt-dlp timeout")