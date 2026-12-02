# Verification record

## Submission handoff (2026-12-03)

- The teacher uses their own frontend and accepts the unchanged reference frontend,
  as confirmed by the student. Legal/privacy placeholders are therefore not an
  outstanding backend submission task. See LEGAL-HANDOFF.md.
- The completed implementation plan was removed. README setup/start commands remain
  the installation guide, including a separate terminal for the reference frontend.
- `.env.example` now selects the model verified end-to-end (`gemini-3.5-flash-lite`),
  matching the README instructions. Existing local secrets/configuration were not changed.
- Verified successful GitHub Actions run for `d1fb722`, including dependency
  installation, lint/format, Django/migration checks and pytest:
  https://github.com/thedawnpirate1-spec/quizly-backend/actions/runs/46985633291.

## Real frontend walkthrough (2026-12-02, latest)

The original frontend at commit `ae8e8637e39d328e3b8a55670db77f121deffb49`
was served read-only on 127.0.0.1:5500. A separate backend process on port 8000
used a disposable SQLite database and a dedicated test account; the existing
`db.sqlite3` was not used. Neither port was occupied before the test.

Verified through the browser, without mocks or frontend edits:

- Login and redirect to the empty library.
- Enter video `https://www.youtube.com/watch?v=jNQXAC9IVRw` and click Generate Quiz.
  The real download, Whisper transcription, `gemini-3.5-flash-lite` request and
  database persistence completed; POST returned 201.
- Generated title, description, today's quiz list and YouTube embed appeared.
- Answer all ten questions, reach a 10/10 (100%) result and inspect all ten answers.
- Return to the library and reopen the saved quiz.
- Edit its title, wait for the frontend's save debounce and reload: the edited
  title remained. The backend recorded a successful PATCH.
- Logout succeeded and returned to the login page.

Observed limitations: Whisper again transcribed "trunks" as "punks", and the
very short source produced repetitive questions. Schema-valid output is not a
guarantee of educational quality. Returning to the library also triggered an
unnecessary frontend GET `/api/quizzes/null/` (404), but the library and subsequent
quiz navigation worked. The supplied frontend was deliberately not modified.

The temporary test servers were stopped after verification. No demonstration
account or generated quiz was added to the user's existing database.

## Submission preparation (2026-12-02, latest)

- Corrected YouTube error classification for both metadata inspection and audio
  extraction. Recognized video restrictions return 400; bot/captcha/rate-limit
  failures and unknown extractor errors remain 500. Message matching is conservative
  and depends on yt-dlp wording.
- Seven regression cases failed before the correction. Afterwards all 95 tests
  passed with 98% application statement coverage. Ruff lint/format, Django checks,
  missing-migration checks and `pip check` passed. Function length/docstring checks
  passed using the existing 14-line convention.
- Real generation used an isolated in-memory SQLite database, never the existing
  `db.sqlite3` or running application servers. YouTube video `jNQXAC9IVRw` was
  downloaded and transcribed with local Whisper, then sent to the real Gemini API.
- `gemini-3.8-flash` returned 503 (high demand), then 504 (deadline exceeded).
  `gemini-2.5-flash` returned 404 stating it is unavailable to new users and
  recommending `gemini-3.5-flash-lite`.
- **The full pipeline succeeded with `gemini-3.5-flash-lite` in 13.1 seconds:**
  the generated quiz contained ten questions with four distinct choices and valid
  answers, and all objects were saved through the normal transactional service.
  This also exercised real acceptance of the submitted JSON schema. The local
  ignored `.env` now selects this working model; the code default remains unchanged.
- Content quality is not guaranteed by schema validation: the short sample's
  Whisper transcript rendered "trunks" as "punks", which appeared in generated
  questions. A longer educational video still needs a manual quality check.
- At this stage no browser run had been performed for the live-generated quiz;
  the later real frontend walkthrough is recorded above.
- The backend repository is now public with the user's authorization. A scan of
  reachable Git blobs found no local API/signing secrets, common credential
  patterns, committed `.env` or SQLite database. Commit author name/email were
  explicitly approved for publication. The frontend remains unchanged.
- GitHub Actions successfully ran lint, format, Django/migration checks and pytest
  for correction commit `c2db446`: https://github.com/thedawnpirate1-spec/quizly-backend/actions/runs/46936284489.
  The earlier billing-related CI failure is historical, not a current blocker.

## Code review and corrections (2026-11-30)

The implementation was compared again with the checklist, the endpoint contract and
frontend `ae8e8637e39d328e3b8a55670db77f121deffb49`. The sections further below
describe the earlier state.

Confirmed defects, each reproduced by a failing test or probe before the fix:

1. **Quiz generation could not work.** The request carried
   `responseSchema.additional_properties`, which the Gemini Developer API answers
   with HTTP 400 `Unknown name "additional_properties"` (observed live with an
   invalid key). The mocked client in the old test never serialized the request.
2. Padded option text no longer matched the trimmed answer and failed the quiz.
3. The admin add-account form had no email field; the second such account raised
   a server error.
4. Login with lone surrogate characters raised a server error.
5. Logout with only a refresh cookie did not revoke a deactivated account's session.
6. Removed or private videos returned 500 although the contract reserves 400 for
   invalid URLs.

### Automated checks

- 82 pytest tests passed; application statement coverage 98%.
- Ruff lint and format, Django system check, missing-migration check and
  `pip check` passed. `requirements-lock.txt` matches the installed environment.
- 118 handwritten functions have docstrings and at most 14 lines (`def` to last
  body line, decorators excluded; generated migrations excluded).
- Django 5.2 emits a `URLField.assume_scheme` deprecation warning for admin forms.

### Live checks

All against a throwaway database on ports 8010 (API) and 5501 (frontend). The
frontend was a copy with only its API port changed.

- Eight simultaneous registrations with one email: one 201, seven 400.
- Bad and surrogate logins 401, bodyless refresh/logout without cookies 401,
  foreign origin 403, non-JSON body 415.
- Registration, login, library, title edit surviving reload, video embed, today
  list, ten answers scored 10/10, answer list, delete, logout; afterwards the list
  returned 401 and refresh failed.
- Unavailable video: 400.
- Real download and Whisper transcription of the short video named below, then a
  Gemini request with a deliberately invalid key: `ClientError`, API 500.

The quiz used for the browser run was synthetic.

### Still not verified

- Generation with a valid Gemini key: no key is configured. The request format
  passed the API's field check up to key validation; model access, quota, schema
  acceptance during generation and quiz quality remain unproven.
- Legal and privacy pages show the supplied placeholders; see LEGAL-HANDOFF.md.
- The GitHub Actions result for this push is not covered by this record.

### Known limits (not changed)

- Any `<` or `>` in generated text rejects the whole quiz, which may affect videos
  about mathematics or programming.
- No video duration cap or overall processing deadline.
- The frontend treats 403 for another user's quiz like an expired login.
- The admin cannot swap two question positions in one save and accepts any URL as
  a quiz video URL.
- Generation failures are logged by exception class only.

## Earlier record

Checked on 2026-11-30 using Python 3.14.3 on Windows.

### Automated checks (earlier)

- 63 pytest tests passed; measured application statement coverage: 95%.
- Ruff lint and formatting passed.
- Django system checks passed; no missing migrations.
- All migrations applied successfully to the local SQLite database.
- `pip check` reported no broken requirements.
- AST inspection confirmed all handwritten functions (including tests) have
  docstrings and contain at most 14 physical lines. Generated migrations excluded.
- Tests verify registration, malformed JSON/credentials, duplicate emails,
  cookie flags, refresh, logout with expired access, session isolation,
  parent expiry, ownership, editing/deletion, URL normalization, generated schemas,
  download adapters, transcription adapters, rollback and tempfile cleanup.

### Browser smoke test

Chrome with frontend `ae8e8637e39d328e3b8a55670db77f121deffb49`, frontend on
127.0.0.1:5500 and backend on 127.0.0.1:8000:

- Login redirected to the library with the authenticated user's quiz.
- Quiz detail and YouTube embed loaded.
- Title typed with keyboard input persisted and survived reload.
- Ten questions could be answered and produced a 10/10, 100% result.
- Answer review displayed all ten correct answers.
- Logout returned to the login page.

These checks used a clearly labelled synthetic quiz, not AI-generated content.
The supplied frontend saves edits after a one-second keydown debounce; navigating
away immediately can lose edits. Its code was not changed.

### Live media check

The public short video `https://www.youtube.com/watch?v=jNQXAC9IVRw` was downloaded
using the actual yt-dlp/Node/FFmpeg adapter and transcribed with Whisper `base` on CPU.
WAV size: 3,649,142 bytes; transcript length: 190 characters. Elapsed time: 30.4
seconds including the initial 139 MiB Whisper model download. The temporary audio
directory was removed automatically. The cached model remains available locally.
This short-video result does not establish performance for long videos.

### Not yet verified at that time

- Real Gemini authentication, quota, model access and a full live generated quiz:
  GEMINI_API_KEY has not been supplied. The adapter was tested with mocked SDK output.
- Actual operator/legal/privacy content: the supplied frontend placeholders are
  unchanged.
- No production deployment, multi-process load test or browser matrix is claimed.
- No external security audit is claimed. This is a local development implementation.

GitHub Actions runs independent API checks without downloading Whisper models or
calling external AI services. Its run status is separate from the local results above.

The initial GitHub Actions run did **not start any test steps**: GitHub reported
failed recent account payments or an insufficient spending limit. The account
owner must resolve Billing & plans before rerunning the workflow. No billing
settings were changed. Run: https://github.com/thedawnpirate1-spec/quizly-backend/actions/runs/46473730317

The synthetic browser-test account and its quiz were removed after verification.
No demonstration password or seeded account is included in the repository.

### Repeat verification

A subsequent full run again passed all 63 tests with 95% coverage. Five additional
probes in an isolated test database passed: access-only logout, rejected access
after parent deletion, rejected access without sid, inactive-account rejection,
and rejection of an admin quiz with no questions. The frontend returned HTTP 200;
the protected API correctly returned HTTP 401 without authentication.

One test function had grown to 15 physical lines after formatting; moving its
imports to module scope restored the 14-line convention without changing behavior.
Gemini remained unconfigured. GitHub Actions run 46473882184 was again prevented
from starting by the account billing/spending-limit restriction.
