---
id: dockerfiles
description: Rules for small, reproducible, and secure Dockerfiles.
applies_to: ["**/Dockerfile", "**/Dockerfile.*", "**/*.dockerfile"]
topics: [docker, security]
category: standard
related: [secrets-handling]
---
# Dockerfiles

- Pin base images to a specific version tag, ideally with a digest (`python:3.13-slim@sha256:...`). Never use `latest`.
- Use multi-stage builds: build tools in one stage, only the runtime artifacts in the final image.
- Order layers from least to most often changed: dependency manifests and install before copying the source.
- Add a `.dockerignore` that excludes `.git`, virtualenvs, build output, and `.env` files.
- Run as a non-root `USER` in the final stage.
- Never pass secrets with `ARG` or `ENV`, or `COPY` them in; use build secrets (`RUN --mount=type=secret`).
- Prefer `COPY` over `ADD`, and the exec form for `CMD` and `ENTRYPOINT` (`["app", "--flag"]`).
- Lint with `hadolint`.

Sources: Docker Docs, "Building best practices" (docs.docker.com/build/building/best-practices); OWASP Docker Security Cheat Sheet (cheatsheetseries.owasp.org).
