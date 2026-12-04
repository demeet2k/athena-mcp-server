import json
import unittest

from athena_mcp.deployment import validate_image_ref
from deploy.canary_observer import build_parser, compile_witness, run
from deploy.source_canary import (digest, verify_artifact, _platform_descriptor,
                                  REGISTRY_MANIFEST_ACCEPT, IMAGE_MEDIA_TYPES, INDEX_MEDIA_TYPES)


class SourceCanaryTests(unittest.TestCase):
    def fixture(self):
        source = "b" * 40
        config = {"config": {"User": "65532:65532", "Labels": {
            "org.opencontainers.image.revision": source}}}
        config_raw = json.dumps(config).encode()
        manifest_raw = json.dumps({"schemaVersion": 2, "layers": [], "config": {
            "digest": digest(config_raw)}}).encode()
        image = "127.0.0.1:15000/athena-candidate@" + digest(manifest_raw)
        return dict(image_ref=image, source_head=source, manifest_raw=manifest_raw,
                    config_raw=config_raw, image_inspect={"Id": digest(config_raw),
                    "RepoDigests": [image], "Config": config["config"]},
                    expected_files={"server.py": "a" * 64},
                    installed_files={"server.py": "a" * 64})

    def test_manifest_config_and_python_bind_independently(self):
        values = self.fixture()
        result = verify_artifact(**values)
        self.assertNotEqual(result["manifest_digest"], result["config_digest"])
        self.assertEqual(result["python_file_count"], 1)
        self.assertFalse(result["publication_performed"])

    def test_config_digest_cannot_masquerade_as_manifest(self):
        values = self.fixture()
        values["image_ref"] = "127.0.0.1:15000/athena-candidate@" + digest(values["config_raw"])
        with self.assertRaisesRegex(ValueError, "manifest bytes"):
            verify_artifact(**values)

    def test_matching_label_does_not_excuse_different_code(self):
        for changed in ({"server.py": "f" * 64}, {}, {"server.py": "a" * 64, "extra.py": "e" * 64}):
            with self.subTest(changed=changed):
                values = self.fixture()
                values["installed_files"] = changed
                with self.assertRaisesRegex(ValueError, "installed Python"):
                    verify_artifact(**values)

    def test_other_image_or_missing_repo_digest_fails(self):
        for key, value in (("Id", "sha256:" + "f" * 64), ("RepoDigests", [])):
            with self.subTest(key=key):
                values = self.fixture()
                values["image_inspect"][key] = value
                with self.assertRaises(ValueError):
                    verify_artifact(**values)

    def test_source_label_and_config_bytes_cannot_be_substituted(self):
        values = self.fixture()
        values["source_head"] = "c" * 40
        with self.assertRaisesRegex(ValueError, "revision label"):
            verify_artifact(**values)
        values = self.fixture()
        values["config_raw"] += b" "
        with self.assertRaisesRegex(ValueError, "config bytes"):
            verify_artifact(**values)

    def test_registry_ports_are_validated_without_resolving(self):
        for port in (1, 15000, 65535):
            image = f"127.0.0.1:{port}/athena@sha256:" + "a" * 64
            self.assertEqual(validate_image_ref(image)["image_ref"], image)
        for host in ("127.0.0.1:0", "127.0.0.1:65536", "127.0.0.1:abc", "https://host:5000"):
            with self.assertRaises(ValueError):
                validate_image_ref(host + "/athena@sha256:" + "a" * 64)

    def test_candidate_witness_has_no_release_claims(self):
        witness = compile_witness(image_ref=self.fixture()["image_ref"], source_head="b" * 40,
            release_tag=None, release_run_id=None, oci_run_id=None, workflow_run_id="123",
            workflow_head="b" * 40, control_catalog={}, canary_catalog={},
            state_witness={"matched": True}, baseline_metrics={}, canary_metrics={},
            assessment={"version": "ATHENA.CANARY.ASSESSMENT.2", "decision": "HOLD"},
            observation_window_seconds=63, source_candidate=True)
        self.assertEqual(witness["subject_kind"], "UNPUBLISHED_SOURCE_CANDIDATE")
        self.assertIsNone(witness["release_tag"])
        self.assertIsNone(witness["release_run_id"])
        self.assertIsNone(witness["oci_run_id"])
        self.assertFalse(witness["publication_performed"])
        self.assertFalse(any(witness["authority"].values()))

    def test_mixed_or_missing_release_coordinates_fail_before_contact(self):
        base = ["--image-ref", self.fixture()["image_ref"], "--source-head", "b" * 40,
                "--workflow-run-id", "123", "--workflow-head", "b" * 40]
        for extra in ([], ["--source-candidate", "--release-tag", "v3.3.0"]):
            with self.assertRaisesRegex(ValueError, "release"):
                run(build_parser().parse_args(base + extra))


    def test_oci_single_platform_manifest_is_supported_without_index_assumptions(self):
        values = self.fixture()
        document = json.loads(values["manifest_raw"])
        document["mediaType"] = IMAGE_MEDIA_TYPES[0]
        values["manifest_raw"] = json.dumps(document).encode()
        values["image_ref"] = "127.0.0.1:15000/athena-candidate@" + digest(values["manifest_raw"])
        values["image_inspect"]["RepoDigests"] = [values["image_ref"]]
        result = verify_artifact(**values)
        self.assertEqual(result["registry_manifest_kind"], "SINGLE_PLATFORM")
        self.assertEqual(result["platform_manifest_digest"], result["manifest_digest"])

    def test_buildkit_oci_index_binds_runnable_platform_and_ignores_attestation(self):
        values = self.fixture()
        leaf = json.loads(values["manifest_raw"])
        leaf["mediaType"] = IMAGE_MEDIA_TYPES[0]
        leaf_raw = json.dumps(leaf).encode()
        index = {
            "schemaVersion": 2, "mediaType": INDEX_MEDIA_TYPES[0],
            "manifests": [
                {"mediaType": IMAGE_MEDIA_TYPES[0], "digest": digest(leaf_raw),
                 "size": len(leaf_raw), "platform": {"os": "linux", "architecture": "amd64"}},
                {"mediaType": IMAGE_MEDIA_TYPES[0], "digest": "sha256:" + "e" * 64,
                 "size": 99, "platform": {"os": "unknown", "architecture": "unknown"},
                 "annotations": {"vnd.docker.reference.type": "attestation-manifest"}},
            ],
        }
        index_raw = json.dumps(index).encode()
        values.update(manifest_raw=index_raw, platform_manifest_raw=leaf_raw,
                      image_ref="127.0.0.1:15000/athena-candidate@" + digest(index_raw))
        values["image_inspect"]["RepoDigests"] = [values["image_ref"]]
        result = verify_artifact(**values)
        self.assertEqual(result["registry_manifest_kind"], "INDEX")
        self.assertEqual(result["manifest_digest"], digest(index_raw))
        self.assertEqual(result["platform_manifest_digest"], digest(leaf_raw))
        self.assertNotEqual(result["platform_manifest_digest"], result["manifest_digest"])
        self.assertFalse(result["publication_performed"])

    def test_registry_index_rejects_ambiguous_and_mismatched_platform_evidence(self):
        values = self.fixture()
        leaf_raw = values["manifest_raw"]
        descriptor = {"mediaType": IMAGE_MEDIA_TYPES[0], "digest": digest(leaf_raw),
                      "platform": {"os": "linux", "architecture": "amd64"}}
        for entries, expected in [
            ([], "exactly one"),
            ([descriptor, dict(descriptor)], "exactly one"),
            ([{**descriptor, "digest": "sha256:x"}], "invalid platform manifest digest"),
        ]:
            with self.subTest(entries=entries):
                index = {"schemaVersion": 2, "mediaType": INDEX_MEDIA_TYPES[0],
                         "manifests": entries}
                with self.assertRaisesRegex(ValueError, expected):
                    _platform_descriptor(index)
        index = {"schemaVersion": 2, "mediaType": INDEX_MEDIA_TYPES[0],
                 "manifests": [descriptor]}
        raw = json.dumps(index).encode()
        values.update(manifest_raw=raw, platform_manifest_raw=leaf_raw + b" ",
                      image_ref="127.0.0.1:15000/athena-candidate@" + digest(raw))
        values["image_inspect"]["RepoDigests"] = [values["image_ref"]]
        with self.assertRaisesRegex(ValueError, "platform manifest bytes"):
            verify_artifact(**values)
        values["platform_manifest_raw"] = None
        with self.assertRaisesRegex(ValueError, "requires exact platform"):
            verify_artifact(**values)

    def test_accept_header_covers_docker_and_oci_leaf_and_index(self):
        for media_type in (*IMAGE_MEDIA_TYPES, *INDEX_MEDIA_TYPES):
            self.assertIn(media_type, REGISTRY_MANIFEST_ACCEPT)


    def test_docker_store_id_can_be_a_verified_manifest_or_config_digest_only(self):
        values = self.fixture()
        original_config = digest(values["config_raw"])
        image_manifest = digest(values["manifest_raw"])
        for inspected_id, expected in ((original_config, "CONFIG"),
                                      (image_manifest, "ROOT_MANIFEST")):
            with self.subTest(inspected_id=inspected_id):
                values["image_inspect"]["Id"] = inspected_id
                result = verify_artifact(**values)
                self.assertEqual(result["docker_image_id_kind"], expected)
                self.assertIn(inspected_id, result["verified_registry_chain_ids"])
        values["image_inspect"]["Id"] = "sha256:" + "e" * 64
        with self.assertRaisesRegex(ValueError, "outside verified registry chain"):
            verify_artifact(**values)

    def test_docker_store_can_report_oci_leaf_id_when_root_is_index(self):
        values = self.fixture()
        leaf = json.loads(values["manifest_raw"])
        leaf["mediaType"] = IMAGE_MEDIA_TYPES[0]
        leaf_raw = json.dumps(leaf).encode()
        idx = {"schemaVersion": 2, "mediaType": INDEX_MEDIA_TYPES[0],
               "manifests": [{"mediaType": IMAGE_MEDIA_TYPES[0], "digest": digest(leaf_raw),
                              "platform": {"os": "linux", "architecture": "amd64"}}]}
        idx_raw = json.dumps(idx).encode()
        values.update(manifest_raw=idx_raw, platform_manifest_raw=leaf_raw,
                      image_ref="127.0.0.1:15000/athena-candidate@" + digest(idx_raw))
        values["image_inspect"]["RepoDigests"] = [values["image_ref"]]
        for inspected_id, kind in ((digest(leaf_raw), "PLATFORM_MANIFEST"),
                                   (digest(idx_raw), "ROOT_MANIFEST")):
            with self.subTest(inspected_id=inspected_id):
                values["image_inspect"]["Id"] = inspected_id
                self.assertEqual(verify_artifact(**values)["docker_image_id_kind"], kind)


if __name__ == "__main__":
    unittest.main()
