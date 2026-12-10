"""DatabaseScheduler with a local first-tick/heartbeat marker; scheduling behavior is inherited."""
import json,os,time
from pathlib import Path
from django_celery_beat.schedulers import DatabaseScheduler

class ReadyDatabaseScheduler(DatabaseScheduler):
    def tick(self, *args, **kwargs):
        delay = super().tick(*args, **kwargs)
        marker = Path('/tmp/wayline-beat-ready.json')
        temporary = marker.with_suffix('.new')
        temporary.write_text(json.dumps({'pid':os.getpid(),'monotonic':time.monotonic()}))
        temporary.replace(marker)
        return delay
