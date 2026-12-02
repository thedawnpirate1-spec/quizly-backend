# API contract

Base URL: `http://127.0.0.1:8000/api/`. JSON request/response bodies, except empty
refresh/logout requests and the 204 delete response. Authentication uses cookies.

| Method | Path | Input | Success |
| --- | --- | --- | --- |
| POST | `register/` | username, email, password, confirmed_password | 201 |
| POST | `login/` | username, password | 200 and two cookies |
| POST | `token/refresh/` | empty; refresh cookie | 200 and access cookie |
| POST | `logout/` | empty; refresh or access cookie | 200, cookies deleted |
| GET | `quizzes/` | none | 200, array of owned quizzes |
| POST | `quizzes/` | `{"url":"https://youtu.be/abcdefghijk"}` | 201, complete quiz |
| GET | `quizzes/{id}/` | none | 200, complete owned quiz |
| PATCH | `quizzes/{id}/` | title and/or description | 200, complete updated quiz |
| DELETE | `quizzes/{id}/` | none | 204, empty body |

Quiz fields: `id`, `title`, `description`, `video_url`, `created_at`, `updated_at`,
`questions`. Question fields: `id`, `question_title`, `question_options`, `answer`,
`created_at`, `updated_at`. The answer equals one option's text. Question timestamps
are returned consistently, including GET; the source examples differ on this point.

Lists are not paginated and use newest creation time first, then descending ID.
Questions are ordered by position. PUT is not supported (405). IDs, ownership,
video URL and questions cannot be changed through PATCH.

Registration requires a username of at least three characters, a valid unique
email, matching passwords, and at least six password characters including a
lowercase letter, uppercase letter and digit. Errors additionally populate
`username`, because that is the only error field read by the supplied frontend.

## Errors

- 400: invalid input, duplicate registration, unsupported live/playlist content, or
  a recognized unavailable/private/age-gated/region-restricted video.
- 401: missing, invalid or expired authentication. Invalid login uses a generic message.
- 403: untrusted request origin or another user's existing quiz.
- 404: quiz does not exist.
- 405: unsupported method.
- 415: unsupported non-JSON body type.
- 500: network, download tooling, transcription, generation or server failure,
  including YouTube bot checks, captchas, rate limits and unknown extractor errors.

Both metadata inspection and audio extraction use the same error classification.
Video restrictions are recognized conservatively from yt-dlp messages; unexpected
wording remains a server failure rather than being attributed to the input URL.

Unsuccessful logout without usable authentication returns 401 and still expires
the auth cookies. A valid refresh cookie can authenticate logout when access has
expired. Origin rejection happens before any cookie or token changes.

The frontend retries both 401 and 403 after refreshing, and redirects to login on
a repeated failure. Its treatment of ownership-related 403 is an upstream UI
limitation; the backend follows the documented status codes.

## Example requests (PowerShell)

```powershell
$headers = @{ Origin = 'http://127.0.0.1:5500' }
$credentials = @{ username = 'your-user'; password = 'your-password' } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:8000/api/login/ -Method Post -Headers $headers `
  -ContentType application/json -Body $credentials -SessionVariable quizlySession
Invoke-RestMethod http://127.0.0.1:8000/api/quizzes/ -WebSession $quizlySession
Invoke-RestMethod http://127.0.0.1:8000/api/token/refresh/ -Method Post `
  -Headers $headers -WebSession $quizlySession
Invoke-RestMethod http://127.0.0.1:8000/api/logout/ -Method Post `
  -Headers $headers -WebSession $quizlySession
```
