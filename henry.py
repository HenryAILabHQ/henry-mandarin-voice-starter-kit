"""Run locally with no network unless --generate is specified."""
import argparse
import json
import os
from pathlib import Path
from urllib import request, error

VOICE = "G7hYRdg2L7YRMnIuBwxY"
MODEL = "eleven_v4"
URL = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128"


def chunks(text, limit=800):
    """Prefer sentence boundaries, then clauses. Count Unicode code points."""
    if limit < 1:
        raise ValueError("Choose a positive limit")
    text = text.strip()
    if not text:
        raise ValueError("Empty script")
    parts = []
    start = 0
    while start < len(text):
        stop = min(start + limit, len(text))
        if stop < len(text):
            for marks in ("。！？!?\n", "，、；：,; "):
                cut = next((i + 1 for i in range(stop - 1, start - 1, -1)
                            if text[i] in marks), None)
                if cut:
                    stop = cut
                    break
        part = text[start:stop].strip()
        if part:
            parts.append(part)
        start = stop
    return parts


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def synthesize(text, key, send=None):
    payload = json.dumps({"text": text, "model_id": MODEL}).encode()
    req = request.Request(URL, data=payload, headers={
        "xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    send = send or request.build_opener(NoRedirect()).open
    try:
        with send(req, timeout=90) as response:
            if response.status != 200 or response.headers.get_content_type() != "audio/mpeg":
                raise ValueError("Expected MP3 audio")
            audio = response.read()
    except error.HTTPError as exc:
        raise ValueError(f"ElevenLabs HTTP {exc.code}") from None
    except Exception:
        raise ValueError("Request failed or unexpected response") from None
    if not audio:
        raise ValueError("Empty audio")
    return audio


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("file", type=Path)
    parser.add_argument("--generate", action="store_true", help="Use your ElevenLabs credits")
    parser.add_argument("--out", type=Path, default=Path("output"))
    parser.add_argument("--limit", type=int, choices=range(1, 801), metavar="1..800", default=800)
    args = parser.parse_args()
    parts = chunks(args.file.read_text(encoding="utf-8-sig"), args.limit)
    print(f"{len(parts)} request(s) / {sum(map(len, parts))} characters / {MODEL}")
    if not args.generate:
        for i, part in enumerate(parts, 1):
            print(f"[{i}] {part}")
        return
    key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    if not key:
        raise ValueError("Set ELEVENLABS_API_KEY")
    args.out.mkdir(parents=True, exist_ok=False)
    for i, part in enumerate(parts, 1):
        audio = synthesize(part, key)
        path = args.out / f"{i:04}.mp3"
        with path.open("xb") as output:
            output.write(audio)
        print(path)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(f"Stopped. {exc}") from None
