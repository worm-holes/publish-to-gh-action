import os
import time
import random
import hashlib
import argparse
import requests
import subprocess


class GitHubReleaseManager:
    def __init__(self, version: str, token: str, name="", prelease=False):
        repo = os.getenv("GITHUB_REPOSITORY") or os.path.basename(os.getcwd())
        self.repo = repo
        self.name = (name or repo.split("/")[-1].split("_")[-1]).lower()
        self.pkg = f"{self.name}.tar.gz"
        self.endpoint = f"https://api.github.com/repos/{self.repo}"
        self.ver = version.lower().strip()
        self.ver = self.ver if self.ver.startswith("v") else f"v{self.ver}"
        self.prelease = prelease
        self.header = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        }
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/octet-stream",
        }

    def clean_release(self) -> str:  # 1. 先判断 tag 是否存在
        release_url = f"{self.endpoint}/releases"
        tag_url = f"{self.endpoint}/git/refs/tags/{self.ver}"
        response = requests.get(tag_url, headers=self.header)
        if response.status_code == 404:
            print(f"Tag {self.ver} not found, nothing to delete.")
            return release_url

        response.raise_for_status()  # 2. 判断 release 是否存在
        tag_release = None
        page = 1
        while True:
            response = requests.get(
                release_url,
                headers=self.header,
                params={"per_page": 100, "page": page},
            )
            response.raise_for_status()
            releases: list[dict] = response.json()
            if not releases:
                break

            tag_release = next(
                (
                    release
                    for release in releases
                    if release.get("tag_name") == self.ver
                ),
                None,
            )
            if tag_release or len(releases) < 100:
                break

            page += 1

        if tag_release:
            response = requests.delete(
                f"{release_url}/{tag_release['id']}",
                headers=self.header,
            )
            if response.status_code == 204:
                print(f"Release with tag {self.ver} has been deleted!")
            else:
                response.raise_for_status()

        else:
            print(
                f"No release found with tag {self.ver}, only the tag will be deleted."
            )
        # 3. 删除 tag
        response = requests.delete(tag_url, headers=self.header)
        if response.status_code == 204:
            print(f"Tag {self.ver} has been deleted!")
        else:
            response.raise_for_status()

        return release_url

    def create_release(self, release_url: str):
        response = requests.post(
            release_url,
            headers=self.header,
            json={
                "tag_name": self.ver,
                "target_commitish": "main",
                "name": self.ver,
                "body": "",
                "draft": True,
                "prerelease": self.prelease,
            },
        )
        if response.status_code != 201:
            response.raise_for_status()
        # Get upload URL
        response_dict: dict = response.json()
        upload_url: str = response_dict["upload_url"]
        upl_url = upload_url.split("{")[0]
        with open(self.pkg, "rb") as f:
            data = f.read()

        if "nt" == os.name:
            md5sum = hashlib.md5(data).hexdigest()
        else:
            md5sum = subprocess.run(
                [
                    "bash",
                    "-o",
                    "pipefail",
                    "-c",
                    "md5sum -- \"$1\" | awk '{print $1}'",
                    "bash",
                    self.pkg,
                ],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()

        response = requests.post(
            f"{upl_url}?name={self.pkg}",
            headers=self.headers,
            data=data,
        )
        if response.status_code == 201:
            print(f"{self.pkg} with md5 has successfully been uploaded!")
        else:
            response.raise_for_status()

        return response_dict["id"], md5sum

    def publish_release(self):
        release_url = self.clean_release()
        release_id, md5sum = self.create_release(release_url)
        response = requests.patch(
            f"{release_url}/{release_id}",
            json={"body": md5sum, "draft": False},
            headers=self.header,
        )
        response.raise_for_status()
        print(f"{self.name} release has been published!")

    def check_release(self):
        try:
            response = requests.get(
                f"{self.endpoint}/releases/tags/{self.ver}",
                headers=self.header,
            )
            response.raise_for_status()
            return True

        except Exception:
            return False

    def release(self):
        if not os.path.isfile(self.pkg):
            raise SystemExit(
                f"Package {self.pkg} not found. "
                "Run the calling repository's build.py to generate it before this step."
            )

        self.publish_release()
        while not self.check_release():
            self.publish_release()
            time.sleep(random.randint(3, 7))

        self.clean_drafts()

    def clean_drafts(self) -> int:
        release_url = f"{self.endpoint}/releases"
        draft_release_ids: list[int] = []
        page = 1
        while True:
            response = requests.get(
                release_url,
                headers=self.header,
                params={"per_page": 100, "page": page},
            )
            response.raise_for_status()
            releases: list[dict] = response.json()
            if not releases:
                break

            draft_release_ids.extend(
                release["id"] for release in releases if release.get("draft") is True
            )
            if len(releases) < 100:
                break

            page += 1

        for release_id in draft_release_ids:
            response = requests.delete(
                f"{release_url}/{release_id}",
                headers=self.header,
            )
            if response.status_code != 204:
                response.raise_for_status()

        print(f"Deleted {len(draft_release_ids)} draft release(s).")
        return len(draft_release_ids)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Publish rogsoft plugin package to GitHub Releases"
    )
    parser.add_argument(
        "--ver", default=os.getenv("INPUT_VERSION"), help="Release version (tag name)"
    )
    parser.add_argument(
        "--token",
        default=os.getenv("INPUT_TOKEN") or os.getenv("GH_TOKEN"),
        help="GitHub token with contents: write permission",
    )
    parser.add_argument(
        "--name",
        default=os.getenv("INPUT_NAME") or "",
        help="Plugin package name without the .tar.gz suffix",
    )
    parser.add_argument(
        "--prerelease",
        default=os.getenv("INPUT_PRERELEASE", "false"),
        help="Mark the release as a pre-release (true/false)",
    )
    args = parser.parse_args()
    if not args.ver:
        parser.error("version is required (use --ver or the INPUT_VERSION env var)")
    if not args.token:
        parser.error(
            "token is required (use --token, the INPUT_TOKEN or GH_TOKEN env var)"
        )

    GitHubReleaseManager(
        args.ver,
        args.token,
        args.name,
        str(args.prerelease).lower() == "true",
    ).release()
