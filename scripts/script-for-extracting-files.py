import requests
from requests.adapters import HTTPAdapter
import ssl
import os
import base64
from dotenv import load_dotenv

# ===============================
# LOAD ENV VARIABLES
# ===============================

load_dotenv()

BASE_URL = os.getenv("BASE_URL")
TOKEN = os.getenv("TOKEN")
HOST_HEADER = os.getenv("HOST_HEADER")
SNI_HOSTNAME = os.getenv("SNI_HOSTNAME")
VERIFY_TLS = True

BASE_OUTPUT_DIR = "repos"

# ===============================
# TARGET FILES (TECH IDENTIFIERS)
# ===============================

# TARGET_FILES = [
#     ".gitlab-ci.yml",
#     "Jenkinsfile",
#     "package.json",
#     "pom.xml",
#     "build.gradle",
#     "build.gradle.kts",
#     "requirements.txt",
#     "pyproject.toml",
#     "go.mod",
#     "composer.json",
#     "Cargo.toml",
#     "Gemfile",
# ]

TARGET_FILES =[
    "Jenkinsfile",
    "Dockerfile",
    "docker-compose.yaml"
]

# ===============================
# SNI Adapter
# ===============================

class SNIAdapter(HTTPAdapter):
    def __init__(self, ssl_hostname, **kwargs):
        self.ssl_hostname = ssl_hostname
        super().__init__(**kwargs)

    def init_poolmanager(self, *args, **kwargs):
        context = ssl.create_default_context()
        kwargs["ssl_context"] = context
        kwargs["assert_hostname"] = self.ssl_hostname
        return super().init_poolmanager(*args, **kwargs)


# ===============================
# SESSION CONFIG
# ===============================

session = requests.Session()
session.headers.update({"PRIVATE-TOKEN": TOKEN})

if SNI_HOSTNAME:
    session.mount(BASE_URL, SNIAdapter(ssl_hostname=SNI_HOSTNAME))


# ===============================
# GET ALL PROJECTS
# ===============================

def get_all_projects():
    projects = []
    page = 1

    while True:
        response = session.get(
            f"{BASE_URL}/api/v4/projects",
            params={"per_page": 100, "page": page, "simple": True},
            headers={"Host": HOST_HEADER} if HOST_HEADER else None,
            verify=VERIFY_TLS
        )

        response.raise_for_status()
        data = response.json()

        if not data:
            break

        projects.extend(data)
        page += 1

    return projects


# ===============================
# DOWNLOAD FILE IF EXISTS
# ===============================

def download_file(project_id, filepath, ref, save_path):
    response = session.get(
        f"{BASE_URL}/api/v4/projects/{project_id}/repository/files/{filepath}",
        params={"ref": ref},
        headers={"Host": HOST_HEADER} if HOST_HEADER else None,
        verify=VERIFY_TLS
    )

    if response.status_code != 200:
        return False

    file_data = response.json()
    content = file_data.get("content")
    if not content:
        return False

    decoded = base64.b64decode(content)

    if not os.path.exists(save_path):
        with open(save_path, "wb") as f:
            f.write(decoded)
        print(f"   ├─ Downloaded: {filepath}")
    else:
        print(f"   ├─ Skipped (exists): {filepath}")

    return True


# ===============================
# PROCESS PROJECTS
# ===============================

def process_projects(projects):
    for p in projects:
        full_path = p.get("path_with_namespace")
        if not full_path:
            continue

        project_id = p["id"]
        default_branch = p.get("default_branch") or "main"

        local_path = os.path.join(BASE_OUTPUT_DIR, *full_path.split("/"))
        os.makedirs(local_path, exist_ok=True)

        print(f"\nProcessing: {full_path}")

        for file_name in TARGET_FILES:
            local_file_path = os.path.join(local_path, file_name)
            download_file(project_id, file_name, default_branch, local_file_path)


# ===============================
# MAIN
# ===============================

if __name__ == "__main__":
    print("\nFetching projects...\n")

    projects = get_all_projects()
    print(f"Total Projects Retrieved: {len(projects)}")

    os.makedirs(BASE_OUTPUT_DIR, exist_ok=True)

    process_projects(projects)

    print("\nTechnology inventory extraction complete.")