FROM python:3.12-slim-bookworm
WORKDIR /bot

# Version information.
# Leave VERSION empty to use the latest published GitHub release of GITHUB_REPO,
# or pass one explicitly: docker build --build-arg VERSION=2.3.0 .
# Leave RELEASE_NOTES empty to use the notes from the matching GitHub release.
ARG VERSION=""
ARG RELEASE_NOTES=""
ARG GITHUB_REPO="synshop/discord_maintenanceBot"

#env params
ENV ANNOUNCEMENT_CHANNEL=general

# Install dependencies first so this layer is cached between code changes
COPY requirements.txt /bot/requirements.txt
RUN python -m pip install -r requirements.txt

# Copy application files
COPY . /bot

# Create /bot/version.json (looks up the GitHub release when VERSION isn't given)
RUN python /bot/tools/write_version_file.py

ENTRYPOINT ["python", "maintenance_bot.py"]
