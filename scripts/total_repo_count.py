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
# Get all projects 
# ===============================

def get_all_projects():
    projects = []
    seen_ids = set()
    page = 1

    while True:
        response = session.get(
            f"{BASE_URL}/api/v4/projects",
            params={"per_page": 100, "page": page},
            headers={"Host": HOST_HEADER} if HOST_HEADER else None,
            verify=VERIFY_TLS
        )

        response.raise_for_status()
        data = response.json()

        if not data:
            break

        for project in data:
            if project["id"] not in seen_ids:
                projects.append(project)
                seen_ids.add(project["id"])

        next_page = response.headers.get("X-Next-Page")
        if not next_page:
            break

        page = int(next_page)

    return projects


# ===============================
# MAIN
# ===============================

if __name__ == "__main__":
    print("Fetching projects...\n")

    projects = get_all_projects()

    print("===== ALL REPOSITORIES =====\n")

    for p in projects:
        print(p["path_with_namespace"])

    print("\n======== SUMMARY ========")
    print(f"Total Unique Repositories: {len(projects)}")