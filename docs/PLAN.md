# Quizly implementation plan

Build a local Django REST backend for the supplied Quizly frontend.

## Decisions
- Backend: C:/Users/theda/Dev/quizly; separate repository quizly-backend.
- Frontend: separate sibling checkout, unchanged except legal pages.
- English code, documentation and small, independently checked commits.
- No persistent game progress (approved by the teacher).
- Cookie JWT authentication; logout revokes the current session only.
- Strict Origin checks on unsafe API requests, including empty refresh requests.
- Session identifiers bind access tokens to their parent refresh token.
- Check parent existence, expiry and blacklist to prevent revocation resurrection.
- Case-insensitive email uniqueness enforced in the database.
- Synchronous YouTube audio -> local Whisper -> Gemini Flash -> validated quiz.
- Ten questions, four distinct answers each. Atomic database writes only.
- Temporary audio files removed on success and failure.
- Local HTTP only; no deployment. Secrets remain outside Git.

## Iterations
1. Plan and Git baseline.
2. Django settings, dependencies and test tools.
3. Registration and user model.
4. Cookie login, refresh and revocation, with tests.
5. Quiz models and admin.
6. Owner-scoped read/update/delete endpoints.
7. YouTube URL validation and audio download.
8. Whisper transcription and Gemini structured generation.
9. Creation endpoint and failure/cleanup tests.
10. Frontend integration, documentation and final verification.

## Sources
- https://github.com/Developer-Akademie-Backendkurs/project.Quizly/tree/ae8e863
- https://docs.google.com/document/d/1nNgkctI92ujT3TOtW8hqjhU_wP0pXv2GY3-X7ljVpwo/edit
- https://cdn.developerakademie.com/courses/Backend/EndpointDoku/quizly.doku.json

## Remaining external inputs
Gemini API key. The frontend legal pages are filled locally; see LEGAL-HANDOFF.md.
No arbitrary video duration cap is agreed; measure before choosing one.
