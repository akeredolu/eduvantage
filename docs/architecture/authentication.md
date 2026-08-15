Markdown
# Authentication Architecture & Domain Reference

## Overview
The Authentication module provides an enterprise-ready, multi-tenant authentication engine designed using Clean Architecture principles. It decouples HTTP layers from business domain rules, isolates database operations into Repositories and Selectors, and emits Domain Events for auditing and notifications.

---

## Core Layers & Responsibilities

Browser → URLs → Views → Forms → Services ┬→ Repositories (Writes)
├→ Selectors (Reads)
└→ Domain Events → Listeners → Audit / Notifications


1. **Views & Forms:** Handle input sanitization, HTTP request parsing, and response rendering.
2. **Services (`apps.authentication.services`):** Enforce domain logic, throttle brute-force login attempts, handle password rotation, and issue tokens/sessions.
3. **Repositories (`apps.authentication.repositories`):** Execute state-changing database operations.
4. **Selectors (`apps.authentication.selectors`):** Perform read-only database queries and analytics aggregations.
5. **Context (`apps.authentication.utils`):** Manages request-scoped `ContextVar` store (`current_tenant`) across asynchronous and middleware boundary execution.

---

## Security Policies
* **Brute Force Protection:** 5 consecutive failed authentication attempts trigger an automatic account lock for 15 minutes.
* **Session Tracking:** Collects client IP, browser, operating system, and device metadata per active session.
* **Session Invalidation:** Terminating a session revokes access across both the DB level (`UserSession.is_active = False`) and Django's underlying `SessionStore`.

---

## Event-Driven Architecture
Services issue domain events via Python signals / event dispatchers:

| Event Name | Trigger | Consumers / Listeners |
| :--- | :--- | :--- |
| `LOGIN_SUCCESS` | Valid credentials submitted | Creates `UserSession`, records Audit Log |
| `LOGIN_FAILED` | Invalid credentials submitted | Increments attempt cache, records Audit Log |
| `ACCOUNT_LOCKED` | Failed threshold reached | Records Audit Log, dispatches Security Email |
| `PASSWORD_CHANGED` | Password updated | Invalidates alternative sessions, sends Email |
| `LOGOUT` | Explicit user termination | Sets `UserSession.is_active = False` |

---

## Extension Points
* **Multi-Factor Authentication (MFA):** Inject an MFA validation interceptor inside `SecurityService.authenticate()` prior to issuing final user session tokens.
* **OAuth2 / Single Sign-On (SSO):** Exter