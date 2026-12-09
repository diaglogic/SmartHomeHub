import base64
import json
import os
import time
import requests
import streamlit as st


def _get_gh_config() -> tuple[str, str, str] | None:
    try:
        if "github_storage" in st.secrets:
            cfg = st.secrets["github_storage"]
            token = str(cfg.get("token", "")).strip()
            repo = str(cfg.get("repo", "")).strip()
            branch = str(cfg.get("branch", "app-data")).strip() or "app-data"
            if token and repo and "YOUR_GITHUB_USERNAME" not in repo:
                return token, repo, branch
    except Exception:
        pass
    return None


def _ensure_branch(token: str, repo: str, branch: str, headers: dict) -> tuple[bool, str]:
    branch_url = f"https://api.github.com/repos/{repo}/git/ref/heads/{branch}"
    resp = requests.get(branch_url, headers=headers, timeout=10)
    if resp.status_code == 200:
        return True, ""

    repo_resp = requests.get(f"https://api.github.com/repos/{repo}", headers=headers, timeout=10)
    if repo_resp.status_code != 200:
        return False, f"GitHub repo lookup failed ({repo_resp.status_code}): check repo name & token."

    default_branch = repo_resp.json().get("default_branch", "main")
    ref_resp = requests.get(
        f"https://api.github.com/repos/{repo}/git/ref/heads/{default_branch}",
        headers=headers,
        timeout=10,
    )
    if ref_resp.status_code != 200:
        return False, f"Could not read branch '{default_branch}' ({ref_resp.status_code})."

    sha = ref_resp.json()["object"]["sha"]
    create_resp = requests.post(
        f"https://api.github.com/repos/{repo}/git/refs",
        headers=headers,
        json={"ref": f"refs/heads/{branch}", "sha": sha},
        timeout=10,
    )
    if create_resp.status_code in (200, 201, 422):
        return True, ""
    return False, f"Could not create '{branch}' branch ({create_resp.status_code}): {create_resp.text}"


def load_json_state(rel_path: str) -> dict | None:
    gh = _get_gh_config()
    if gh:
        token, repo, branch = gh
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        }
        url = f"https://api.github.com/repos/{repo}/contents/{rel_path}"
        try:
            resp = requests.get(url, headers=headers, params={"ref": branch}, timeout=10)
            if resp.status_code == 200:
                payload = resp.json()
                raw_b64 = payload.get("content", "")
                st.session_state[f"_gh_sha_{rel_path}"] = payload.get("sha")
                decoded = base64.b64decode(raw_b64).decode("utf-8")
                data = json.loads(decoded)
                if isinstance(data, dict):
                    os.makedirs(os.path.dirname(rel_path), exist_ok=True)
                    with open(rel_path, "w", encoding="utf-8") as f:
                        json.dump(data, f, indent=2)
                    return data
            elif resp.status_code != 404:
                st.warning(f"GitHub load error for {rel_path}: HTTP {resp.status_code}")
        except Exception as exc:
            st.warning(f"GitHub sync connection warning: {exc}")

    if os.path.exists(rel_path):
        try:
            with open(rel_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                return data
        except (json.JSONDecodeError, OSError):
            pass
    return None


def save_json_state(rel_path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(rel_path), exist_ok=True)
    serialized = json.dumps(data, indent=2)
    with open(rel_path, "w", encoding="utf-8") as f:
        f.write(serialized)

    gh = _get_gh_config()
    if not gh:
        st.warning("Cloud sync inactive: check [github_storage] in Streamlit Secrets.")
        return

    token, repo, branch = gh
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }
    ok, err_msg = _ensure_branch(token, repo, branch, headers)
    if not ok:
        st.error(err_msg)
        return

    url = f"https://api.github.com/repos/{repo}/contents/{rel_path}"
    sha = st.session_state.get(f"_gh_sha_{rel_path}")
    if not sha:
        get_resp = requests.get(url, headers=headers, params={"ref": branch}, timeout=10)
        if get_resp.status_code == 200:
            sha = get_resp.json().get("sha")

    body = {
        "message": f"Update {rel_path}",
        "content": base64.b64encode(serialized.encode("utf-8")).decode("utf-8"),
        "branch": branch,
    }
    if sha:
        body["sha"] = sha

    put_resp = requests.put(url, headers=headers, json=body, timeout=10)
    if put_resp.status_code in (200, 201):
        new_sha = put_resp.json().get("content", {}).get("sha")
        if new_sha:
            st.session_state[f"_gh_sha_{rel_path}"] = new_sha
        st.session_state[f"_gh_last_sync_{rel_path}"] = time.time()
    elif put_resp.status_code in (409, 422):
        refresh = requests.get(url, headers=headers, params={"ref": branch}, timeout=10)
        if refresh.status_code == 200:
            body["sha"] = refresh.json().get("sha")
            retry = requests.put(url, headers=headers, json=body, timeout=10)
            if retry.status_code in (200, 201):
                st.session_state[f"_gh_sha_{rel_path}"] = retry.json().get("content", {}).get("sha")
                st.session_state[f"_gh_last_sync_{rel_path}"] = time.time()
                return
        st.error(f"GitHub conflict saving {rel_path} ({put_resp.status_code}): {put_resp.text}")
    else:
        st.error(f"GitHub save failed for {rel_path} (HTTP {put_resp.status_code}): {put_resp.text}")
