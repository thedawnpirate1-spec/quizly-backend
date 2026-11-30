# Legal page handoff

The provided frontend contains placeholder text in `pages/legalnotice.html` and
`pages/privacy.html`. Operator name, address and contact email are not yet entered
in these pages and are deliberately not recorded in this repository. Do not invent
them or treat the placeholders as submission-ready.

The authorized changes are limited to these legal pages. Their content should
accurately describe the actual local setup, including:

- account details and password hashes stored in the local SQLite database;
- HttpOnly access/refresh cookies and their lifetimes;
- temporary audio processing and local Whisper inference;
- transcript transfer to the configured Gemini service;
- YouTube embeds loaded by the supplied frontend;
- retention/deletion practices and the operator's contact details.

No unrelated frontend changes have been made. Once the operator supplies the
details, update the pages in the separate frontend checkout and commit that change
there in English. This handoff is a technical inventory, not a completed privacy
notice or legal assessment.
