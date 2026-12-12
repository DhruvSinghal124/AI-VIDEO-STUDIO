"""Opt-in publishing adapters for YouTube Shorts and Instagram Reels.

Uploads are never started unless the caller passes confirm_upload=True.
Credentials are read from local OAuth files or environment variables and are
never written to the project bundle or included in returned reports.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


def load_upload_metadata(path: str | Path) -> dict[str, Any]:
    metadata = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(metadata, dict):
        raise TypeError("Upload metadata must be a JSON object.")
    title_options = metadata.get("title_options", [])
    title = str(metadata.get("title") or (title_options[0] if title_options else "")).strip()
    description = str(metadata.get("description", "")).strip()
    hashtags = metadata.get("hashtags", [])
    if not isinstance(hashtags, list) or not all(isinstance(tag, str) for tag in hashtags):
        raise TypeError("Upload metadata hashtags must be a list of strings.")
    caption = "\n\n".join(part for part in [description, " ".join(hashtags)] if part)
    return {"title": title[:100] or "New short", "description": description,
            "hashtags": hashtags, "caption": caption[:2200]}


def _youtube_upload(
    video_path: Path,
    metadata: dict[str, Any],
    *,
    client_secrets: Path,
    token_file: Path,
    privacy: str,
) -> dict[str, Any]:
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from googleapiclient.errors import HttpError
        from googleapiclient.http import MediaFileUpload
    except ImportError as exc:
        raise RuntimeError(
            'YouTube publishing dependencies missing. Install with: pip install -e ".[publish-youtube]"'
        ) from exc

    scopes = ["https://www.googleapis.com/auth/youtube.upload"]
    credentials = None
    if token_file.is_file():
        credentials = Credentials.from_authorized_user_file(str(token_file), scopes)
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
    if not credentials or not credentials.valid:
        if not client_secrets.is_file():
            raise FileNotFoundError(
                f"OAuth client secrets not found: {client_secrets}. Create a Desktop OAuth client in Google Cloud."
            )
        flow = InstalledAppFlow.from_client_secrets_file(str(client_secrets), scopes)
        credentials = flow.run_local_server(port=0)
    token_file.parent.mkdir(parents=True, exist_ok=True)
    token_file.write_text(credentials.to_json(), encoding="utf-8")

    youtube = build("youtube", "v3", credentials=credentials)
    tags = [tag.lstrip("#") for tag in metadata["hashtags"]]
    body = {
        "snippet": {
            "title": metadata["title"],
            "description": metadata["caption"],
            "tags": tags[:500],
            "categoryId": "22",
        },
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False},
    }
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=MediaFileUpload(str(video_path), chunksize=8 * 1024 * 1024, resumable=True),
    )
    response = None
    retries = 0
    while response is None:
        try:
            _, response = request.next_chunk()
            retries = 0
        except HttpError as exc:
            if exc.resp.status not in {500, 502, 503, 504} or retries >= 5:
                raise
            time.sleep(min(2 ** retries, 30))
            retries += 1
    video_id = response.get("id")
    return {"status": "UPLOADED", "platform": "youtube", "video_id": video_id,
            "url": f"https://www.youtube.com/watch?v={video_id}" if video_id else None,
            "privacy": privacy}


def _meta_request(url: str, fields: dict[str, str], *, timeout: int = 60) -> dict[str, Any]:
    data = urllib.parse.urlencode(fields).encode("utf-8")
    request = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Meta Graph API returned HTTP {exc.code}: {detail[:1200]}") from exc
    if not isinstance(payload, dict):
        raise RuntimeError("Meta Graph API returned an unexpected response.")
    if "error" in payload:
        raise RuntimeError(f"Meta Graph API error: {payload['error']}")
    return payload


def _instagram_upload(
    metadata: dict[str, Any],
    *,
    public_video_url: str,
    ig_user_id: str,
    access_token: str,
    api_version: str,
    share_to_feed: bool,
    timeout: int = 600,
) -> dict[str, Any]:
    if not public_video_url.startswith("https://"):
        raise ValueError("Instagram Reels requires a publicly reachable HTTPS video URL.")
    if not ig_user_id.strip() or not access_token.strip():
        raise ValueError("Instagram user ID and Meta access token are required.")
    base = f"https://graph.facebook.com/{api_version}"
    created = _meta_request(
        f"{base}/{urllib.parse.quote(ig_user_id, safe='')}/media",
        {
            "media_type": "REELS",
            "video_url": public_video_url,
            "caption": metadata["caption"],
            "share_to_feed": str(share_to_feed).lower(),
            "access_token": access_token,
        },
    )
    container_id = str(created.get("id", ""))
    if not container_id:
        raise RuntimeError("Instagram did not return a media container ID.")

    deadline = time.monotonic() + timeout
    status = "IN_PROGRESS"
    while time.monotonic() < deadline:
        query = urllib.parse.urlencode({
            "fields": "status_code,status",
            "access_token": access_token,
        })
        status_data = json.loads(urllib.request.urlopen(
            f"{base}/{urllib.parse.quote(container_id, safe='')}?{query}", timeout=60
        ).read().decode("utf-8"))
        status = str(status_data.get("status_code", "IN_PROGRESS")).upper()
        if status == "FINISHED":
            break
        if status in {"ERROR", "EXPIRED"}:
            raise RuntimeError(f"Instagram Reel container processing failed: {status_data}")
        time.sleep(5)
    else:
        raise TimeoutError("Instagram Reel container did not finish processing before timeout.")

    published = _meta_request(
        f"{base}/{urllib.parse.quote(ig_user_id, safe='')}/media_publish",
        {"creation_id": container_id, "access_token": access_token},
    )
    media_id = published.get("id")
    return {"status": "PUBLISHED", "platform": "instagram",
            "media_id": media_id, "container_id": container_id}


def publish_video(
    video_path: str | Path,
    metadata_path: str | Path,
    *,
    platform: str,
    confirm_upload: bool = False,
    privacy: str = "unlisted",
    client_secrets: str | Path = "secrets/youtube_client_secrets.json",
    token_file: str | Path = "secrets/youtube_token.json",
    public_video_url: str | None = None,
    ig_user_id: str | None = None,
    access_token_env: str = "META_ACCESS_TOKEN",
    api_version: str = "v27.0",
    share_to_feed: bool = True,
) -> dict[str, Any]:
    """Validate an upload request; dry-run by default and upload only after explicit confirmation."""
    video = Path(video_path)
    if not video.is_file():
        raise FileNotFoundError(f"Video file not found: {video}")
    metadata = load_upload_metadata(metadata_path)
    platform = platform.casefold()
    if platform not in {"youtube", "instagram"}:
        raise ValueError("Supported platforms are youtube and instagram.")

    preview = {
        "status": "DRY_RUN",
        "platform": platform,
        "video": str(video.resolve()),
        "title": metadata["title"],
        "caption_preview": metadata["caption"][:500],
        "upload_required": True,
        "confirmation_required": True,
    }
    if not confirm_upload:
        return preview

    if platform == "youtube":
        if privacy not in {"private", "unlisted", "public"}:
            raise ValueError("YouTube privacy must be private, unlisted or public.")
        return _youtube_upload(
            video, metadata, client_secrets=Path(client_secrets),
            token_file=Path(token_file), privacy=privacy,
        )

    access_token = os.environ.get(access_token_env, "")
    if not public_video_url:
        raise ValueError("Pass --public-video-url for a publicly reachable hosted Reel.")
    return _instagram_upload(
        metadata, public_video_url=public_video_url, ig_user_id=ig_user_id or "",
        access_token=access_token, api_version=api_version, share_to_feed=share_to_feed,
    )
