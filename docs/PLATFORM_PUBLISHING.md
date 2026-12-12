# Optional Platform Publishing

Publishing is deliberately separate from video generation. The CLI defaults to a dry-run preview and only makes a platform upload request when the user explicitly adds `--confirm-upload`.

## YouTube Shorts

- Enable YouTube Data API v3 in a Google Cloud project.
- Create a Desktop OAuth client and keep its JSON file in the ignored `secrets/` directory.
- Install the optional dependency group: `pip install -e ".[publish-youtube]"`.
- The first confirmed upload opens a local OAuth consent flow. Refresh credentials are stored in `secrets/youtube_token.json`, which is ignored by Git.
- Default visibility is `unlisted`; choose `private`, `unlisted` or `public` deliberately.
- Upload uses YouTube Data API v3 `videos.insert` with resumable media transfer.

Example:

```powershell
aivs publish --platform youtube --video outputs/final.mp4 --metadata outputs/project/upload_pack.json
aivs publish --platform youtube --video outputs/final.mp4 --metadata outputs/project/upload_pack.json --confirm-upload --privacy unlisted
```

## Instagram Reels

Requires an eligible Instagram professional account, the appropriate Meta app permissions and a valid Meta access token. The completed MP4 must be hosted at a publicly reachable HTTPS URL so Meta can fetch it. This command does not create or host a CDN copy.

```powershell
$env:META_ACCESS_TOKEN = "YOUR_META_ACCESS_TOKEN"
aivs publish --platform instagram --video outputs/final.mp4 --metadata outputs/project/upload_pack.json --public-video-url https://your-public-host/final.mp4 --ig-user-id YOUR_IG_USER_ID
aivs publish --platform instagram --video outputs/final.mp4 --metadata outputs/project/upload_pack.json --public-video-url https://your-public-host/final.mp4 --ig-user-id YOUR_IG_USER_ID --confirm-upload
```

The adapter creates a `REELS` media container, polls processing status, and calls `media_publish` only after the container reports `FINISHED`.

## Security and review

- Tokens are read from environment variables or ignored local OAuth files; never put them in source code, CLI arguments, upload metadata or project ZIPs.
- `.gitignore` excludes the local `secrets/` directory, token JSON files and OAuth client-secret JSON files.
- Dry-run mode validates local inputs and previews metadata but never contacts the upload endpoints.
- Publishing requires explicit `--confirm-upload`; generation itself never publishes.
- Platform account eligibility, app review, scopes, rate limits, media specifications and terms remain the user's responsibility.
- Inspect the final MP4, caption, title, account and privacy before confirming. Public posting may be difficult or impossible to reverse.
