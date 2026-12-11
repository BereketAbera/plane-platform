# Copyright (c) 2026 Bereket Abera
# SPDX-License-Identifier: AGPL-3.0-only
"""Exercise page history against an isolated PostgreSQL database, with no worker.

Set WAYLINE_ISOLATED_HISTORY_CHECK=1 only inside the rehearsal boundary.
An optional source argument tests a candidate without replacing installed code.
Only a new private fixture page is changed; it is removed in finally.
"""
import concurrent.futures
import datetime
import json
import os
from pathlib import Path
import sys
import threading
import uuid
from unittest.mock import patch

assert os.environ.get("WAYLINE_ISOLATED_HISTORY_CHECK") == "1"
sys.path.insert(0, "/code")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "plane.settings.production")
import django
django.setup()
from celery.exceptions import Retry
from django.db import OperationalError, close_old_connections
from django.utils import timezone
from plane.db.models import Page, PageVersion, User, Workspace

if len(sys.argv) > 1:
    namespace = {"__name__": "wayline_isolated_history_candidate"}
    exec(compile(Path(sys.argv[1]).read_bytes(), "candidate.py", "exec"), namespace)
    task = namespace["track_page_version"]
else:
    from plane.bgtasks.page_version_task import track_page_version as task

users = list(User.objects.order_by("id")[:2])
assert len(users) == 2, "Two existing rehearsal users are required"
workspace = Workspace.objects.first()
assert workspace is not None
page = Page.objects.create(
    name="Isolated history proof " + str(uuid.uuid4()),
    workspace=workspace, owned_by=users[0], access=Page.PRIVATE_ACCESS,
)
checks = []
fields = ("description_html", "description_binary", "description_json", "description_stripped")


def content(number):
    page.description_html = f"<p>History proof {number}</p>"
    page.description_binary = f"binary-{number}".encode()
    page.description_json = {"type": "doc", "proof": number}
    page.save()


def deliver(user=0):
    task.run(str(page.id), json.dumps({"description_html": "<p>older</p>"}), str(users[user].id))


def versions():
    return PageVersion.objects.filter(page=page).order_by("-last_saved_at")


def matches(version):
    return all(getattr(version, field) == getattr(page, field) for field in fields)


try:
    content(1)
    deliver()
    first = versions().get()
    assert matches(first)
    checks.append("new version preserves HTML, binary, JSON and stripped text")
    content(2)
    deliver()
    assert versions().count() == 1 and versions().get().id == first.id and matches(versions().get())
    checks.append("same owner coalesces within 600 seconds")
    content(3)
    deliver(1)
    assert versions().count() == 2 and matches(versions().first())
    checks.append("different owner creates a version")
    versions().filter(id=versions().first().id).update(last_saved_at=timezone.now()-datetime.timedelta(seconds=601))
    # Age both versions so ordering cannot select the earlier owner's newer timestamp.
    versions().update(last_saved_at=timezone.now()-datetime.timedelta(seconds=601))
    content(4)
    deliver(1)
    assert versions().count() == 3 and matches(versions().first())
    checks.append("expired window creates a version")
    latest = versions().first()
    versions().filter(id=latest.id).update(last_saved_at=timezone.now()-datetime.timedelta(seconds=600))
    deliver(1)
    assert versions().count() == 3
    checks.append("redelivery after the coalescing window creates no duplicate")
    before = versions().count()
    content(5)
    barrier = threading.Barrier(4)

    def concurrent_delivery(_):
        close_old_connections()
        try:
            barrier.wait(timeout=10)
            deliver(0)
        finally:
            close_old_connections()

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(concurrent_delivery, range(4)))
    assert versions().count() == before + 1 and matches(versions().first())
    checks.append("four concurrent deliveries create exactly one version")
    for number in range(6, 30):
        content(number)
        deliver(number % 2)
    assert versions().count() == 20 and matches(versions().first())
    assert not versions().filter(id=first.id).exists()
    checks.append("retention keeps the newest 20 versions")
    content(30)
    old_ids = list(versions().values_list("id", flat=True))
    with patch.object(PageVersion.objects, "create", side_effect=ValueError("synthetic history failure")):
        try:
            deliver(0)
        except ValueError:
            pass
        else:
            raise AssertionError("Unexpected task failure was swallowed")
    assert list(versions().values_list("id", flat=True)) == old_ids
    checks.append("unexpected failure raises and transaction leaves history unchanged")
    with patch.object(Page.objects, "select_for_update", side_effect=OperationalError("synthetic transient failure")):
        with patch.object(task, "retry", side_effect=Retry("synthetic retry")) as retry:
            try:
                deliver(0)
            except Retry:
                pass
            else:
                raise AssertionError("Transient failure did not request a retry")
            assert retry.call_count == 1
    assert task.acks_late and task.reject_on_worker_lost
    assert task.retry_kwargs["max_retries"] == 3
    checks.append("transient database failure requests bounded retry; late acknowledgement enabled")
finally:
    Page.objects.filter(id=page.id).delete()
assert not Page.objects.filter(id=page.id).exists()
print(json.dumps({"checks": checks, "passed": len(checks), "fixture_removed": True, "workers_started": False}))
