# Delta Proposal: add-tag-delete

## Summary

Allow clients to delete all bookmarks matching a specific tag in a single request without changing any existing bookmark endpoints.

## Compatibility

- **Level:** `additive`
- **Migration:** None required. Existing endpoints and schemas remain unchanged.

## Inbound Contract Diff

- Add `DELETE /v1/bookmarks?tag=<tag>` (`operationId: deleteBookmarksByTag`) to `protocol/openapi.yaml`, requiring query parameter `tag` (`minLength: 1`, `maxLength: 64`) and returning HTTP `200` with `{"deleted": <integer>}` or HTTP `400` `ProblemDetails`.

## Outbound Effects Diff

- None. Uses the already whitelisted `postgres://127.0.0.1:5432/bookmarks` outbound connection.

## ADDED Requirements

### Requirement: REQ-BM-008 Bulk delete bookmarks by tag

WHEN `DELETE /v1/bookmarks` is requested with a valid `tag` query parameter, the bookmarks-api SHALL delete all bookmarks containing that exact tag and return HTTP `200` with the deleted count.

#### Scenario: Delete matching bookmarks by tag
- **GIVEN** two bookmarks carry tag `"temp"` and one carries tag `"keep"`
- **WHEN** a client sends `DELETE /v1/bookmarks?tag=temp`
- **THEN** the response status is `200` with body `{"deleted":2}` and the `"keep"` bookmark remains retrievable

#### Scenario: Reject bulk delete without tag parameter
- **GIVEN** one or more bookmarks exist
- **WHEN** a client sends `DELETE /v1/bookmarks` without a `tag` query parameter
- **THEN** the response status is `400` with `application/problem+json` and zero bookmarks are deleted
