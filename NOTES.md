# Implementation Notes

## Issues Found and Fixed

### 1. `my_appdata_home()` returns `None` for API key auth

**Problem:** `LongTermMemoryStore._get_memory_file_path()` called `dial_client.my_appdata_home()` which returns `None` when the request is authenticated via API key (not JWT). This caused a `400 Bad Request` with `"Url has invalid bucket: files/None/__long-memories/data.json"`.

**Fix:** Added a fallback to `my_files_home()` when `my_appdata_home()` returns `None`:
```python
appdata_home = await dial_client.my_appdata_home()
if appdata_home is not None:
    return f"files/{appdata_home}/__long-memories/data.json"
files_home = await dial_client.my_files_home()
return f"{files_home}/__long-memories/data.json"
```

When called from the Chat UI (JWT auth), `my_appdata_home()` returns the per-user appdata path (e.g. `appdata/general-purpose-agent/`), which is the correct production path. The fallback is useful for direct API key testing.

---

### 2. `aidial_client` file upload API signature

**Problem:** The initial implementation used a non-existent `content` / `content_type` parameter for `dial_client.files.upload()`.

**Fix:** The correct signature is:
```python
await dial_client.files.upload(url=file_path, file=bytes_content)
```

And for download, use `response.get_content()` (not `response.content`):
```python
response = await dial_client.files.download(path)
content = response.get_content().decode('utf-8')
```
