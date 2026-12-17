"""D06 : projection publique et limitée du registre pour ServiceIhm."""

import unittest
from unittest.mock import Mock

from masterihm.service_ihm import ServiceIhm
from masterkernel.system.system_registre import JobEntry, ServiceEntry, SubprocessEntry


class IhmProjectionTests(unittest.TestCase):
    def setUp(self):
        self.service = ServiceIhm(Mock(), Mock(), Mock(), "unused")

    def test_service_mode_and_job_links_are_visible(self):
        service = ServiceEntry("ihm", service_mode="MANUAL")
        job = JobEntry("pyreverse:123", "pyreverse.analyze")
        job.meta = {
            "job_id": "job-123", "module_id": "pyreverse",
            "request_context": {"origin": "system.ai", "actor_id": "secret"},
            "private": "secret",
        }
        job.result = {"artifacts": [{"name": "classes.svg", "format": "svg", "path": "/private/classes.svg"}]}
        process = SubprocessEntry("module.pyreverse")
        process.meta = {"job_id": "job-123", "module_id": "pyreverse"}
        snapshot = self.service._registry_snapshot({
            "service": service.to_dict(), "job": job.to_dict(), "process": process.to_dict(),
        })
        self.assertEqual(snapshot["service"]["service_mode"], "MANUAL")
        self.assertEqual(snapshot["job"]["job_id"], snapshot["process"]["job_id"])
        self.assertEqual(snapshot["job"]["request_origin"], "system.ai")
        self.assertEqual(snapshot["job"]["artifacts"], [{"name": "classes.svg", "format": "svg"}])
        self.assertNotIn("meta", snapshot["job"])
        self.assertNotIn("result", snapshot["job"])
        self.assertNotIn("secret", str(snapshot))
        self.assertNotIn("/private", str(snapshot))

    def test_invalid_artifacts_and_context_are_ignored(self):
        entry = {
            "type": "job", "meta": {"request_context": {"origin": []}},
            "result": {"artifacts": [
                {"name": "../x.svg", "format": "svg"},
                {"name": "C:\\x.svg", "format": "svg"},
                {"name": "ok.svg", "format": "svg"}, None,
            ]},
        }
        result = self.service._registry_snapshot({"job": entry, "invalid": None})
        self.assertEqual(result["job"]["artifacts"], [{"name": "ok.svg", "format": "svg"}])
        self.assertNotIn("request_origin", result["job"])
        self.assertNotIn("invalid", result)

    def test_missing_or_malformed_registry_is_safe(self):
        self.assertEqual(self.service._registry_snapshot(None), {})
        self.assertEqual(self.service._registry_snapshot({"job": {"meta": [], "result": []}}), {"job": {}})


if __name__ == "__main__":
    unittest.main()
