import importlib.util
import json
import pathlib
import tempfile
import unittest

SCRIPT_PATH = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "cve-report.py"
SPEC = importlib.util.spec_from_file_location("cve_report", SCRIPT_PATH)
cve_report = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cve_report)


SAMPLE_SCAN = {
    "Metadata": {"OS": {"Family": "alpine", "Name": "3.19"}},
    "Results": [
        {
            "Target": "app (alpine 3.19)",
            "Type": "alpine",
            "Vulnerabilities": [
                {
                    "VulnerabilityID": "CVE-2026-0001",
                    "Severity": "CRITICAL",
                    "PkgName": "openssl",
                    "InstalledVersion": "3.1.0",
                    "FixedVersion": "3.1.5",
                    "Title": "Critical OpenSSL issue",
                    "PrimaryURL": "https://avd.aquasec.com/nvd/cve-2026-0001",
                },
                {
                    "VulnerabilityID": "CVE-2026-0002",
                    "Severity": "HIGH",
                    "PkgName": "curl",
                    "InstalledVersion": "8.5.0",
                    "FixedVersion": "",
                    "Title": "Unfixed curl issue",
                    "PrimaryURL": "https://avd.aquasec.com/nvd/cve-2026-0002",
                },
                {
                    "VulnerabilityID": "CVE-2026-0003",
                    "Severity": "LOW",
                    "PkgName": "zlib",
                    "InstalledVersion": "1.3.0",
                    "FixedVersion": "1.3.1",
                    "Title": "Low severity zlib issue",
                    "PrimaryURL": "",
                },
            ],
        }
    ],
}


class TestCveReport(unittest.TestCase):
    def test_filter_findings_by_min_severity(self):
        findings = cve_report.trim(SAMPLE_SCAN)
        high_and_up = cve_report.filter_findings(findings, min_severity="HIGH")
        self.assertEqual([f["id"] for f in high_and_up], ["CVE-2026-0001", "CVE-2026-0002"])

    def test_filter_findings_fixable_only(self):
        findings = cve_report.trim(SAMPLE_SCAN)
        fixable = cve_report.filter_findings(findings, fixable_only=True)
        self.assertEqual([f["id"] for f in fixable], ["CVE-2026-0001", "CVE-2026-0003"])

    def test_filter_findings_combined(self):
        findings = cve_report.trim(SAMPLE_SCAN)
        filtered = cve_report.filter_findings(findings, min_severity="HIGH", fixable_only=True)
        self.assertEqual([f["id"] for f in filtered], ["CVE-2026-0001"])

    def test_cell_handles_none_and_special_chars(self):
        self.assertEqual(cve_report.cell(None), "")
        self.assertEqual(cve_report.cell("a|b\nc"), "a\\|b c")

    def test_write_component_pads_short_meta(self):
        with tempfile.TemporaryDirectory() as tmp:
            reports = pathlib.Path(tmp)
            cve_report.write_component(reports, "demo-app", "api", ["my-image:latest"], SAMPLE_SCAN)
            data = json.loads((reports / "demo-app" / "reports" / "api" / "report.json").read_text())
            self.assertEqual(data["image"], "my-image:latest")
            self.assertEqual(data["digest"], "unknown")
            self.assertEqual(data["scanner"], "unknown")

    def test_render_indexes_includes_totals_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            reports = pathlib.Path(tmp)
            meta = ["img:1", "sha256:abc", "trivy 0.50"]
            cve_report.write_component(reports, "app-a", "web", meta, SAMPLE_SCAN)
            cve_report.write_component(reports, "app-b", "worker", meta, SAMPLE_SCAN)
            for report_json in reports.glob("*/reports/*/report.json"):
                cve_report.render_component(report_json, min_severity="HIGH")
            cve_report.render_indexes(reports, min_severity="HIGH")

            # Cached report.json files keep all unfiltered findings intact
            cached = json.loads((reports / "app-a" / "reports" / "web" / "report.json").read_text())
            self.assertEqual(len(cached["vulnerabilities"]), 3)

            # Rendered report.md, cve-summary.md, and cve-index.md apply the active filter
            report_md = (reports / "app-a" / "reports" / "web" / "report.md").read_text()
            self.assertIn("CVE-2026-0001", report_md)
            self.assertNotIn("CVE-2026-0003", report_md)

            summary = (reports / "cve-summary.md").read_text()
            self.assertIn(
                "| **Total** | **2 components** | **2** | **2** | **0** | **0** | **2** | | |",
                summary,
            )

            index = (reports / "cve-index.md").read_text()
            self.assertIn("CVE-2026-0001", index)
            self.assertNotIn("CVE-2026-0003", index)

            # Subsequent unfiltered render still sees all findings from cached report.json
            cve_report.render_indexes(reports)
            unfiltered_summary = (reports / "cve-summary.md").read_text()
            self.assertIn(
                "| **Total** | **2 components** | **2** | **2** | **0** | **2** | **4** | | |",
                unfiltered_summary,
            )


if __name__ == "__main__":
    unittest.main()
