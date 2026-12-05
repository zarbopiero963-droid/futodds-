"""Recover a V2 archive on any Linux host with read access to Drive."""
import argparse
import os
from pathlib import Path

import httpx

from . import archive
from .state import BLOCK, Stop, atomic_file, fingerprint, guard, matches, read, require
from .transport import classified, identifier
from .worker import init_dir, restore


class DriveReader:
    def __init__(self, client, token):
        self.client = client
        self.token = token

    def describe(self, remote_id):
        response = self.client.get(f"https://www.googleapis.com/drive/v3/files/{identifier(remote_id)}",
                                   params={"fields": "id,size,sha256Checksum,trashed", "supportsAllDrives": "true"},
                                   headers={"Authorization": f"Bearer {self.token}"})
        if response.status_code != 200:
            raise classified(response.status_code, "DRIVE_METADATA")
        data = response.json()
        require(data.get("id") == remote_id and data.get("trashed") is False
                and data.get("sha256Checksum") and data.get("size"), "DRIVE_MANIFEST_METADATA_MISSING")
        return {"drive_id": remote_id, "sha256": data["sha256Checksum"], "size": int(data["size"])}

    def download(self, remote_id, destination, maximum):
        size = 0
        with self.client.stream("GET", f"https://www.googleapis.com/drive/v3/files/{identifier(remote_id)}",
                                params={"alt": "media", "supportsAllDrives": "true"},
                                headers={"Authorization": f"Bearer {self.token}"}) as response:
            if response.status_code != 200:
                raise classified(response.status_code, "DRIVE_MEDIA")
            with atomic_file(destination) as output:
                for block in response.iter_bytes(BLOCK):
                    size += len(block)
                    require(size <= maximum, "DRIVE_MEDIA_TOO_LARGE")
                    guard(destination.parent)
                    output.write(block)


def main():
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--reference", type=Path)
    source.add_argument("--manifest-id")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        token = os.environ.get("FUTODDS_DRIVE_ACCESS_TOKEN")
        require(token, "DRIVE_READ_TOKEN_MISSING")
        init_dir(args.output)
        path = args.output / "manifest.json"
        with httpx.Client(timeout=httpx.Timeout(90, connect=15), follow_redirects=False) as client:
            remote = DriveReader(client, token)
            reference = read(args.reference) if args.reference else remote.describe(args.manifest_id)
            archive.validate_entry(reference)
            remote.download(reference["drive_id"], path, reference["size"])
            require(matches(fingerprint(path), reference), "MANIFEST_HASH_MISMATCH")
            restore(remote, read(path), args.output, extract=True)
        print("RESTORE_VERIFIED")
        return 0
    except Exception as exc:
        print(exc.code if isinstance(exc, Stop) else type(exc).__name__)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
