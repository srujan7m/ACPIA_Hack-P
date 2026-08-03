# Android Ingestor — Implementation Plan

## Overview

The Android Ingestor is a Python-based evidence extraction tool designed for child protection investigators. It connects to Android devices via ADB, collects 35+ categories of forensic data, hashes all artifacts with SHA-256, and packages everything into a signed `evidence.zip` + `manifest.json` bundle consumed by the AI Agent Platform.

**Target:** `android-ingestor/` directory (does not yet exist)

---

## Architecture

```
android-ingestor/
├── android_ingestor/
│   ├── __init__.py
│   ├── ingestor.py              # Main orchestrator (Module 8)
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── device_connector.py  # Module 1: ADB connection + device info
│   │   ├── root_detector.py     # Module 2: Root detection
│   │   └── data_extractor.py    # Module 3: All extraction logic
│   ├── core/
│   │   ├── __init__.py
│   │   ├── hasher.py            # Module 4: SHA-256 hashing
│   │   ├── manifest_builder.py  # Module 5: manifest.json generation
│   │   └── zip_packager.py      # Module 6: evidence.zip creation
│   ├── exiftool/
│   │   ├── __init__.py
│   │   └── bridge.py            # Module 7: ExifTool integration
│   ├── config.py                # Global config constants
│   └── exceptions.py            # Custom exception classes
├── tests/
│   ├── __init__.py
│   ├── test_device_connector.py
│   ├── test_root_detector.py
│   ├── test_data_extractor.py
│   ├── test_hasher.py
│   ├── test_manifest_builder.py
│   ├── test_zip_packager.py
│   └── test_ingestor.py
├── pyproject.toml
├── requirements.txt
├── Dockerfile
└── README.md
```

---

## Module Details

### Module 1: `device_connector.py`

**Purpose:** Establish and manage ADB connection to target device.

```python
class DeviceConnector:
    def __init__(self, serial: str | None = None):
        """
        serial: ADB device serial number. None = auto-detect single device.
        """

    def connect(self) -> DeviceInfo:
        """Connect to device, return DeviceInfo."""

    def disconnect(self) -> None:
        """Clean disconnect."""

    def run_command(self, cmd: str, timeout: int = 30) -> str:
        """Execute ADB shell command, return stdout."""

    def pull_file(self, remote: str, local: str) -> bool:
        """Pull single file from device. Returns True on success."""

    def pull_directory(self, remote_dir: str, local_dir: str) -> list[str]:
        """Pull entire directory, return list of pulled file paths."""
```

**`DeviceInfo` dataclass:**
- `serial: str`
- `model: str`
- `android_version: str`
- `sdk_level: int`
- `security_patch: str`
- `is_emulator: bool`
- `timestamp: str` (ISO 8601 collection start)

**Key behaviors:**
- Validate exactly one device connected (error if 0 or >1 without explicit serial)
- Cache `DeviceInfo` for manifest generation
- Timeout on hung ADB commands (default 30s)

---

### Module 2: `root_detector.py`

**Purpose:** Determine root access level to choose extraction strategy per category.

```python
class RootDetector:
    def __init__(self, connector: DeviceConnector):
        self._connector = connector

    def check_root(self) -> RootStatus:
        """
        Returns RootStatus with:
        - level: 'none' | 'root' | 'root_with_su' | 'magisk' | 'kingroot'
        - can_access_data_data: bool
        - accessible_packages: list[str]  # packages with /data/data/ access
        """
```

**Detection methods (run all, return first positive):**
1. `which su` — checks su binary
2. `su -c id` — verifies UID 0
3. `/system/app/Superuser.apk` existence
4. Magisk detection: `magisk --version`, `/data/adb/magisk`
5. KingRoot detection: KingRoot package presence
6. Fallback: `find /data/data/ -maxdepth 1 -readable` test

**Key behaviors:**
- Results cached after first check (single device session)
- If root unavailable, mark categories requiring root as `"status": "skipped_root_required"`
- Non-fatal: collection continues with reduced scope

---

### Module 3: `data_extractor.py`

**Purpose:** Extract all 35+ data categories using appropriate method per root status.

```python
class DataExtractor:
    def __init__(self, connector: DeviceConnector, root_status: RootStatus):
        self._connector = connector
        self._root_status = root_status

    def extract_all(self, output_dir: str) -> ExtractionResult:
        """Extract all categories, return ExtractionResult."""

    def extract_category(self, category: str, output_dir: str) -> CategoryResult:
        """Extract single category."""
```

**`ExtractionResult` dataclass:**
- `files: list[ExtractedFile]` — all extracted artifacts
- `errors: list[ExtractionError]` — non-fatal errors
- `skipped: list[SkippedCategory]` — categories skipped (with reason)
- `duration_seconds: float`

**`ExtractedFile` dataclass:**
- `path: str` — local file path
- `category: str` — data category
- `source: str` — original device path or command
- `method: str` — 'adb_pull' | 'content_provider' | 'dumpsys' | 'settings' | 'build_prop' | 'exiftool'
- `size: int` — bytes
- `timestamp_collected: str`

**Extraction strategy per category:**

| Category | Method | Root Required | Source |
|----------|--------|---------------|--------|
| Device Identity | `adb shell getprop` + `build.prop` | No | `/system/build.prop`, shell props |
| Call Logs | Content Provider | No | `content://call_log/calls` |
| SMS/MMS | Content Provider | No | `content://sms/`, `content://mms/` |
| Contacts | Content Provider | No | `content://contacts/` |
| Apps Installed | `pm list packages -f` | No | Package manager |
| App Permissions | `dumpsys package` | No | Package manager |
| Usage Stats | `dumpsys usagestats` | No | Usage stats |
| WiFi History | Content Provider + `dumpsys` | No | WiFi configs |
| Bluetooth History | Content Provider + `dumpsys` | No | BT bonded devices |
| Location (cache) | Content Provider | No | `content://location/` |
| Accounts | Content Provider | No | `content://com.android.accounts/` |
| Calendar | Content Provider | No | `content://com.android.calendar/` |
| Browser History | Content Provider / DB pull | Partial | Chrome/Firefox DBs |
| Notifications | Content Provider | No | `content://notification/` |
| Clipboard | ADB command | No | `dumpsys clipboard` |
| Voice Assistant | DB pull | Yes | `/data/data/` |
| Notes | DB pull | Yes | `/data/data/` |
| DCIM/Media | ADB pull | No | `/sdcard/DCIM/`, `/sdcard/Pictures/` |
| Downloads | ADB pull | No | `/sdcard/Download/` |
| Documents | ADB pull | No | `/sdcard/Documents/` |
| WhatsApp | DB pull + ADB pull | Partial | `/data/data/` + `/sdcard/WhatsApp/` |
| Telegram | DB pull + ADB pull | Partial | `/data/data/` + `/sdcard/Telegram/` |
| Signal | DB pull (encrypted DB) | Yes | `/data/data/` |
| System Settings | `settings list` | No | System settings |
| System Logs | `dumpsys` + logcat | No | System services |
| Financial Apps | DB pull | Yes | `/data/data/` |
| VPN Configs | Content Provider | No | VPN profiles |
| Email | DB pull | Yes | `/data/data/` |

**Key behaviors:**
- Content providers: `adb shell content query --uri <URI> --projection <columns>`
- ADB pull: `adb pull /sdcard/... <local>`
- Root DB pull: `su -c "cp /data/data/<pkg>/databases/... <tmpdir>"` then ADB pull
- For each extracted file: record full path, category, source, method, size, timestamp
- Non-fatal errors logged and appended to `errors` (collection continues)
- Skip categories where root required but unavailable; mark as `skipped`

---

### Module 4: `hasher.py`

**Purpose:** SHA-256 hash every collected artifact before and after any processing.

```python
class Hasher:
    @staticmethod
    def hash_file(filepath: str) -> str:
        """Return hex SHA-256 digest of file."""

    @staticmethod
    def hash_bytes(data: bytes) -> str:
        """Return hex SHA-256 digest of bytes."""

    @staticmethod
    def hash_directory(dirpath: str) -> dict[str, str]:
        """Hash all files in directory. Returns {relative_path: sha256}."""
```

**Key behaviors:**
- Read in 8KB chunks for memory efficiency on large files (DCIM videos, etc.)
- Hash immediately after extraction, before any processing
- Store hash in `ExtractedFile.sha256` field
- Verify hashes at packaging time (integrity check)

---

### Module 5: `manifest_builder.py`

**Purpose:** Generate `manifest.json` conforming to the output spec.

```python
class ManifestBuilder:
    def __init__(self, device_info: DeviceInfo, root_status: RootStatus):
        self._device_info = device_info
        self._root_status = root_status

    def build(self, extraction_result: ExtractionResult) -> dict:
        """Build complete manifest dict."""
```

**Manifest structure:**
```json
{
  "schema_version": "1.0",
  "case_id": "<user-provided or auto-generated>",
  "collector": {
    "tool": "android-ingestor",
    "version": "1.0.0",
    "started_at": "ISO8601",
    "completed_at": "ISO8601"
  },
  "device": {
    "serial": "...",
    "model": "...",
    "android_version": "...",
    "sdk_level": 34,
    "security_patch": "...",
    "is_emulator": false,
    "is_rooted": true,
    "root_method": "magisk"
  },
  "collection_summary": {
    "total_files": 1234,
    "total_size_bytes": 56789012,
    "categories_collected": 28,
    "categories_skipped": 7,
    "errors": 2,
    "duration_seconds": 342.5
  },
  "artifacts": [
    {
      "path": "call_logs/call_log.csv",
      "category": "call_logs",
      "source": "content://call_log/calls",
      "method": "content_provider",
      "size_bytes": 12345,
      "sha256": "a1b2c3...",
      "collected_at": "ISO8601"
    }
  ],
  "skipped_categories": [
    {
      "category": "financial_apps",
      "reason": "root_required",
      "status": "skipped_root_required"
    }
  ],
  "errors": [
    {
      "category": "whatsapp",
      "error": "database locked",
      "file": "whatsapp/msgstore.db"
    }
  ]
}
```

**Key behaviors:**
- Auto-generate `case_id` if not provided: `CASE-YYYYMMDD-HHMMSS`
- Include all extracted files in `artifacts` array
- Include skipped categories with reasons
- Include non-fatal errors

---

### Module 6: `zip_packager.py`

**Purpose:** Package all extracted files + manifest into `evidence.zip`.

```python
class ZipPackager:
    def __init__(self, output_dir: str, case_id: str):
        self._output_dir = output_dir
        self._case_id = case_id

    def package(self, manifest: dict, artifacts_dir: str) -> str:
        """
        Create evidence.zip, return path to zip.
        Structure inside zip:
          evidence.zip/
            manifest.json
            artifacts/
              call_logs/
              contacts/
              ...
        """
```

**Key behaviors:**
- `manifest.json` at zip root level (first file, no nested path)
- All artifacts under `artifacts/` prefix preserving category directory structure
- Zip with `ZIP_DEFLATED` for compression, level 6 (balanced)
- Verify final zip is valid by re-reading manifest + spot-checking 3 random artifacts
- Return absolute path to created zip

---

### Module 7: `bridge.py` (ExifTool)

**Purpose:** Wrap ExifTool for media metadata extraction.

```python
class ExifToolBridge:
    def __init__(self, exiftool_path: str = "exiftool"):
        self._path = exiftool_path
        self._available = self._check_availability()

    def is_available(self) -> bool:
        """Check if exiftool is installed."""

    def extract_metadata(self, filepath: str) -> dict:
        """Extract all metadata from a single file."""

    def batch_extract(self, filepaths: list[str]) -> dict[str, dict]:
        """Extract metadata from multiple files."""
```

**Key behaviors:**
- Non-fatal if ExifTool not installed — mark media files as `"exiftool_status": "unavailable"`
- Extract: GPS coordinates, timestamps, camera model, orientation, thumbnails
- Output stored alongside each media file as `<filename>.exif.json`
- Included in hash chain (hashed after extraction)

---

### Module 8: `ingestor.py` (Main Orchestrator)

**Purpose:** Coordinate entire collection pipeline.

```python
class Ingestor:
    def __init__(self, config: IngestorConfig):
        self._config = config

    def run(self) -> IngestionResult:
        """Execute full collection pipeline."""

class IngestorConfig:
    serial: str | None          # ADB device serial
    case_id: str | None         # Case ID for manifest
    output_dir: str             # Where to write evidence.zip
    categories: list[str] | None  # None = all; list = subset
    skip_root_check: bool       # Skip root detection
    exiftool_path: str          # Path to exiftool binary
    timeout: int                # ADB command timeout (seconds)
```

**Pipeline steps:**
1. Initialize `DeviceConnector`, call `connect()` → get `DeviceInfo`
2. Initialize `RootDetector`, call `check_root()` → get `RootStatus`
3. Initialize `DataExtractor`, call `extract_all()` → get `ExtractionResult`
4. For each `ExtractedFile`: call `Hasher.hash_file()` → populate `sha256`
5. Run `ExifToolBridge.batch_extract()` on media files
6. Initialize `ManifestBuilder`, call `build()` → get manifest dict
7. Initialize `ZipPackager`, call `package()` → get zip path
8. Verify zip integrity
9. Return `IngestionResult` with manifest, zip path, summary stats

**`IngestionResult` dataclass:**
- `manifest: dict`
- `zip_path: str`
- `total_files: int`
- `total_size_bytes: int`
- `duration_seconds: float`
- `errors: list[ExtractionError]`

---

## Error Handling Strategy

| Error Level | Behavior |
|-------------|----------|
| Fatal | Device not found, ADB not installed, no device serial when multiple connected |
| Non-fatal | Individual file pull fails, content provider unavailable, DB locked |
| Warning | Root required but unavailable, ExifTool not installed, empty category |

All non-fatal errors logged to `manifest.json.errors` and `manifest.json.skipped_categories`. Collection never halts on individual file failures.

---

## Dependencies

**Python packages:**
- `adb-shell` or subprocess wrapper around `adb` CLI
- `pydantic` — for manifest/dataclass validation
- `pytest` — testing

**System requirements:**
- ADB (Android Debug Bridge) installed and in PATH
- ExifTool (optional, for media metadata)
- Python 3.10+

---

## Testing Strategy

- **Unit tests:** Mock ADB responses, test each module in isolation
- **Integration tests:** Test module wiring (mock DeviceConnector → RootDetector → DataExtractor chain)
- **Manifest validation:** Assert generated manifest matches JSON schema
- **Hash verification:** Assert re-hashing packaged files matches manifest hashes
- **Zip integrity:** Assert zip can be opened, manifest.json present, artifacts accessible

---

## Implementation Order

| Phase | Module | Depends On | Estimated Effort |
|-------|--------|------------|------------------|
| 1 | `config.py`, `exceptions.py` | — | 0.5 day |
| 2 | `device_connector.py` | Phase 1 | 1 day |
| 3 | `root_detector.py` | Phase 2 | 0.5 day |
| 4 | `hasher.py` | Phase 1 | 0.5 day |
| 5 | `data_extractor.py` | Phases 2, 3 | 3 days |
| 6 | `manifest_builder.py` | Phase 4 | 1 day |
| 7 | `zip_packager.py` | Phase 4 | 1 day |
| 8 | `bridge.py` (ExifTool) | Phase 1 | 1 day |
| 9 | `ingestor.py` (orchestrator) | All above | 1 day |
| 10 | Tests | All above | 2 days |
| 11 | Dockerfile, README | All above | 0.5 day |

**Total estimated effort:** ~12 days

---

## Next Steps

1. **Validate this plan** — review for completeness against ANDROID_INGESTOR_DATA_COLLECTION.md
2. **Create directory structure** — scaffold `android-ingestor/` with all modules
3. **Implement Phase 1** — `config.py` + `exceptions.py`
4. **Implement Phase 2** — `device_connector.py`
5. **Iterate through phases** with tests at each step
