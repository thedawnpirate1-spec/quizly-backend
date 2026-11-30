# Architecture and decisions

## Boundaries

- `config`: local settings, routing and origin verification.
- `accounts`: custom AbstractUser, registration, cookie JWT sessions.
- `quizzes`: models, admin, API serializers and generation adapters.
- `tests`: isolated contract, ownership, validation, cleanup and failure tests.

No queue, background worker, Redis, deployment stack or persistent game progress.

## Session revocation

Login creates a SimpleJWT refresh token and sets `sid` to its `jti` before deriving
an access token. Rotation is disabled. Every access request verifies the JWT and
requires an OutstandingToken with matching `sid`, user ID, future expiry and no
Blacklist entry. Missing parent rows are rejected. This prevents blacklist cleanup
from reactivating access tokens which outlive the parent refresh token.

Logout prefers refresh authentication and falls back to a valid access token's
session. It blacklists that parent and deletes both cookies. Independent sessions
are not revoked. Refresh also checks that the account remains active.

## Origin verification

The unchanged frontend does not send Django CSRF tokens. A mandatory exact Origin
allowlist protects all unsafe `/api/` requests, including empty refresh/logout POSTs.
SameSite and credentialed CORS are additional protections, not substitutes for the
origin check. Missing Origin is intentionally rejected, even for command-line
clients. The admin uses Django's separate session and CSRF protection.

## Data integrity

Email uses a functional unique constraint on `Lower(email)` in SQLite. Username
authentication remains unchanged. API validation normalizes email to lowercase.
Quiz and question writes validate their models; serializers allow only intended
fields. Individual admin question deletion/addition is disabled; the quiz inline
requires ten questions. Bulk ORM updates bypass validation and are not used by
application workflows.

Plain-text fields reject angle brackets instead of using an unsafe strip-tags
routine or storing HTML-escaped text that would render incorrectly in other UI
contexts. This deliberately disallows literal angle-bracket notation too.

## Generation

Canonical YouTube URL -> metadata validation -> yt-dlp audio -> FFmpeg WAV ->
Whisper CPU transcript -> Gemini structured JSON -> Pydantic semantic validation ->
atomic quiz and question insertion. The schema is sent as `response_json_schema`;
the Developer API rejects the `additional_properties` field which the SDK emits
when the same strict model is passed as `response_schema`. Audio lives in TemporaryDirectory and is
removed even when processing fails. Transcripts are not persisted.

Network processing happens outside database transactions. A process-local lock
serializes Whisper inference, with one cached model. Separate processes have
separate caches; multi-process production operation is outside this local scope.

The downloader uses Node/EJS and finite network retry/socket settings. Gemini has
a 120-second HTTP timeout. There is no overall processing deadline or duration cap;
this must be revisited if moving beyond trusted local use.
