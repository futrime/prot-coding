"""Unit tests for `skills/protocol-coding/scripts/protocol_validate.py`."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "protocol-coding"
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import protocol_validate as pv  # noqa: E402


VALID_EFFECTS = """\
version: 1
unit: demo-unit

filesystem:
  read: ["./input/*.json"]
  write: []
  create: []
  delete: []
  tmpdir: false

network:
  outbound:
    - "https://api.example.com:443/v1/*"
  listen: []

env:
  read:
    - "LOG_LEVEL"
  write: []

subprocess:
  exec: []
  ipc: []

system:
  clock: false
  random: false
  hardware: []

observability:
  stdout: false
  stderr: true
  endpoints: []
"""

VALID_OPENAPI = """\
openapi: 3.1.0
info:
  title: Demo
  version: 1.0.0
paths: {}
"""

VALID_BEHAVIOR = """\
# Behavior Specification: demo-unit

## Purpose

Minimal demo unit for testing strict Protocol Coding validation.

## Out of Scope

- `OOS-001`: Remote configuration hot-reloading.

## Requirements

### Requirement: REQ-DEMO-001 Echo valid payload

WHEN a valid request arrives, the demo-unit SHALL return HTTP `200` with the normalized payload.

#### Scenario: Normal echo
- **GIVEN** demo-unit is running
- **WHEN** a client sends a valid JSON request
- **THEN** HTTP `200` is returned with the normalized payload

### Requirement: REQ-DEMO-002 Reject empty input

IF the request body is empty, THEN the demo-unit SHALL return HTTP `400` without mutating state.

#### Scenario: Empty body rejected
- **WHEN** a client sends an empty body
- **THEN** HTTP `400` is returned

## Invariants

### Invariant: INV-DEMO-001 Deterministic normalization
- **Category:** `determinism`
- **Verification:** `pbt`

The demo-unit SHALL return identical output bytes for identical inputs across repeated invocations.
"""


def make_valid_protocol_dir(base: Path) -> Path:
    protocol_dir = base / "protocol"
    protocol_dir.mkdir(parents=True, exist_ok=True)
    (protocol_dir / "openapi.yaml").write_text(VALID_OPENAPI, encoding="utf-8")
    (protocol_dir / "effects.yaml").write_text(VALID_EFFECTS, encoding="utf-8")
    (protocol_dir / "behavior.md").write_text(VALID_BEHAVIOR, encoding="utf-8")
    return protocol_dir


class TestProtocolValidateExamples(unittest.TestCase):
    def test_cli_example_passes_strict(self) -> None:
        report = pv.validate_protocol_dir(REPO_ROOT / "examples/cli-tool/protocol")
        self.assertTrue(report.passed(strict_warnings=True), pv.format_human_report(report, True))
        self.assertEqual(len(report.requirements), 7)
        self.assertEqual(len(report.invariants), 3)
        self.assertEqual(len(report.out_of_scope), 3)

    def test_http_api_example_and_active_delta_pass_strict(self) -> None:
        report = pv.validate_protocol_dir(REPO_ROOT / "examples/http-api/protocol")
        self.assertTrue(report.passed(strict_warnings=True), pv.format_human_report(report, True))
        self.assertEqual(len(report.requirements), 7)
        self.assertEqual(len(report.invariants), 4)

    def test_fallback_yaml_parser_matches_examples(self) -> None:
        for example in ("cli-tool", "http-api"):
            report = pv.validate_protocol_dir(
                REPO_ROOT / f"examples/{example}/protocol",
                force_fallback_yaml=True,
            )
            self.assertTrue(report.passed(strict_warnings=True), pv.format_human_report(report, True))


class TestEffectsValidation(unittest.TestCase):
    def test_missing_surface_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protocol_dir = make_valid_protocol_dir(Path(tmp))
            bad = VALID_EFFECTS.replace("  tmpdir: false\n", "")
            (protocol_dir / "effects.yaml").write_text(bad, encoding="utf-8")
            report = pv.validate_protocol_dir(protocol_dir, force_fallback_yaml=True)
            codes = {i.code for i in report.errors}
            self.assertIn("EFFECTS_MISSING_KEY", codes)

    def test_unknown_key_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protocol_dir = make_valid_protocol_dir(Path(tmp))
            bad = VALID_EFFECTS + "\nextra_surface: true\n"
            (protocol_dir / "effects.yaml").write_text(bad, encoding="utf-8")
            report = pv.validate_protocol_dir(protocol_dir)
            codes = {i.code for i in report.errors}
            self.assertIn("EFFECTS_UNKNOWN_KEY", codes)

    def test_invalid_env_and_endpoint_and_version_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protocol_dir = make_valid_protocol_dir(Path(tmp))
            bad = (
                VALID_EFFECTS.replace("version: 1", "version: true")
                .replace('"LOG_LEVEL"', '"lowercase_env"')
                .replace('"https://api.example.com:443/v1/*"', '"api.example.com:443"')
            )
            (protocol_dir / "effects.yaml").write_text(bad, encoding="utf-8")
            report = pv.validate_protocol_dir(protocol_dir, force_fallback_yaml=True)
            codes = {i.code for i in report.errors}
            self.assertIn("EFFECTS_INVALID_VERSION", codes)
            self.assertIn("EFFECTS_INVALID_ENV", codes)
            self.assertIn("EFFECTS_INVALID_ENDPOINT", codes)

    def test_duplicate_list_entry_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protocol_dir = make_valid_protocol_dir(Path(tmp))
            bad = VALID_EFFECTS.replace('    - "LOG_LEVEL"', '    - "LOG_LEVEL"\n    - "LOG_LEVEL"')
            (protocol_dir / "effects.yaml").write_text(bad, encoding="utf-8")
            report = pv.validate_protocol_dir(protocol_dir)
            codes = {i.code for i in report.errors}
            self.assertIn("EFFECTS_DUPLICATE_ENTRY", codes)


class TestBehaviorValidation(unittest.TestCase):
    def test_non_ears_and_vague_term_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protocol_dir = make_valid_protocol_dir(Path(tmp))
            bad = VALID_BEHAVIOR.replace(
                "WHEN a valid request arrives, the demo-unit SHALL return HTTP `200` with the normalized payload.",
                "Handle incoming requests gracefully and return something.",
            )
            (protocol_dir / "behavior.md").write_text(bad, encoding="utf-8")
            report = pv.validate_protocol_dir(protocol_dir)
            codes = {i.code for i in report.errors}
            self.assertIn("BEHAVIOR_REQ_EARS", codes)
            self.assertIn("BEHAVIOR_VAGUE_TERM", codes)

    def test_if_without_then_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protocol_dir = make_valid_protocol_dir(Path(tmp))
            bad = VALID_BEHAVIOR.replace(
                "IF the request body is empty, THEN the demo-unit SHALL return HTTP `400` without mutating state.",
                "IF the request body is empty, the demo-unit SHALL return HTTP `400`.",
            )
            (protocol_dir / "behavior.md").write_text(bad, encoding="utf-8")
            report = pv.validate_protocol_dir(protocol_dir)
            codes = {i.code for i in report.errors}
            self.assertIn("BEHAVIOR_REQ_EARS", codes)

    def test_missing_scenario_and_wrong_heading_level_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protocol_dir = make_valid_protocol_dir(Path(tmp))
            bad = VALID_BEHAVIOR.replace("#### Scenario: Normal echo", "##### Scenario: Normal echo")
            (protocol_dir / "behavior.md").write_text(bad, encoding="utf-8")
            report = pv.validate_protocol_dir(protocol_dir)
            codes = {i.code for i in report.errors}
            self.assertIn("BEHAVIOR_SCENARIO_LEVEL", codes)
            self.assertIn("BEHAVIOR_NO_SCENARIO", codes)

    def test_inbound_missing_and_incomplete_man_page_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protocol_dir = make_valid_protocol_dir(Path(tmp))
            (protocol_dir / "openapi.yaml").unlink()
            report = pv.validate_protocol_dir(protocol_dir)
            self.assertIn("INBOUND_MISSING", {i.code for i in report.errors})

            (protocol_dir / "demo.1.scd").write_text("demo(1)\n\n# NAME\n\ndemo - test\n", encoding="utf-8")
            report2 = pv.validate_protocol_dir(protocol_dir)
            self.assertIn("INBOUND_MAN_SECTIONS", {i.code for i in report2.errors})

    def test_effects_json_schema_is_valid_json(self) -> None:
        schema = json.loads((SKILL_DIR / "schemas/effects.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["version"]["const"], 1)
        self.assertFalse(schema["additionalProperties"])

    def test_scenario_missing_then_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protocol_dir = make_valid_protocol_dir(Path(tmp))
            bad = VALID_BEHAVIOR.replace("- **THEN** HTTP `400` is returned", "- **AND** something happens")
            (protocol_dir / "behavior.md").write_text(bad, encoding="utf-8")
            report = pv.validate_protocol_dir(protocol_dir)
            codes = {i.code for i in report.errors}
            self.assertIn("BEHAVIOR_SCENARIO_NO_THEN", codes)

    def test_invalid_invariant_metadata_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protocol_dir = make_valid_protocol_dir(Path(tmp))
            bad = VALID_BEHAVIOR.replace("`determinism`", "`speed`").replace("`pbt`", "`manual`")
            (protocol_dir / "behavior.md").write_text(bad, encoding="utf-8")
            report = pv.validate_protocol_dir(protocol_dir)
            codes = {i.code for i in report.errors}
            self.assertIn("BEHAVIOR_INV_CATEGORY", codes)
            self.assertIn("BEHAVIOR_INV_VERIFICATION", codes)


class TestDeltaValidation(unittest.TestCase):
    def test_breaking_without_migration_and_existing_added_id_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protocol_dir = make_valid_protocol_dir(Path(tmp))
            delta_dir = protocol_dir / "changes" / "bad-change"
            delta_dir.mkdir(parents=True)
            (delta_dir / "delta.md").write_text(
                """\
# Delta Proposal: bad-change

## Compatibility

- **Level:** `breaking`
- **Migration:** None

## ADDED Requirements

### Requirement: REQ-DEMO-001 Duplicate ID

WHEN triggered, the demo-unit SHALL respond.

#### Scenario: Basic
- **WHEN** triggered
- **THEN** responds

## MODIFIED Requirements

### Requirement: REQ-DEMO-999 Missing Base

WHEN triggered, the demo-unit SHALL respond.

#### Scenario: Basic
- **WHEN** triggered
- **THEN** responds

## REMOVED Requirements

### Requirement: REQ-DEMO-002 Missing reason
""",
                encoding="utf-8",
            )
            report = pv.validate_protocol_dir(protocol_dir)
            codes = {i.code for i in report.errors}
            self.assertIn("DELTA_BREAKING_MIGRATION", codes)
            self.assertIn("DELTA_ADDED_EXISTS", codes)
            self.assertIn("DELTA_MODIFIED_MISSING", codes)
            self.assertIn("DELTA_REMOVED_NO_REASON", codes)


class TestTraceabilityAndCli(unittest.TestCase):
    def test_traceability_full_coverage_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            protocol_dir = make_valid_protocol_dir(base)
            tests_dir = base / "tests"
            tests_dir.mkdir()
            (tests_dir / "test_blackbox.py").write_text(
                "# Covers REQ-DEMO-001, REQ-DEMO-002, INV-DEMO-001\n",
                encoding="utf-8",
            )
            report = pv.validate_protocol_dir(protocol_dir, test_paths=[tests_dir])
            self.assertTrue(report.passed(strict_warnings=True), pv.format_human_report(report, True))
            assert report.traceability is not None
            self.assertEqual(report.traceability["coverage_percent"], 100.0)

    def test_traceability_uncovered_and_orphan_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            protocol_dir = make_valid_protocol_dir(base)
            tests_dir = base / "tests"
            tests_dir.mkdir()
            (tests_dir / "test_blackbox.py").write_text(
                "# Covers REQ-DEMO-001 and stale REQ-DEMO-999\n",
                encoding="utf-8",
            )
            report = pv.validate_protocol_dir(protocol_dir, test_paths=[tests_dir])
            codes = {i.code for i in report.errors}
            self.assertIn("TRACE_UNCOVERED", codes)
            self.assertIn("TRACE_ORPHAN_TAG", codes)
            assert report.traceability is not None
            self.assertEqual(report.traceability["uncovered"], ["INV-DEMO-001", "REQ-DEMO-002"])

    def test_cli_json_output(self) -> None:
        import io
        from contextlib import redirect_stdout

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = pv.main([str(REPO_ROOT / "examples/http-api/protocol"), "--json"])
        self.assertEqual(rc, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["status"], "pass")
        self.assertIn("protocol_dir", payload)
        self.assertEqual(payload["summary"]["requirements_count"], 7)


if __name__ == "__main__":
    unittest.main()
