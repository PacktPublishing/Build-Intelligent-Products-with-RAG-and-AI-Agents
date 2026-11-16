# ResumeRoast v1 scope contract

## 1 One-liner

It critiques a resume for job seekers so they can identify unclear bullets and improve evidence of role-relevant experience.

## 2 User

Active job seekers who need specific feedback. This release is evaluated by invited testers using synthetic examples, before collecting real resumes.

## 3 Problem evidence

Use the dated Chapter 2 research record: competitor observations, relevant interview accounts, and waitlist follow-up. The illustrative complaints and small sample are not a measured market verdict.

## 4 Core action

Upload one synthetic resume PDF and a short target-role title; receive a validated subjective 1–10 coaching score and a specific critique grounded in the extracted text.

## 5 Five nodes

- Landing: explain the synthetic-data and session-only boundary.
- Auth/session: admit an invited tester with a demo code, without claiming verified identity.
- Home: show this active session's full critiques.
- Input: a bounded PDF and target-role title.
- Output: validated score and critique retained through ordinary session reruns.

## 6 Stack commitment

Streamlit and one provider, with separate configured critique and resume-validity models. Python/pypdf extracts text; the budget model does not parse PDFs. The hosted app uses session-only feedback, while storage.py teaches CSV locally with fictional labels. No vector store or agent. Sum actual check and critique usage at current rates for the full action. Byte, character, role, token, output, and shared process-call limits bound the invited test. A restart resets admission; this is not a durable dollar cap.

## 7 Out of scope

Real resumes; verified personal accounts; cross-session history; durable hosted records; OCR; visual PDF layout assessment; cover letters; job-posting tools; payments; admin dashboards. Verified accounts and durable ownership-protected records arrive together in Chapter 7.

## 8 Done when

All three invited testers complete the core action unaided with synthetic fixtures. Full critiques survive ordinary widget reruns and remain isolated between active sessions. Refresh/restart behavior is disclosed and verified. Offline regression checks pass; repeated live fixtures and a small human comparison meet the quality bar. The operator reviews actual two-call usage, pauses access before the test budget is exceeded, and reviews it before resetting a process counter.
