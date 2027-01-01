# RLT-HASSANA-001A — Owner archive procedure

Purpose: preregistration §3, 001A item 3, asks for original bytes kept read-only. Git holds the 001A records (commit `21f52ced50f79032d425e7d64923859a4ff45a72`). The dataset and manuscript live outside Git, so the owner needs a copy.

**Needs:** a full clone of this repository, Python 3.9+, git, about 750 MB free during sealing. Run on a machine you control.

```sh
git fetch origin rlt-hassana-001
T=rlt/RLT-HASSANA-001/001B/archive/owner_archive.py

python3 $T fetch  . ~/rlt-archive/rlt-hassana-001a     # download at pinned identifiers, verify
python3 $T seal   . ~/rlt-archive/rlt-hassana-001a     # verify again, write .tar and .tar.sha256
```

Expected last line of `fetch`: `51 of 51 files and the git bundle verify`.

**Store**

1. Encrypt: `age -R recipients.txt -o rlt-hassana-001a.tar.age rlt-hassana-001a.tar`
2. Record the SHA-256 of the `.tar` and the `.tar.age`.
3. Put the `.tar.age` and the digests on your external archive drive and in your versioned, locked object storage.
4. Keep the encryption key in neither place.

**Restore test, before relying on it.** From each location: compare the `.tar.age` digest, decrypt into a new folder, compare the `.tar` digest, unpack, then `python3 $T verify . UNPACKED/rlt-hassana-001a`. Record date, location and result.

**Notes**

- The tool never deletes or overwrites an archive file. A file with wrong bytes is reported, and the exit status is 1.
- `.tar` digests can differ between runs, since the git bundle depends on the git version. The individual files must match exactly.
- Read-only flags are stored in the tar. Some external-drive formats ignore them, so the digests are the protection.
- Licenses: dataset and source CC BY-NC 4.0, manuscript CC BY 4.0. This is a private copy; redistribution stays undecided.
- If a publisher page disappears, `fetch` cannot replace it. Make the copy soon.

**Status.** The tool was run once from live sources in the developer's temporary workspace: 51 of 51 files and the bundle verified, and one altered byte was caught. **The owner's archive has yet to be made.**
