#!/usr/bin/env python

import sys
import os
import logging
import json
import requests as rq

log_dfmt = "%Y-%m-%d %H:%M:%S"
log_fmt = "%(asctime)s - %(levelname)-8s - %(name)s.%(funcName)s: %(message)s"
logging.basicConfig(level=logging.DEBUG, format=log_fmt, datefmt=log_dfmt)

logger = logging.getLogger(__name__)


def get_repos():
    s = rq.Session()
    s.headers.update({"private-token": os.environ["GITLAB_PAT"]})
    link = "https://gitlab.com/api/v4/groups/<ORG>/projects?pagination=keyset&per_page=100&order_by=id&sort=asc&include_subgroups=true&statistics=true"
    while link:
        res = s.get(link)
        res.raise_for_status()
        for entry in res.json():
            yield entry
        if "next" in res.links:
            link = res.links["next"]["url"]
            print(link, file=sys.stderr)
        else:
            link = None


repos = []
for entry in get_repos():
    if (
        entry["archived"]
        or entry["empty_repo"]
        or entry["marked_for_deletion_at"]
        or entry["marked_for_deletion_on"]
    ):
        print("skipping " + entry["path_with_namespace"], file=sys.stderr)
        continue
    repos.append(
        {
            **entry,
            "name": entry["path_with_namespace"],
            "cloneUrl": entry["ssh_url_to_repo"],
            "url": entry["web_url"],
            "diskUsage": 0,
        }
    )

for repo in repos:
    print(json.dumps(repo))


# repos = [
#     {
#         **repo,
#         "name": repo["name"],
#         "cloneUrl": repo["sshUrl"],
#         "url": repo["webUrl"],
#         "diskUsage": repo["size"]/1024,
#     }
#     for repo in res
#     if not repo["isDisabled"]
# ]
# blacklist = []
# repos = [r for r in repos if r["name"] not in blacklist]

# for repo in repos:
#     print(json.dumps(repo))
