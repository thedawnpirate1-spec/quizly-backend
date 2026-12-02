# Quizly Backend

A local Django REST API for the Developer Akademie Quizly frontend. Users can
register, sign in using HttpOnly JWT cookies, generate quizzes from YouTube videos,
and manage their own quizzes. Each generated quiz contains ten questions with four
distinct choices and one correct answer per question.

## Requirements

- Python 3.14 (tested with 3.14.3 on Windows).
- **FFmpeg installed globally and available on PATH**, including `ffprobe`.
- Node.js 22 or newer on PATH (tested with 24.15.0). yt-dlp uses Node for YouTube
  JavaScript challenges; `yt-dlp[default]` installs matching EJS components.
- Internet access for YouTube, the initial Whisper model download, and Gemini.
- A Gemini API key with access to the configured Flash model.
- Enough disk space for PyTorch, the Whisper model cache and temporary audio.

Whisper runs locally on the CPU. Gemini receives the transcript, not the audio.
No video duration limit has been agreed or imposed; long videos may be slow and
consume significant temporary disk space. This is a local learning application,
not a production deployment configuration.

## Installation (PowerShell)

```powershell
git clone https://github.com/thedawnpirate1-spec/quizly-backend.git quizly
Set-Location quizly
py -3.14 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt -r requirements-ai.txt
Copy-Item .env.example .env
.\.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Put that random value in `DJANGO_SECRET_KEY` in `.env`. Set `GEMINI_API_KEY` locally.
For the model verified end-to-end on 2026-12-02, set
`GEMINI_MODEL=gemini-3.5-flash-lite`. Model availability can vary by account.
Never commit `.env` or paste the key into an issue/chat. For an existing installation,
keep its `.env` and `.venv`; do not overwrite the configuration with the example.

```powershell
ffmpeg -version
node --version
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py createsuperuser
.\.venv\Scripts\python manage.py runserver 127.0.0.1:8000
```

Admin: <http://127.0.0.1:8000/admin/>. No administrator password is shipped.
The first generation downloads the configured Whisper model into the user's
Whisper cache. Restart Django after changing `.env`.

## Run the supplied frontend

The teacher tests this backend with their own frontend. For a local walkthrough,
the supplied reference frontend can be run separately without changing its files.
Keep the backend running, open a second PowerShell terminal in the backend checkout,
and keep the frontend outside the backend repository:

```powershell
git clone https://github.com/Developer-Akademie-Backendkurs/project.Quizly.git ../quizly-frontend
Set-Location ../quizly-frontend
..\quizly\.venv\Scripts\python -m http.server 5500 --bind 127.0.0.1
```

Open <http://127.0.0.1:5500/pages/login.html> and register an account.
The verified frontend revision is `ae8e8637e39d328e3b8a55670db77f121deffb49`.
Serve that directory as the web root. Use **127.0.0.1**, not `localhost`:
the supplied API URL is fixed to `http://127.0.0.1:8000/api/`.

## Configuration

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Required random signing secret; no production fallback |
| `DJANGO_DEBUG` | Local Django debug mode; example enables it |
| `AUTH_COOKIE_SECURE` | `False` for local HTTP; `True` requires HTTPS |
| `GEMINI_API_KEY` | Required for real generation; never returned or logged |
| `GEMINI_MODEL` | Example configuration uses tested `gemini-3.5-flash-lite`; code fallback is `gemini-3.8-flash` |
| `WHISPER_MODEL` | Defaults to multilingual `base`, CPU inference |

## API and security

See [API.md](docs/API.md) for routes, status codes and curl examples, and
[ARCHITECTURE.md](docs/ARCHITECTURE.md) for the session and generation design.

Unsafe API requests require `Origin: http://127.0.0.1:5500` or the local backend
origin. Missing, `null` and untrusted origins are rejected with 403, including
bodyless refresh requests. Non-browser API clients must supply this header too.
Django admin retains Django's normal session and CSRF protection.

JWT cookies are HttpOnly, SameSite=Lax, host-only and scoped to `/api/`.
Logout invalidates the current login's refresh token and all derived access tokens.
Other independently logged-in sessions remain active. Tokens are never exposed
in JSON. Email uniqueness is enforced case-insensitively in SQLite, not just in
the API serializer. Quiz access is owner-scoped.

## Checks

```powershell
.\.venv\Scripts\ruff check .
.\.venv\Scripts\ruff format --check .
.\.venv\Scripts\pytest --cov --cov-report=term-missing
.\.venv\Scripts\python manage.py check
.\.venv\Scripts\python manage.py makemigrations --check --dry-run
.\.venv\Scripts\python -m pip check
```

Tests use a separate database and mock external processing. They do not call Gemini
or download YouTube videos. See [VERIFICATION.md](docs/VERIFICATION.md) for actual
live checks and their limits. Package pins are in the requirements files; the
complete tested Windows environment is recorded in `requirements-lock.txt`.

Expired token rows can be cleaned periodically:

```powershell
.\.venv\Scripts\python manage.py flushexpiredtokens
```

Missing or expired parent sessions are rejected, so cleanup cannot reactivate
previously issued access tokens.

## Troubleshooting

- **403 on POST:** check the Origin header and use the exact frontend URL above.
- **401:** sign in again; access tokens expire after 15 minutes and the parent
  session after one day. The supplied frontend refreshes automatically.
- **Generation returns 500:** confirm the key, model access, FFmpeg/Node PATH and
  network access. The server logs the failure class without transcript or secrets.
- **Slow first quiz:** Whisper downloads its model once and loads it on the CPU.
  Each server process keeps one model; inference is serialized within that process.
- **Markup rejected:** text containing `<` or `>` is intentionally rejected because
  the supplied frontend inserts some titles into HTML. This applies to admin edits too.
- **Unavailable YouTube content:** recognized unavailable, private, age-gated and
  regional video restrictions return 400, as do malformed URLs and live/playlist
  inputs. Bot checks, captchas, rate limits, unknown extractor errors and network
  or tooling failures return 500. Both metadata and audio extraction use this rule.

## Submission scope and verification

- Backend live generation and a full walkthrough in the unchanged frontend
  succeeded with `gemini-3.5-flash-lite`; see VERIFICATION.md. Review generated
  content before use: transcription errors can propagate into quiz questions.
- As confirmed with the teacher on 2026-12-03, the teacher uses their own frontend.
  The reference frontend remains unchanged; its placeholder legal/privacy pages
  are not a blocker for this backend submission. See [LEGAL-HANDOFF.md](docs/LEGAL-HANDOFF.md).
- No persistent game progress is implemented, as agreed with the teacher.
- Frontend code is supplied by Developer Akademie and remains in its own checkout;
  its license and attribution continue to apply.

## References

- [Assignment checklist](https://docs.google.com/document/d/1nNgkctI92ujT3TOtW8hqjhU_wP0pXv2GY3-X7ljVpwo/edit)
- [Endpoint contract](https://cdn.developerakademie.com/courses/Backend/EndpointDoku/quizly.doku.json)
- [Frontend](https://github.com/Developer-Akademie-Backendkurs/project.Quizly)
- [Gemini terms](https://ai.google.dev/gemini-api/terms): check account conditions
  before making the application available to others; local development does not
  establish eligibility for free API usage.
