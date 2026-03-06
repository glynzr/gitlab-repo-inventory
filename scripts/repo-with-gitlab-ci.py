import requests
from requests.adapters import HTTPAdapter
import ssl
import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL")
TOKEN = os.getenv("TOKEN")
HOST_HEADER = os.getenv("HOST_HEADER")
SNI_HOSTNAME = os.getenv("SNI_HOSTNAME")
VERIFY_TLS = True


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


session = requests.Session()
session.headers.update({"PRIVATE-TOKEN": TOKEN})

if SNI_HOSTNAME:
    session.mount(BASE_URL, SNIAdapter(ssl_hostname=SNI_HOSTNAME))


# ===============================
# Check if file exists
# ===============================

def file_exists(project_id, filepath, ref="main"):
    response = session.get(
        f"{BASE_URL}/api/v4/projects/{project_id}/repository/files/{filepath}",
        params={"ref": ref},
        headers={"Host": HOST_HEADER} if HOST_HEADER else None,
        verify=VERIFY_TLS
    )
    return response.status_code == 200


# ===============================
# Get all projects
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
# MAIN
# ===============================
if __name__ == "__main__":
    print("Fetching projects...\n")

    projects = get_all_projects()

    gitlab_ci_repos = []

    for p in projects:
        project_id = p["id"]
        default_branch = p.get("default_branch") or "main"

        if file_exists(project_id, ".gitlab-ci.yml", default_branch):
            gitlab_ci_repos.append(p["path_with_namespace"])

    print("======== GitLab CI Enabled Repositories ========")
    for repo in gitlab_ci_repos:
        print(repo)