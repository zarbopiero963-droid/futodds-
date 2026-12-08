"""Build separate narrow Drive transports for a prospective archive service.

This is transport plumbing, not production admission. No permission changes,
catalog creation, lease acquisition or worker startup are performed here.
"""
from contextlib import ExitStack, contextmanager
from pathlib import Path

from .drive_v3 import DriveV3Reads
from .drive_v3_oauth import GoogleOAuth
from .drive_v3_upload import DriveV3Uploads
from .narrow_grant_probe import DRIVE_FILE, DRIVE_READ
from .state import require
from .transport import identifier


class _SplitArchiveUploads(DriveV3Uploads):
    def __init__(self, writer, *, reader, originals, destination, transport=None):
        require(originals != destination and {originals, destination} <= reader.allowed,
                "ARCHIVE_DRIVE_READ_BINDING")
        super().__init__(writer, folders=[originals], write_folder=destination, transport=transport)
        self.allowed = frozenset({destination})
        self._reader = reader

    def download(self, file_id, destination, maximum):
        # Even the newly uploaded bytes are verified via the independent read grant.
        return self._reader.download(file_id, destination, maximum)

    def find_drive(self, name, folder):
        # Upload confirmation must check duplicates as seen by the write grant.
        # Historical lookups use only the independent, folder-bound read grant.
        return (super().find_drive(name, folder) if folder == self.folder
                else self._reader.find_drive(name, folder))

    def list_originals(self, folder):
        return self._reader.list_originals(folder)


@contextmanager
def archive_drive_split(*, read_grant, write_grant, originals_folder, legacy_folder, destination,
                        transport=None, token_transport=None):
    """Yield reader, uploader and scoped writer for explicitly pinned records.

    Credentials remain caller-supplied. Scope is proved when the renewable
    token is first acquired; no ambient token, fallback or broad grant.
    """
    originals, prior, dest = map(identifier, (originals_folder, legacy_folder, destination))
    require(len({originals, prior, dest}) == 3, "ARCHIVE_DRIVE_FOLDER_ALIAS")
    r, w = Path(read_grant), Path(write_grant)
    require(r.is_file() and w.is_file() and not r.samefile(w), "ARCHIVE_DRIVE_GRANT_ALIAS")
    with ExitStack() as stack:
        reader_auth = GoogleOAuth(r, required_scopes={DRIVE_READ}, transport=token_transport)
        stack.callback(reader_auth.close)
        writer_auth = GoogleOAuth(w, required_scopes={DRIVE_FILE}, transport=token_transport)
        stack.callback(writer_auth.close)
        reader = DriveV3Reads(reader_auth, folders=[originals, prior, dest], transport=transport)
        stack.callback(reader.close)
        uploader = _SplitArchiveUploads(writer_auth, reader=reader, originals=originals,
                                        destination=dest, transport=transport)
        stack.callback(uploader.close)
        yield reader, uploader, writer_auth
