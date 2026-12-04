# Lab Queue Service (`part2`)

سرویس صف نوبت آزمایشگاه مبتنی بر کتابخانه‌ی استاندارد Python.

## Running Tests

```bash
cd part2
python -m pip install -r requirements-dev.txt
pytest
```

## Build and Run Single Container

```bash
cd part2
docker build -t lab-queue:local .
docker run -d --name lab-queue-test -p 8000:8000 lab-queue:local
curl http://localhost:8000/health
```