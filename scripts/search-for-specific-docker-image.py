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

# ===============================
# SEARCH CONFIGURATION
# ===============================

# Change only this variable for different searches
SEARCH_KEYWORDS = ["openjdk:8"]
#SEARCH_KEYWORDS = ["openjdk:17"]

# ===============================
# GLOBAL RESULTS
# ===============================

matched_repos = []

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
# EXTRACT BASE IMAGE
# ===============================

def extract_base_image(dockerfile_content):

    for line in dockerfile_content.splitlines():

        line = line.strip()

        if line.startswith("FROM"):

            parts = line.split()

            if len(parts) >= 2:
                return parts[1]

    return None


# ===============================
# IMAGE MATCH CHECK
# ===============================

def image_matches_keywords(image):

    if not image:
        return False

    image = image.lower()

    for keyword in SEARCH_KEYWORDS:

        if keyword.lower() not in image:
            return False

    return True


# ===============================
# ANALYZE DOCKERFILE
# ===============================

def analyze_dockerfile(project_id, repo_path, ref):

    response = session.get(
        f"{BASE_URL}/api/v4/projects/{project_id}/repository/files/Dockerfile",
        params={"ref": ref},
        headers={"Host": HOST_HEADER} if HOST_HEADER else None,
        verify=VERIFY_TLS
    )

    if response.status_code != 200:
        return

    file_data = response.json()
    content = file_data.get("content")

    if not content:
        return

    decoded = base64.b64decode(content).decode("utf-8", errors="ignore")

    base_image = extract_base_image(decoded)

    if image_matches_keywords(base_image):
        matched_repos.append((repo_path, base_image))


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

        analyze_dockerfile(project_id, full_path, default_branch)


# ===============================
# MAIN
# ===============================

if __name__ == "__main__":

    print("\nFetching projects...\n")

    projects = get_all_projects()

    print(f"Total Projects Retrieved: {len(projects)}\n")

    process_projects(projects)

    print(f"\nRepositories matching keywords {SEARCH_KEYWORDS}:\n")

    for repo, image in matched_repos:
        print(f"{repo}  -->  {image}")

    print("\nTotal Matching Repositories:", len(matched_repos))