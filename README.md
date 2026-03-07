# GitLab Repository Inventory

This project collects **configuration files from GitLab** in order to analyze repository structures and prepare them for **security tool integrations (e.g., SAST, SCA, container scanning)**.

The scripts interact with the **GitLab API** and build a **local inventory of repositories**, including important DevOps configuration files and Docker image usage.

This helps security and DevOps teams answer questions like:

- How many repositories exist in GitLab?
- Which repositories use **Jenkins**?
- Which repositories use **GitLab CI**?
- What **Docker base images** are used?
- Which repositories use **OpenJDK 8 / 17 / 21**?
- Which repositories contain **language identifiers** (pom.xml, package.json, etc.)?
- Which repositories are ready for **SAST onboarding (e.g., Snyk)**?

---

# Features

## 1. Repository Inventory

Scripts retrieve all repositories from GitLab and analyze:

- Repository structure
- CI/CD configuration
- Docker usage
- Programming language identifiers

---

# 2. Local Repository Structure Export

The script recreates the **GitLab namespace structure locally**.

Example GitLab repo path:

```
archive/shopbackend/wish-list-service
```

Local folder created:

```
repos/
 └── archive/
     └── shopbackend/
         └── wish-list-service/
```

This allows easy inspection and automation across repositories.

---

# 3. DevOps Configuration Detection

The scripts detect repositories that contain:

### Jenkins pipelines

```
Jenkinsfile
```

### GitLab CI pipelines

```
.gitlab-ci.yml
```

This helps understand which CI systems are used across repositories.

---

# 4. Programming Language Detection

The scripts collect language indicator files to identify project technology stacks.

Supported identifiers:

```
pom.xml
build.gradle
build.gradle.kts
package.json
requirements.txt
pyproject.toml
```

This helps determine which repositories require specific **SAST or SCA tools configuration**.

---

# 5. Docker Image Analysis

The scripts extract Docker base images used in repositories.

Example output:

```
eclipse-temurin:17-jdk
amazoncorretto:21-alpine
nginx:latest
golang:1.23-alpine
```

Use cases:

- Identify outdated images
- Detect insecure base images
- Plan container scanning integration

---


# 6. Unique Docker Image Inventory

Lists **unique Docker images used across all repositories**.

Example:

```
amazoncorretto:17.0.16-alpine
eclipse-temurin:21-jdk
nginx:1.23.1-alpine
golang:1.24-alpine
```

Useful for:

- Container security analysis
- Image standardization
- Base image governance

---

# 7. Docker Image Search

Search repositories using a **specific Docker image**.

Script:

```
search-for-openjdk8-docker-image.py
search-for-specific-docker-image.py
```

Output:

```
repo1 → openjdk:8
repo2 → openjdk:8
repo3 → openjdk:8
```
Here in the script it is possible to change image name for further analysis.

---

# 8. Repository Statistics

Scripts also provide:

- Total repository count
- Repositories using Jenkins
- Repositories using GitLab CI

---

# Project Structure

```
gitlab-repo-inventory
│
├── scripts
│   ├── script-for-extracting-files.py
│   ├── docker-image-analysis.py
│   ├── used-docker-images-list-unique.py
│   ├── search-for-specific-docker-image.py
│   ├── repo-with-jenkins.py
│   ├── repo-with-gitlab-ci.py
│   ├── total_repo_count.py
│
├── .env.sample
├── requirements.txt
└── README.md
```

---

# Installation

## 1. Clone repository

```bash
git clone https://github.com/glynzr/gitlab-repo-inventory.git
cd gitlab-repo-inventory
```

---

## 2. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

# Configuration

Create `.env` file from template.

```
cp .env.sample .env
```

Example `.env`:

```
BASE_URL=https://gitlab.company.com
TOKEN=glpat-xxxxxxxxxxxxxxxx
HOST_HEADER=gitlab.company.com
SNI_HOSTNAME=gitlab.company.com
```

---

# Running Scripts

Navigate to the scripts directory:

```bash
cd scripts
```

Run any script:

```bash
python3 total_repo_count.py
```

Example:

```bash
python3 docker-image-analysis.py
```

---

