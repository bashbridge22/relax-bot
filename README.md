# Relaxation Sounds Bot

A faceless YouTube channel bot: it **procedurally synthesizes** ambient audio
(rain, thunder, ocean, fireplace, wind, brown noise), pairs it with a simple
generated background image, renders an MP4, and uploads it to YouTube — on a
schedule, with no manual work once it's set up.

Because the audio is synthesized from scratch (not sampled from anywhere),
there's no copyrighted source material and nothing for Content ID to flag.

## How it works

```
scripts/audio_gen.py        -> synthesizes the soundscape (WAV)
scripts/video_gen.py        -> generates a background image + muxes into MP4
scripts/content_library.py  -> picks sound type/duration, builds title/description/tags
scripts/youtube_uploader.py -> uploads via YouTube Data API
scripts/bot.py               -> orchestrates all of the above (one run = one video)
.github/workflows/publish.yml -> runs bot.py 3x/day on GitHub's servers
```

Each run randomly picks a sound type (never the same as the previous run) and
a duration (1, 3, or 8 hours), generates everything fresh, and uploads it.

## 1. Try it locally first

```bash
pip install -r requirements.txt
sudo apt-get install ffmpeg   # if not already installed

cd scripts
DRY_RUN=1 python3 bot.py
```

`DRY_RUN=1` generates the full video but skips the upload step, so you can
check the output (path is printed at the end) before connecting a real
channel. Note: an 8-hour run takes roughly an hour to render locally; for a
quick check, temporarily edit `DURATION_HOURS_OPTIONS` in
`content_library.py` to something small like `[0.02]` (~1 minute).

## 2. Create the YouTube channel

Just create it normally in YouTube/Google account settings — pick a name,
banner, and profile image that fit the ambient-sounds niche. This part is
outside the bot's scope since it involves visual branding decisions only you
should make.

## 3. Get YouTube API credentials (one-time, ~10 minutes)

1. Go to [Google Cloud Console](https://console.cloud.google.com/) and create
   a new project.
2. Enable the **YouTube Data API v3** (APIs & Services → Library → search for
   it → Enable).
3. Configure the **OAuth consent screen** (APIs & Services → OAuth consent
   screen). Choose "External," fill in the required fields. You can leave it
   in "Testing" mode and just add your own Google account as a test user —
   no need to publish/verify the app for personal use.
4. Create credentials: APIs & Services → Credentials → Create Credentials →
   OAuth client ID → Application type **Desktop app**. Download the JSON —
   rename it `client_secret.json` and put it in the `scripts/` folder
   *locally* (never commit this file).
5. Run the one-time helper, locally, logged into the Google account that owns
   your YouTube channel:
   ```bash
   cd scripts
   pip install google-auth-oauthlib
   python3 get_refresh_token.py
   ```
   It opens a browser, you approve access, and it prints three values:
   `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

## 4. Set up the GitHub repo

1. Push this folder to a **new GitHub repository**.
   - Recommendation: make it **public**. GitHub Actions minutes are unlimited
     on public repos; on a private repo you get 2,000 free minutes/month,
     and this workload (up to ~70 min per 8-hour video × 3/day) can burn
     through that in a few days. A public code repo doesn't expose your
     YouTube credentials — those live in encrypted secrets, not in the code.
2. In the repo: **Settings → Secrets and variables → Actions → New repository
   secret**. Add:
   - `YT_CLIENT_ID`
   - `YT_CLIENT_SECRET`
   - `YT_REFRESH_TOKEN`
3. That's it — `.github/workflows/publish.yml` is already configured to run
   3x/day and use those secrets.

## 5. Test the automated pipeline

Go to the repo's **Actions** tab → "Publish Relaxation Video" → **Run
workflow** (this uses the `workflow_dispatch` trigger, so you don't have to
wait for the schedule). Watch the logs. First run, consider setting
`PRIVACY_STATUS: "unlisted"` in the workflow file so you can review the
result before it's public.

## Customizing

- **Sounds**: add new synthesis functions to `audio_gen.py` and register them
  in the `GENERATORS` dict, then add a matching entry in
  `content_library.py`'s `TEMPLATES`.
- **Visuals**: `video_gen.generate_background()` is a simple gradient — swap
  in your own artwork by pointing `build_video()` at a fixed image path
  instead of generating one. You could also supply a set of images and pick
  one at random per sound type for more variety.
- **Titles/descriptions/tags**: all in `content_library.py` — nothing about
  SEO copy is hardcoded in the pipeline logic.
- **Posting schedule**: edit the `cron` lines in
  `.github/workflows/publish.yml` (cron times are UTC).
- **Video length mix**: edit `DURATION_HOURS_OPTIONS` in
  `content_library.py`.

## Things worth knowing before you scale this up

- **YouTube API daily quota**: the default quota is 10,000 units/day, and a
  video upload costs ~1,600 units. Three uploads/day (~4,800 units) is
  comfortably within that; you have headroom to add more if you want, but if
  you increase frequency substantially you may need to request a quota
  increase from Google.
- **"Made for Kids"**: uploader currently sets `selfDeclaredMadeForKids:
  False`. Ambient/sleep content sometimes appeals to a general audience
  including families — review YouTube's guidance and set this accurately, as
  it affects comments, personalized ads, and other features.
- **Monetization**: YouTube's Partner Program has separate rules and human
  review around "repetitive"/low-effort mass-produced content, and applies
  its own judgment about originality. Procedurally generated audio with
  unique per-video parameters and varied titles/art is a reasonable-faith
  approach, but read YouTube's current monetization policies yourself before
  counting on ad revenue, since enforcement here can change and isn't
  something I can guarantee you'll qualify for.
- **This is unattended automation on a Google account** — keep the refresh
  token secret, and check in on the channel periodically (comments, any
  policy emails from YouTube, etc.) rather than treating it as fully
  hands-off forever.
