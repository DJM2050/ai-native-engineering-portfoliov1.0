from __future__ import annotations

import json
import tempfile
from pathlib import Path

from .attestation import create_attestation, generate_keypair_pem, public_key_id, verify_attestation


def demo() -> dict:
    with tempfile.TemporaryDirectory(prefix="attestation-demo-") as directory:
        subject = Path(directory) / "candidate.txt"
        subject.write_text("synthetic candidate artifact\n", encoding="utf-8")
        private_pem, public_pem = generate_keypair_pem()
        envelope = create_attestation(
            subject,
            subject_name="synthetic-candidate.txt",
            test_results=[{"suite": "unit", "status": "passed", "count": 12}],
            policy_checks=[{"policy": "secret-scan", "status": "passed"}],
            materials=[{"name": "synthetic-fixture", "sha256": "0" * 64}],
            private_key_pem=private_pem,
            created_at="2026-12-19T00:00:00+00:00",
        )
        result = verify_attestation(
            envelope,
            trusted_keys={public_key_id(public_pem): public_pem},
            subject_path=subject,
        )
        return {"verification": result, "attestation": envelope, "private_key_persisted": False}


def main() -> None:
    print(json.dumps(demo(), indent=2))


if __name__ == "__main__":
    main()
