---
tags:
  - reference/docker
---
References: 
- https://learncloudnative.com/blog/2020-04-29-beginners-guide-to-docker
- Claude AI
- 
A reference guide covering Docker fundamentals with an emphasis on using Docker Desktop on Mac, Windows, and Linux.

---

## 1. What Docker Is

Docker is a platform for building, shipping, and running applications inside **containers** — lightweight, isolated environments that share the host operating system's kernel but have their own filesystem, network, and process space.

**Why containers?**

- Consistent environments ("works on my machine" → "works everywhere")
- Fast startup (seconds vs. minutes for VMs)
- Lightweight (share host kernel, no full guest OS)
- Reproducible builds via Dockerfiles
- Foundation for cloud-native tools like Kubernetes

**Containers vs. VMs**

- VMs virtualize hardware and run a full guest OS on a hypervisor. Heavy, isolated, slow to start.
- Containers virtualize the OS layer. Share the host kernel via Linux features called **namespaces** (isolation) and **cgroups** (resource limits). Light, fast, less isolation than VMs.

On Mac and Windows, containers are technically Linux, so Docker Desktop runs them inside a lightweight Linux VM behind the scenes. On Linux, they run natively.

---

## 2. Docker Desktop — What It Actually Is

Docker Desktop is a bundled application that includes:

- **Docker Engine** — the daemon that builds and runs containers
- **Docker CLI** — the `docker` command
- **Docker Compose** — the `docker compose` command for multi-container apps
- **BuildKit** — the modern build engine (default since Docker 23)
- **A lightweight Linux VM** — on Mac (using Apple's Virtualization framework or QEMU) and Windows (via WSL2 or Hyper-V)
- **Kubernetes** (optional, one-click enable)
- **A GUI dashboard** — for managing images, containers, volumes, and settings
- **Extensions marketplace** — third-party tools that integrate into the dashboard

### Licensing (important)

Docker Desktop is **free** for:

- Personal use
- Education
- Non-commercial open source
- Small businesses (fewer than 250 employees AND less than $10M in annual revenue)

Larger companies need a paid Docker subscription (Pro, Team, or Business). The underlying Docker Engine on Linux remains free and open source.

### Installation

- **Mac:** Download from docker.com. Choose the Apple Silicon or Intel installer depending on your chip.
- **Windows:** Requires WSL2 (recommended) or Hyper-V. Docker Desktop installer handles most of the setup.
- **Linux:** Docker Desktop is available but many Linux users skip it and install Docker Engine directly via their package manager.

### Verify installation

```bash
docker version
docker run hello-world
```

---

## 3. Docker Desktop Settings Worth Knowing

Accessible via the gear icon in the top-right of the dashboard.

**Resources**

- CPU, memory, swap, and disk allocated to the Linux VM. Defaults are usually conservative — bump memory to 8GB+ if you're running databases, Kubernetes, or multiple services.
- **File sharing:** On Mac and Windows, you can only bind-mount directories that are in the shared list. Add project folders here if you get "mount denied" errors.

**Docker Engine**

- Edit the daemon's JSON config directly (registry mirrors, insecure registries, log drivers, etc.).

**Kubernetes**

- Toggle to enable a single-node Kubernetes cluster. Takes a minute to spin up. Great for local testing without needing minikube or kind.

**Features in development**

- Beta features like Docker Scout, Compose Bridge, and improved GPU support live here.

**Software updates**

- Auto-update is on by default. Occasionally new versions break things — it's fine to defer if you're in the middle of a project.

---

## 4. Core Concepts

### Image

A **read-only template** used to create containers. Contains the filesystem, dependencies, and metadata (like the default command). Images are made up of stacked **layers**.

### Container

A **running instance** of an image. Has a thin writable layer on top of the image's read-only layers. Anything written there disappears when the container is removed unless you use a volume.

### Dockerfile

A text file with instructions for building an image. Each instruction creates a layer.

### Registry

A place where images live. **Docker Hub** is the default public registry. Others include GitHub Container Registry (ghcr.io), Amazon ECR, Google Artifact Registry, and Azure Container Registry.

### Volume

Persistent storage that lives outside a container's writable layer. Survives container deletion. Managed by Docker and stored inside the VM on Mac/Windows.

### Bind mount

A directory or file on your host machine mounted into the container. Changes on either side are reflected immediately. Essential for local development.

### Network

Docker creates virtual networks so containers can talk to each other. The default `bridge` network is fine for most local work; Compose creates dedicated networks per project.

---

## 5. Images and Layers

### Anatomy of an image name

```
registry/repository/image:tag
```

- **registry** — defaults to `docker.io` (Docker Hub) if omitted
- **repository** — your namespace or org (e.g. `library` for official images, or `mycompany`)
- **image** — the actual image name
- **tag** — version identifier; defaults to `latest` if omitted

Examples:

- `nginx` → `docker.io/library/nginx:latest`
- `postgres:16-alpine` → `docker.io/library/postgres:16-alpine`
- `ghcr.io/myorg/myapp:v1.2.3`

### Never rely on `:latest`

`latest` is just a tag like any other — it's not automatically "the newest version." Pin to specific versions in production and in Dockerfiles for reproducible builds.

### Layers

Each instruction in a Dockerfile creates a layer. Layers are:

- **Immutable** once built
- **Cached** — Docker reuses them if inputs haven't changed
- **Shared** across images — if two images use the same `ubuntu:22.04` base, it's only stored once

Inspect layers with:

```bash
docker history <image>
docker inspect <image>
```

---

## 6. Dockerfile Deep Dive

Common instructions:

|Instruction|Purpose|
|---|---|
|`FROM`|Base image (must be first)|
|`WORKDIR`|Set working directory inside the image|
|`COPY`|Copy files from build context into image|
|`ADD`|Like COPY but also handles URLs and tar extraction (prefer COPY)|
|`RUN`|Execute a command during build (installs, compiles, etc.)|
|`ENV`|Set environment variables|
|`ARG`|Build-time variables (not available at runtime)|
|`EXPOSE`|Document which port the app listens on (doesn't publish)|
|`USER`|Switch to a non-root user|
|`VOLUME`|Declare a mount point for persistent data|
|`CMD`|Default command when container runs (can be overridden)|
|`ENTRYPOINT`|The executable that always runs (harder to override)|
|`HEALTHCHECK`|Command to check if the container is healthy|

### Example: Node.js app

```dockerfile
FROM node:20-alpine

WORKDIR /app

# Copy package files first for better caching
COPY package*.json ./
RUN npm ci --only=production

# Then copy the rest of the source
COPY . .

# Run as non-root
USER node

EXPOSE 3000
CMD ["node", "server.js"]
```

### CMD vs ENTRYPOINT

- `CMD ["node", "server.js"]` — default command, easily overridden with `docker run <image> other-command`
- `ENTRYPOINT ["node"]` + `CMD ["server.js"]` — always runs `node`, and `server.js` is the default argument
- Use ENTRYPOINT when the image should always behave like a specific executable

---

## 7. Layer Caching (the biggest performance win)

Docker caches layers based on the instruction and its inputs. If a layer's inputs haven't changed, Docker reuses it. But **once a layer changes, every layer after it is rebuilt.**

**Rule of thumb:** put things that change rarely at the top, things that change often at the bottom.

### Bad ordering

```dockerfile
FROM node:20-alpine
WORKDIR /app
COPY . .                  # source changes constantly
RUN npm install           # will run every single build
```

### Good ordering

```dockerfile
FROM node:20-alpine
WORKDIR /app
COPY package*.json ./     # rarely changes
RUN npm install           # cached until package.json changes
COPY . .                  # source can change without busting npm install
```

### Combine RUN commands

Each `RUN` creates a layer. Combine related commands with `&&`:

```dockerfile
RUN apt-get update && \
    apt-get install -y curl git && \
    rm -rf /var/lib/apt/lists/*
```

The `rm -rf` at the end removes the apt cache within the same layer, so it doesn't bloat the image.

---

## 8. `.dockerignore` — Don't Skip This

Works like `.gitignore`. Prevents unnecessary files from entering the build context (which slows builds and can leak secrets into images).

Example:

```
.git
.gitignore
node_modules
npm-debug.log
.env
.env.local
Dockerfile
.dockerignore
dist
build
coverage
.DS_Store
*.log
```

Without this, `COPY . .` will pull in your `.git` folder, local env files, `node_modules`, and anything else lying around.

---

## 9. Essential Commands

### Images

```bash
docker build -t myapp:1.0 .           # build from Dockerfile in current dir
docker images                          # list local images
docker rmi <image>                     # remove image
docker pull nginx:alpine               # download image
docker push myrepo/myapp:1.0           # upload image (must be logged in)
docker tag myapp:1.0 myrepo/myapp:1.0  # rename/retag
docker history <image>                 # show layers
docker inspect <image>                 # detailed metadata
```

### Containers

```bash
docker run <image>                     # create and start a container
docker run -d <image>                  # detached (background)
docker run -it <image> /bin/sh         # interactive with a shell
docker run --rm <image>                # auto-remove when stopped
docker run --name mycontainer <image>  # give it a name
docker run -p 8080:3000 <image>        # map host:container port
docker run -v /host/path:/app <image>  # bind mount
docker run -v myvolume:/data <image>   # named volume
docker run -e KEY=value <image>        # set env var
docker run --env-file .env <image>     # load env from file

docker ps                              # running containers
docker ps -a                           # all containers, including stopped
docker stop <container>                # graceful stop (SIGTERM, then SIGKILL)
docker kill <container>                # immediate stop (SIGKILL)
docker restart <container>
docker rm <container>                  # delete stopped container
docker rm -f <container>               # force delete running container

docker logs <container>                # view logs
docker logs -f <container>             # follow logs live
docker exec -it <container> /bin/sh    # shell into running container
docker cp file.txt <container>:/app/   # copy files to/from container
docker stats                           # live resource usage
```

### Cleanup

```bash
docker system df                       # what's using space
docker system prune                    # remove stopped containers, unused networks, dangling images
docker system prune -a --volumes       # nuclear option — removes everything unused
docker image prune -a                  # remove unused images
docker volume prune                    # remove unused volumes
docker container prune                 # remove all stopped containers
```

Disk usage grows fast in Docker Desktop because the VM disk doesn't shrink automatically. Prune regularly.

---

## 10. Volumes and Persistent Data

Three ways to persist or share data:

**1. Named volumes (preferred for data)**

```bash
docker volume create mydata
docker run -v mydata:/var/lib/postgresql/data postgres
```

Managed by Docker, stored in the VM. Best for databases and anything you don't need to edit from the host.

**2. Bind mounts (preferred for development)**

```bash
docker run -v $(pwd):/app node:20-alpine
```

Mounts a host directory into the container. Perfect for live-editing source code. Slower on Mac/Windows because the VM has to sync files (Docker Desktop uses VirtioFS on Mac for better performance).

**3. tmpfs mounts (memory only, Linux only)**

```bash
docker run --tmpfs /tmp <image>
```

Data lives in memory, vanishes when container stops. Good for sensitive temporary data.

### Managing volumes

```bash
docker volume ls
docker volume inspect <name>
docker volume rm <name>
```

The Desktop dashboard has a **Volumes** tab where you can browse contents, see which containers use each volume, and delete them.

---

## 11. Networking

Docker creates isolated virtual networks. Containers on the same network can reach each other by name.

### Common patterns

```bash
docker network create mynet
docker run -d --name db --network mynet postgres
docker run -d --name api --network mynet myapi
# The `api` container can now reach the database at hostname `db`
```

### Publishing ports

```bash
docker run -p 8080:3000 myapp        # host:container
docker run -p 127.0.0.1:8080:3000    # bind to localhost only
docker run -P myapp                   # publish EXPOSEd ports to random host ports
```

### `EXPOSE` clarification

`EXPOSE` in a Dockerfile is **documentation only** — it doesn't publish ports. You still need `-p` at runtime. `-P` (capital) reads EXPOSE and maps to random host ports.

### Accessing the host from a container

Use `host.docker.internal` (works on Mac, Windows, and now Linux with Docker Desktop). Useful when a container needs to reach a service running on your host machine.

---

## 12. Docker Compose

For multi-container apps, don't use long `docker run` commands — use Compose. A `compose.yaml` file defines all services declaratively.

### Example: web app + database

```yaml
services:
  web:
    build: .
    ports:
      - "8080:3000"
    environment:
      DATABASE_URL: postgres://user:pass@db:5432/mydb
    depends_on:
      - db
    volumes:
      - ./src:/app/src

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: mydb
    volumes:
      - dbdata:/var/lib/postgresql/data

volumes:
  dbdata:
```

### Compose commands

```bash
docker compose up                      # start all services (foreground)
docker compose up -d                   # start in background
docker compose up --build              # rebuild images first
docker compose down                    # stop and remove containers
docker compose down -v                 # also remove volumes
docker compose ps                      # list services
docker compose logs -f web             # follow logs for one service
docker compose exec web /bin/sh        # shell into a running service
docker compose restart web
docker compose pull                    # update images
```

Note: it's `docker compose` (space), not `docker-compose` (hyphen). The hyphenated version is the legacy standalone tool.

Compose automatically creates a network for the project, so services can reach each other by service name (`db`, `web`, etc.).

---

## 13. Multi-Stage Builds

Massively reduces final image size by separating build environment from runtime.

```dockerfile
# Stage 1: build
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: runtime
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

The final image contains only nginx + your built files — no Node.js, no source code, no node_modules. Can shrink images from 1GB+ to under 50MB.

You can also target a specific stage:

```bash
docker build --target builder -t myapp-dev .
```

---

## 14. Multi-Architecture Builds (Important for Apple Silicon)

If you build on an M-series Mac and deploy to a typical x86 Linux server, your image won't run without emulation. Fix this with `buildx`.

```bash
# One-time setup
docker buildx create --name mybuilder --use
docker buildx inspect --bootstrap

# Build for multiple architectures and push
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t myrepo/myapp:1.0 \
  --push .
```

For local testing on a different architecture, use `--platform`:

```bash
docker run --platform linux/amd64 nginx
```

Docker Desktop includes buildx by default and uses QEMU under the hood for cross-architecture emulation.

---

## 15. Security Best Practices

- **Don't run as root.** Add a `USER` instruction in your Dockerfile. Most base images provide a non-root user (e.g. `node`, `nginx`).
- **Pin versions.** Never use `:latest` in Dockerfiles. Use specific tags or digests (`nginx@sha256:...`).
- **Minimize base images.** `alpine`, `distroless`, or `scratch` reduce attack surface. Watch out — Alpine uses musl libc which occasionally causes issues with Node.js native modules.
- **Don't bake in secrets.** Use environment variables, mounted files, or secret management. Anything in a layer is permanent, even if deleted in a later layer.
- **Scan images.** Docker Desktop includes **Docker Scout** — click any image in the dashboard to see vulnerabilities. Third-party alternatives: Trivy, Snyk, Grype.
- **Use `.dockerignore`** to avoid leaking `.env`, `.git`, credentials.
- **Keep base images updated.** Rebuild regularly to pick up security patches.
- **Use read-only filesystems where possible.** `docker run --read-only ...`
- **Limit capabilities.** `--cap-drop=ALL --cap-add=NET_BIND_SERVICE`

---

## 16. Docker Desktop Dashboard Features

The GUI is genuinely useful — it's not just a wrapper. Worth exploring:

**Containers tab**

- See all running and stopped containers
- Click into any container for logs, inspect, stats, files, exec (a built-in terminal into the container)
- Start, stop, restart, delete with buttons

**Images tab**

- All local images with size and last-used info
- **Run** button to launch a container from an image with a form (port mapping, env vars, volumes) — good for quick tests
- Vulnerability scan results from Docker Scout

**Volumes tab**

- Browse volume contents, see which containers use them, delete safely

**Builds tab**

- History of every build, with layer inspection and cache usage
- Useful for debugging why a build was slow or why a layer wasn't cached

**Dev Environments**

- Spin up a fully-configured dev environment from a Git repo — clones, builds, runs everything defined in a `compose-dev.yaml`. Good for onboarding.

**Extensions**

- Add-ons like Redis Insight, Postman, Snyk, LazyDocker, disk usage analyzers. Some are free, some paid.

**Kubernetes**

- One-click cluster. `kubectl` context is set automatically. Great for local Kubernetes work without needing minikube.

---

## 17. Troubleshooting Docker Desktop

**"Cannot connect to the Docker daemon"**

- Docker Desktop isn't running. Start it from Applications / Start menu.

**"No space left on device"**

- The VM disk is full. Run `docker system prune -a --volumes`. If that's not enough, increase the disk size in Settings → Resources, or reset the VM.

**Slow bind mounts on Mac**

- Docker Desktop uses VirtioFS by default on modern Macs — make sure it's enabled in Settings → General. For older setups, try `:cached` or `:delegated` mount options.

**"Mount denied" errors**

- The host path isn't in Docker Desktop's shared file list. Add it in Settings → Resources → File Sharing.

**Containers can't reach the internet**

- Usually a DNS or VPN issue. Restart Docker Desktop. If on a corporate VPN, check proxy settings in Settings → Resources → Proxies.

**Image built on Mac won't run on Linux server**

- Architecture mismatch. Rebuild with `--platform linux/amd64` or use `buildx` for multi-arch.

**Docker Desktop is eating my battery / RAM**

- Reduce CPU/memory allocation in Settings → Resources. Disable Kubernetes if you're not using it. Quit Docker Desktop when you're not working.

**Reset when things get weird**

- Settings → Troubleshoot → "Clean / Purge data" wipes all containers, images, and volumes. Nuclear but effective.

---

## 18. Quick Mental Model

- **Dockerfile** = recipe
- **Image** = compiled recipe (read-only, layered, shareable)
- **Container** = a running instance of an image (with a writable layer on top)
- **Registry** = where images live so others can pull them
- **Volume** = persistent data outside a container
- **Compose** = one file to describe a whole app
- **Docker Desktop** = the whole thing packaged with a GUI, VM, and Kubernetes for your laptop

---

## 19. Further Learning

- Official docs: docs.docker.com
- Play with Docker: labs.play-with-docker.com (free browser sandbox)
- Docker Hub: hub.docker.com (browse official images)
- Awesome Docker on GitHub: curated resource list
- After Docker basics, next stops are usually **Kubernetes** (orchestration) and **CI/CD** (building/pushing images automatically via GitHub Actions, GitLab CI, etc.)

---
### Related
- **Hub:** [[Personal Code Projects]]
- **See also:** [[Linux 01 - Shell and Bash Scripting]] (shell basics), [[Linux 04 - Files, Pipes and Networking]] (networking)
