# Behavior Specification: bookmarks-api

## Purpose

Provide a minimal HTTP REST service for creating, listing, fetching, and deleting web bookmarks with deterministic RFC 9457 error responses and optional header-based idempotency.

## Out of Scope

- `OOS-001`: User authentication, multi-tenant authorization, or API key management.
- `OOS-002`: Fetching remote bookmark URLs to scrape page titles, favicons, or metadata.
- `OOS-003`: Full-text search or cursor pagination beyond the declared `tag` and `limit` query parameters.

## Requirements

### Requirement: REQ-BM-001 Liveness probe

WHEN `GET /healthz` is requested, the bookmarks-api SHALL return HTTP `200` with JSON body `{"status":"ok"}`.

#### Scenario: Service healthy
- **GIVEN** the bookmarks-api process is listening on its declared address
- **WHEN** a client sends `GET /healthz`
- **THEN** the response status is `200` with `Content-Type: application/json` and exact body `{"status":"ok"}`

### Requirement: REQ-BM-002 Bookmark creation

WHEN `POST /v1/bookmarks` receives a valid `CreateBookmarkRequest` whose `url` does not already exist, the bookmarks-api SHALL persist the bookmark and return HTTP `201` with the created `Bookmark` JSON object.

#### Scenario: Create new bookmark with tags
- **GIVEN** no bookmark exists with URL `https://example.com/spec`
- **WHEN** a client sends `POST /v1/bookmarks` with `{"url":"https://example.com/spec","title":"Spec","tags":["sdd"]}`
- **THEN** the response status is `201` and the body contains `id` (UUID), `created_at` (RFC 3339 date-time), and the submitted fields

#### Scenario: Reject duplicate URL
- **GIVEN** a bookmark already exists with URL `https://example.com/spec`
- **WHEN** a client sends `POST /v1/bookmarks` with `{"url":"https://example.com/spec","title":"Dup"}` and no matching `Idempotency-Key`
- **THEN** the response status is `409` with `Content-Type: application/problem+json` matching `ProblemDetails`

### Requirement: REQ-BM-003 Idempotent bookmark creation

WHERE an `Idempotency-Key` header is supplied on `POST /v1/bookmarks`, the bookmarks-api SHALL return the originally created `Bookmark` for repeated requests with the same key and payload without creating a duplicate record.

#### Scenario: Replay with identical Idempotency-Key and payload
- **GIVEN** a prior `POST /v1/bookmarks` succeeded with `Idempotency-Key: key-123`
- **WHEN** the client replays the identical request with `Idempotency-Key: key-123`
- **THEN** the response returns the same bookmark `id` and `created_at` and total stored bookmark count does not increase

#### Scenario: Reject malformed Idempotency-Key
- **GIVEN** the bookmarks-api is running
- **WHEN** a client sends `POST /v1/bookmarks` with an `Idempotency-Key` exceeding 128 characters
- **THEN** the response status is `400` with `application/problem+json`

### Requirement: REQ-BM-004 List bookmarks ordered by creation time

WHEN `GET /v1/bookmarks` is requested, the bookmarks-api SHALL return matching bookmarks ordered by `created_at` descending, bounded by `limit` (default `20`, range `1..100`) and optionally filtered by exact `tag`.

#### Scenario: Filter by tag with explicit limit
- **GIVEN** three bookmarks exist, two tagged `"rust"` and one tagged `"go"`
- **WHEN** a client sends `GET /v1/bookmarks?tag=rust&limit=1`
- **THEN** the response status is `200` and `items` contains only the most recently created `"rust"` bookmark

#### Scenario: Reject out-of-range limit
- **GIVEN** the bookmarks-api is running
- **WHEN** a client sends `GET /v1/bookmarks?limit=101`
- **THEN** the response status is `400` with `application/problem+json`

### Requirement: REQ-BM-005 Fetch bookmark by ID

WHEN `GET /v1/bookmarks/{id}` is requested with a valid UUID, the bookmarks-api SHALL return HTTP `200` with the bookmark if it exists or HTTP `404` `ProblemDetails` otherwise.

#### Scenario: Fetch existing bookmark
- **GIVEN** a bookmark with UUID `id` exists
- **WHEN** a client sends `GET /v1/bookmarks/{id}`
- **THEN** the response status is `200` and the body equals the stored `Bookmark`

#### Scenario: Fetch missing bookmark
- **GIVEN** no bookmark exists for UUID `00000000-0000-4000-8000-000000000001`
- **WHEN** a client sends `GET /v1/bookmarks/00000000-0000-4000-8000-000000000001`
- **THEN** the response status is `404` with `application/problem+json`

### Requirement: REQ-BM-006 Delete bookmark by ID

WHEN `DELETE /v1/bookmarks/{id}` is requested with a valid UUID, the bookmarks-api SHALL delete the bookmark and return HTTP `204` if it exists or HTTP `404` `ProblemDetails` if absent.

#### Scenario: Delete existing bookmark
- **GIVEN** a bookmark with UUID `id` exists
- **WHEN** a client sends `DELETE /v1/bookmarks/{id}`
- **THEN** the response status is `204` with an empty body and a subsequent `GET /v1/bookmarks/{id}` returns `404`

#### Scenario: Delete nonexistent bookmark
- **GIVEN** no bookmark exists for UUID `00000000-0000-4000-8000-000000000002`
- **WHEN** a client sends `DELETE /v1/bookmarks/00000000-0000-4000-8000-000000000002`
- **THEN** the response status is `404` with `application/problem+json`

### Requirement: REQ-BM-007 Strict payload validation

IF a request contains unknown JSON properties, missing required fields, or constraint violations declared in `protocol/openapi.yaml`, THEN the bookmarks-api SHALL reject it with HTTP `400` `ProblemDetails` without leaking internal stack traces.

#### Scenario: Unknown field in create request
- **GIVEN** the bookmarks-api is running
- **WHEN** a client sends `POST /v1/bookmarks` with `{"url":"https://example.com","title":"Ex","extra":true}`
- **THEN** the response status is `400`, the body conforms to `ProblemDetails`, and no stack trace appears in `detail`

## Invariants

### Invariant: INV-BM-001 Strict schema conformance
- **Category:** `format`
- **Verification:** `contract`

The bookmarks-api SHALL only emit JSON payloads that satisfy `additionalProperties: false` and all schema constraints in `protocol/openapi.yaml`.

### Invariant: INV-BM-002 Descending creation order
- **Category:** `ordering`
- **Verification:** `pbt`

The bookmarks-api SHALL always return `items` from `GET /v1/bookmarks` sorted in non-increasing `created_at` order for any sequence of insertions.

### Invariant: INV-BM-003 Idempotency count stability
- **Category:** `idempotency`
- **Verification:** `pbt`

The bookmarks-api SHALL preserve the exact set of stored bookmarks across any number of duplicate `POST /v1/bookmarks` replays sharing the same `Idempotency-Key` and payload.

### Invariant: INV-BM-004 No external URL fetching
- **Category:** `security`
- **Verification:** `contract`

The bookmarks-api SHALL never initiate outbound network connections to user-supplied bookmark URLs.
