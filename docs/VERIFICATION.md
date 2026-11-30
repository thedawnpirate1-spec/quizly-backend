# Verification record

Checked on 2026-11-30 using Python 3.14.3 on Windows.

## Automated checks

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

## Browser smoke test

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

## Live media check

The public short video `https://www.youtube.com/watch?v=jNQXAC9IVRw` was downloaded
using the actual yt-dlp/Node/FFmpeg adapter and transcribed with Whisper `base` on CPU.
WAV size: 3,649,142 bytes; transcript length: 190 characters. Elapsed time: 30.4
seconds including the initial 139 MiB Whisper model download. The temporary audio
directory was removed automatically. The cached model remains available locally.
This short-video result does not establish performance for long videos.

## Not yet verified / required handoff

- Real Gemini authentication, quota, model access and a full live generated quiz:
  GEMINI_API_KEY has not been supplied. The adapter was tested with mocked SDK output.
- Actual operator/legal/privacy content: operator details are missing; the supplied
  frontend placeholders are unchanged.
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

## Repeat verification

A subsequent full run again passed all 63 tests with 95% coverage. Five additional
probes in an isolated test database passed: access-only logout, rejected access
after parent deletion, rejected access without sid, inactive-account rejection,
and rejection of an admin quiz with no questions. The frontend returned HTTP 200;
the protected API correctly returned HTTP 401 without authentication.

One test function had grown to 15 physical lines after formatting; moving its
imports to module scope restored the 14-line convention without changing behavior.
Gemini remained unconfigured. GitHub Actions run 46473882184 was again prevented
from starting by the account billing/spending-limit restriction.
