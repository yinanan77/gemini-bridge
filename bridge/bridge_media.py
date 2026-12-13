"""Original media transport for Antigravity project resources (Python standard library)."""
import base64
import hashlib
import io
import json
import re
import time
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

PART = 8 * 1024 * 1024 - 512
LIMIT = 100 * 1024 * 1024
EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".heic", ".heif", ".mp4", ".mov", ".m4v", ".webm", ".avi", ".mkv"}

def describe(path):
    suffix = path.suffix.lower()
    if suffix not in EXT or not path.is_file() or not 0 < path.stat().st_size <= LIMIT:
        raise ValueError("Expected a readable image or video within the project resource limit")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return {"sha256": digest.hexdigest(), "bytes": path.stat().st_size, "extension": suffix}

def validate(items):
    if not isinstance(items, list) or not items:
        raise ValueError("Expected a nonempty attachment list")
    for item in items:
        if not isinstance(item, dict) or set(item) != {"sha256", "bytes", "extension"}:
            raise ValueError("Invalid attachment descriptor")
        if (not isinstance(item["sha256"], str) or not re.fullmatch("[0-9a-f]{64}", item["sha256"])
                or type(item["bytes"]) is not int or not 0 < item["bytes"] <= LIMIT
                or not isinstance(item["extension"], str) or item["extension"] not in EXT):
            raise ValueError("Invalid attachment hash, size or extension")
    count = sum((i["bytes"] + PART - 1) // PART for i in items)
    if count > 50 or sum(i["bytes"] for i in items) + count * 128 > LIMIT:
        raise ValueError("Attachments exceed project resource limits")
    return items

def archives(path, item):
    digest = hashlib.sha256()
    size = 0
    with tempfile.TemporaryFile() as snapshot:
        with path.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                size += len(chunk)
                if size > item["bytes"]:
                    raise ValueError("Attachment size changed before upload")
                digest.update(chunk)
                snapshot.write(chunk)
        if size != item["bytes"] or digest.hexdigest() != item["sha256"]:
            raise ValueError("Attachment changed before upload")
        snapshot.seek(0)
        for idx, chunk in enumerate(iter(lambda: snapshot.read(PART), b"")):
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
                archive.writestr(zipfile.ZipInfo("payload"), chunk)
            yield f"bridge-{item['sha256']}-{idx:03d}.zip", buffer.getvalue()


INSTRUCTIONS = """Read contract.attachments in order. For each descriptor read project resources under /home/antigravity/upload named bridge-<sha256>-000.zip onwards, in numeric order. Each ZIP has one entry named payload. Concatenate those exact bytes in a private temporary file with descriptor.extension. Compute the byte length and SHA-256 independently; stop on a missing part or mismatch. Inspect the reconstructed original, including video audio where relevant. Do not commit originals or derived media. In result.json put the ordered measured SHA-256 values in attachment_receipts. Report any inability to inspect separately."""

def upload(browser, tab_id, project_url, repository, items, sources):
    """Operate the project settings file input through the existing Minis browser."""
    from urllib.parse import parse_qs
    project = parse_qs(urlsplit(project_url).query).get("project", [])
    if len(project) != 1 or not project[0]:
        raise ValueError("Attachment uploads require an explicit project ID")
    prefix = """
    const project = PROJECT, repo = REPO;
    if (location.origin !== 'https://antigravity.google.com' ||
        new URL(location.href).searchParams.get('project') !== project)
        throw Error('Wrong attachment project');
    const all = (sel, root=document) => [...root.querySelectorAll(sel)];
    const dialog = all('[role=dialog]').find(d => all('a[href]',d).some(
        a => a.href === 'https://github.com/'+repo) &&
        all('h3',d).some(e=>e.textContent.trim()==='Resources'));
    const input = dialog && document.querySelector('[data-testid=upload-project-files-input]');
    const ready = name => dialog && all('button[aria-label="Remove resource"]',dialog)
        .some(b=>all('span', b.parentElement).some(s=>s.textContent.trim()===name));
    """.replace("PROJECT", json.dumps(project[0])).replace("REPO", json.dumps(repository))

    def evaluate(body):
        script = "return (()=>{" + prefix + "return JSON.stringify({value:(()=>{" + body + "})()});})()"
        result = browser.eval_js(tab_id, script).get("parsed")
        if not isinstance(result, dict) or "value" not in result:
            raise ValueError("Project file control did not acknowledge the action")
        return result["value"]

    def wait(body, description):
        deadline = time.monotonic() + 60
        while not evaluate(body):
            if time.monotonic() >= deadline:
                raise TimeoutError("Timed out waiting for " + description)
            time.sleep(0.5)

    if evaluate("return !!dialog"):
        evaluate("dialog.querySelector('button[aria-label=Close]').click(); return true;")
        wait("return !dialog", "previous settings to close")
    if not evaluate("return !!dialog"):
        wait("""const card=all('[data-testid=project-header-container]').find(
          e=>all('a[href]',e).some(a=>new URL(a.href).searchParams.get('project')===project));
          const b=card?.querySelector('button[aria-label="Project options"]');
          if (!b) return false; b.click(); return true;""", "project options")
        wait("""const b=all('[role=menuitem]').find(e=>e.textContent.trim()==='Project Settings');
          if (!b) return false; b.click(); return true;""", "project settings")
    wait("return !!dialog", "repository in project settings")
    def ensure_input():
        if not evaluate("return !!input"):
            evaluate("""const b=all('button',dialog).find(e=>e.textContent.trim()==='Add Resource');
                if (!b) throw Error('Missing Add Resource control'); b.click(); return true;""")
        wait("return !!input", "project upload input")

    for index, item in enumerate(items):
        parts = (item["bytes"] + PART - 1) // PART
        if not sources:
            for part in range(parts):
                name = f"bridge-{item['sha256']}-{part:03d}.zip"
                if not evaluate("return !!ready(" + json.dumps(name) + ")"):
                    raise ValueError("Original source required for missing project resource " + name)
            continue
        for name, data in archives(sources[index], item):
            quoted = json.dumps(name)
            if evaluate("return !!ready(" + quoted + ")"):
                continue
            ensure_input()
            evaluate("if (!input) throw Error('Missing upload input'); input.bridgeParts=[]; return true;")
            try:
                for offset in range(0, len(data), 48 * 1024):
                    encoded = base64.b64encode(data[offset:offset + 48 * 1024]).decode("ascii")
                    evaluate("if (!input?.bridgeParts) throw Error('Upload interrupted');"
                             "input.bridgeParts.push(Uint8Array.from(atob(" + json.dumps(encoded) +
                             "),c=>c.charCodeAt(0))); return true;")
                evaluate("const f=new File(input.bridgeParts," + quoted + ",{type:'application/zip'});"
                         "if(f.size!==" + str(len(data)) + ") throw Error('Incomplete file');"
                         "const dt=new DataTransfer(); dt.items.add(f); input.files=dt.files;"
                         "input.dispatchEvent(new Event('change',{bubbles:true})); return true;")
            finally:
                evaluate("if(input) delete input.bridgeParts; return true;")
            wait("return !!ready(" + quoted + ")", "completed project resource " + name)
    evaluate("""const b=dialog.querySelector('button[aria-label=Close]');
        if (!b) throw Error('Missing settings close control'); b.click(); return true;""")
    wait("return !dialog", "project composer")
