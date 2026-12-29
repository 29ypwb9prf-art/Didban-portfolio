# Didban — Operations Workspace (portfolio edition)

A self-contained, independent demonstration of operational reporting, task assignment and review workflows. It uses fictional people and simulated data. It is not the original deployed application, contains no employer source code or infrastructure information, and is not connected to any corporate service.

## Quick start

Requires Python 3.10+ and a modern browser. No packages, credentials or external services.

```sh
python app.py
```

Open <http://127.0.0.1:8082>. Use the role selector to switch between the fictional operations lead and two reporters. Restarting the process resets all demo state.

### Try it

1. Switch to Alex. Create a daywork or shift report, submit it, then recall it.
2. Submit again. Switch to the lead and mark the report reviewed.
3. Switch back to Alex: the reviewed report cannot be recalled or edited.
4. Assign a task as the lead, reply as the assigned reporter, then close or return it as the lead.
5. Inspect the timestamped activity log. Reporters see their own records; the lead sees all records.

## Design

- Python standard-library HTTP server; in-memory transactional state with a reentrant lock.
- HTML/CSS/JavaScript client, responsive dashboard, accessible form controls.
- JSON API with server-side state transitions, actor-level record filtering and explicit validation.
- No production authentication: the role selector supplies a simulated actor header. This is intentionally local-only. A production deployment would require real identity, authorization, CSRF/session controls, durable storage, encrypted transport, lifecycle and audit policies, operational testing, and security review. Do not expose this demo over the network.

## Tests

```sh
python -m unittest -v
```

The tests cover reporting and recall boundaries, owner isolation, task transitions and validation. Run the server to try the interactive UI.

## Portfolio context

This illustrative implementation demonstrates how operational requirements can be translated into a small, testable application with AI-assisted development. It is a newly created portfolio edition, not a claim that the original internal application has this architecture or that the code was authored without AI assistance.
