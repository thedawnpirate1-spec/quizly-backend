# Legal page handoff

`pages/legalnotice.html` and `pages/privacy.html` have been filled in the separate
frontend checkout, together with scrolling and small-screen styles in
`shared/css/policy.css`. The change is committed only locally on the branch
`legal-pages`; it is not part of this repository and has not been pushed.
Operator details are deliberately not recorded here.

The privacy text is a technical draft derived from this backend and the Gemini
API terms. It is not legal advice and has not been reviewed by a lawyer.

## Open points

- The supplied start and login pages have no links to the legal pages, although
  the checklist asks for footer links. Registration links only the privacy policy.
- The quiz overview embeds youtube.com without prior consent.
- Review the privacy text again whenever data handling changes.
- Decide how the frontend change is submitted. The pages contain a private
  address, and the frontend license restricts public redistribution.
