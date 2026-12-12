---
tags:
  - school/linux
aliases:
  - "04_Files_Pipes_and_Networking"
---
[[Linux]]
# File Descriptors, Pipes, Redirection, and Networking

Covers: the file-descriptor table, `dup2` redirection, anonymous and named pipes, a chat program, inter-process communication, sockets, TCP/UDP, IP addressing, ports, and building TCP clients and servers in C.

---

## 1. File Descriptors

The OS keeps a per-process **table of open files**. Each open file is referred to by a small integer index — its **file descriptor (fd)**.

The first three descriptors are always set up for you:

| FD | Stream | Name |
|---|---|---|
| 0 | standard input | `stdin` |
| 1 | standard output | `stdout` |
| 2 | standard error | `stderr` |

When you `fopen()` or `open()` a new file, it gets placed in the table.

**The crucial rule:** opening a file always uses the **lowest-numbered unused** file descriptor. (Close fd 1, then open a file, and the file lands on fd 1 — that's redirection in a nutshell.)

### Two parallel APIs

| Streams (`FILE *`) | Raw descriptors (`int`) |
|---|---|
| `fopen(path, mode)` | `open(pathname, flags)` |
| `fprintf(stream, fmt, ...)` | `write(fd, buf, count)` |
| `fscanf(stream, fmt, ...)` | `read(fd, buf, count)` |
| `fclose(fp)` | `close(fd)` |

```c
FILE   *fopen(const char *path, const char *mode);
int     fprintf(FILE *stream, const char *format, ...);
int     fscanf(FILE *stream, const char *format, ...);
int     fclose(FILE *fp);

int     open(const char *pathname, int flags);
ssize_t write(int fd, const void *buf, size_t count);
ssize_t read(int fd, void *buf, size_t count);
int     close(int fd);
```

### Bridging streams and descriptors

Get the fd underneath a `FILE *` stream:
```c
FILE *stream = fopen(...);
int   fd = fileno(stream);
```

---

## 2. Redirection with dup2()

`dup2(oldfd, newfd)` makes `newfd` refer to the **same** open file as `oldfd`. This is how the shell implements `>` and `<`.

```c
int fd1;
fd1 = open(...);
dup2(fd1, 0);   // fd 0 (stdin) now points at the file opened on fd1
// reading from stdin now reads from that file
```

### Hands-on: redirect stdout to a file *without* changing your printf

```c
// 1. write a normal "Hello world" program that uses printf (-> stdout)
// 2. fopen() a file for writing
// 3. fileno() to get its file descriptor
// 4. dup2(file_fd, 1) to point stdout (fd 1) at the file
// now printf("Hello world\n") goes into the file
```

### How the shell does `ls -l > out`

```
ls -l > out
```
The shell, in the child process before `exec`:
1. opens (or creates) the file `out`,
2. `dup2`'s that file's fd onto fd 1 (stdout),
3. `exec`s `ls -l`.

`ls` writes to stdout exactly as always, but stdout is now the file. The same trick with fd 0 implements `program < input`.

---

## 3. Pipes

A **pipe** is a one-way channel: bytes written to one end can be read from the other. It's the mechanism behind shell pipelines like `ls -l | grep rwx`.

### Named pipes (FIFOs)

A named pipe is a special file on disk you create with `mkfifo`:
```bash
mkfifo my.pipe
ls -l > my.pipe       # one process writes...
cat  < my.pipe        # ...another reads (in a separate terminal)
```
The writer blocks until a reader connects, and vice versa.

### Anonymous (unnamed) pipes — `pipe()`

```c
#include <unistd.h>
int pipe(int pipefd[2]);
```
- `pipefd[0]` is the **read** end.
- `pipefd[1]` is the **write** end.

### Why pipes matter

If one end of a pipe is held by one process and the other end by a different process, the two processes can **communicate**. That's precisely what the shell does when it pipes commands:
```bash
ls -l | grep rwx
```
The shell creates a pipe, points `ls`'s stdout at the write end and `grep`'s stdin at the read end (via `dup2`), then runs both.

---

## 4. A Chat Program (pipes + threads)

A worked example that ties pipes and threads together.

### One-directional chat

- **Sender:** opens the write end of a named pipe, reads from stdin, writes to the pipe, flushes.
- **Receiver:** opens the read end, reads from the pipe, writes to stdout.

```c
void half_chat(FILE *input, FILE *output)
{
    char buff[100];
    while (fgets(buff, sizeof(buff), input) != NULL)
    {
        fputs(buff, output);
        fflush(output);          // flush so the other side sees it promptly
    }
}
```

### Full (two-way) chat

A two-way conversation needs **two named pipes** (one per direction). A naive single-threaded `full_chat` (read stdin → write pipe → read pipe → write stdout, in a loop) is **broken**: each `fgets` blocks, so you can only proceed in lockstep — you can't type and receive at the same time.

**The right design uses threads** — one thread per direction, each just running `half_chat`:
```c
pthread_create(&tid1, NULL, half_chat, /* stdin  -> write pipe */ ...);
pthread_create(&tid2, NULL, half_chat, /* read pipe -> stdout */ ...);
pthread_join(tid1, NULL);
pthread_join(tid2, NULL);
```
This is a concrete instance of the "**programmer convenience / response time**" motivation for threading: two independent blocking streams handled cleanly by two threads.

---

## 5. Inter-Process Communication (IPC) — overview

Ways for processes to talk:
- **Anonymous pipes** — related processes (parent/child) on one machine.
- **Named pipes (FIFOs)** — unrelated processes on one machine.
- **Memory-mapped files** — shared memory regions.
- **Sockets** — same machine **or across a network**.

---

## 6. Sockets

A **socket** is an endpoint for communication. Key properties:
- Works **within one machine** or **across a network**.
- Uses **TCP/IP**, the protocol family of the internet.
- Once established, a socket is just a **two-way file descriptor** — you `read()` and `write()` it like a file. (The one thing you can't do is `lseek()`/`seek()`.)

### Socket characteristics

**Address domain:**
- **Unix** domain — address is a string (a file name); same-machine only.
- **Internet** domain — address is an **IP address + port number**.

**Socket type:**
- **Stream (TCP)** — `SOCK_STREAM`
- **Datagram (UDP)** — `SOCK_DGRAM`

### Streams vs. Datagrams

| Streams (TCP) | Datagrams (UDP) |
|---|---|
| arbitrary sequence of **bytes** | arbitrary sequence of **structs/messages** |
| **guaranteed** to arrive | **might be dropped** |
| guaranteed to arrive **in order** | might arrive **out of order** |
| slower (more bookkeeping) | **faster** |

### The phone-call analogy

- Caller = **client**; receiver = **server**.
- The **client must know the server's address**; the server does **not** need to know the client's address in advance (it learns it when the client connects).
- Communication is **two-way**.

---

## 7. IP Addressing

### IPv4 vs. IPv6

| | IPv4 | IPv6 |
|---|---|---|
| size | 32-bit | 128-bit |
| written as | 4 decimal bytes: `192.168.2.1` | hex groups: `2001:0db8:85a3:...:7334` |

IPv4 addresses are running out, but IPv4 still works essentially everywhere and many networks don't yet support IPv6. Once a connection is established, which one you used no longer matters.

### What an address must specify

To deliver data you need three things:
1. **Network** — routers get traffic to the correct local network.
2. **Host** — which machine within that network.
3. **Port** — which program (process) within that machine — actually port **plus protocol** (TCP vs UDP).

Nesting model: *the Internet contains Networks → a Network contains Hosts → a Host contains Processes.*

### The internet is a graph of routers

The internet is **not** linear — it's an arbitrary graph. Each **router** sits on **at least two** networks and forwards packets between them.

### IPv4 structure: network + host

A 32-bit (4-byte) address encodes both a network and a host portion. A **network mask** marks which bits are the network part:
```
address: 192.168.2.100
mask:    255.255.255.0     -> first three bytes = network, last byte = host
```

### Symbolic names and DNS

Names are easier to remember than numbers:
```
oit.edu          <-- human-friendly synonym
40.112.243.2     <-- the actual IP address
```
The **Domain Name System (DNS)** translates domain names into IP addresses.

### Addressing summary

- The **network** portion gets the packet to the right LAN (done by routers).
- The **host** portion picks the machine on that LAN.
- The **port** number (plus TCP/UDP) gets it to the right process.

---

## 8. Port Numbers

A **16-bit** integer → **65,536** possible ports (0–65535).

| Range | Meaning |
|---|---|
| 0–1023 | **well-known** ports |
| 1024–49151 | registered/assigned (but can be reused) |
| 49152–65535 | dynamic / "fair game" |

Some well-known ports:

| Port | Service |
|---|---|
| 20 | FTP |
| 22 | SSH |
| 53 | DNS |
| 80 | HTTP |
| 666 | Doom |

---

## 9. TCP vs. UDP behavior

**TCP:**
- Connection is **two-way**.
- Tends to have **long** conversations.
- Stays open until **either end closes** its file descriptor.
- Servers should handle **multiple requests in parallel**.

**UDP:**
- Can form connections (both endpoints known), but often **send-and-forget**, like a text message.
- You **specify the address on each send**.
- Sends **datagrams** (structs/messages), not just a byte stream.

### The TCP process at a glance
1. Server establishes a port and listens.
2. Client initiates a connection to the server.
3. Both then read/write their file descriptors to exchange bytes.

---

## 10. Building TCP Clients and Servers

### The two checklists

| **Server** | **Client** |
|---|---|
| 1. Create a socket | 1. Create a socket |
| 2. **Bind** the socket to an address | 2. **Connect** to the server |
| 3. **Listen** for connections | 3. Send/receive data |
| 4. **Accept** connections | |
| 5. Send/receive data | |

The server does more work because it must advertise a fixed address, queue incoming clients, and accept each one. The end result on both sides is a **file descriptor** you treat like a file (except no `seek`).

### Server function calls

```c
sock_fd = socket(AF_INET, SOCK_STREAM, 0);        // returns an fd
bind(sock_fd, &sock_addr, sizeof(sock_addr));      // attach to an IP/port
listen(sock_fd, backlog);                          // queue length for pending clients
client_fd = accept(sock_fd, &client_addr, &client_len);  // returns a NEW fd per client
read (client_fd, ...);
write(client_fd, ...);
```

**The server has at least two file descriptors:**
- the **listening** socket (used only to accept new connections), and
- one **per-client** socket returned by `accept()` (used to talk to that client).

### Client function calls

```c
sock = socket(AF_INET, SOCK_STREAM, 0);     // returns an fd
connect(sock, &server_addr, &server_len);   // returns 0 on success
read (sock, ...);
write(sock, ...);
```

### Why these design choices (the "Questions" slide)

- **Why does the server do more work?** It has to publish a known address, queue clients, and accept each connection; the client only has to reach out.
- **Why multiple fds on the server?** One to *listen*, one per *client* — so it can keep accepting new clients while serving existing ones.
- **Why queue client requests?** Clients can arrive while the server is busy; `listen`'s backlog holds them until `accept` gets to them.
- **How to serve many clients at once?** Spawn a **thread** (or process) per accepted connection.

### Ports during a connection

- The server **binds to a known port K** (the client must know it) and **listens** on it.
- The client typically binds to **port 0**, meaning "any available port," and calls `connect()` on the server's address/port.
- After the connection is made, the server actually has **two ports in play**: the well-known **K** (still listening for new clients) and a port **M** chosen by the OS for *this* client conversation.

```
server (Port K) ── listen ──┐
client (Port 0) ── connect ─┘ ── accept ──> server now also talks on Port M
```

### Threaded server skeleton

```c
// Server
create_socket();
bind(K);
listen();
while (!done)
{
    accept();
    thread(process());     // hand each client to a worker thread
}

// Client
create_socket();
connect();
process();
```

**Practical limits:** cap the number of threads — memory and CPU are the constraints. Worker threads can usually be **detached** (no need to join). Note the distinction between **user-driven duration** (a chat that stays open as long as the human wants) and **compute-driven duration** (a request that runs to completion).

---

## 11. Byte Ordering (Endianness)

Different CPUs store multi-byte integers in different byte orders. The value `0x12345678` in memory:

- **Big-endian:** `0x12 0x34 0x56 0x78` (most-significant byte first)
- **Little-endian:** `0x78 0x56 0x34 0x12` (least-significant byte first)

Network protocols use a fixed **network byte order** (big-endian), so you must convert port numbers and addresses:
- `htons()` — **h**ost **to** **n**etwork **s**hort (used on port numbers).
- `htonl()`, `ntohs()`, `ntohl()` — the other host/network conversions.

That's why you see `serv_addr.sin_port = htons(portno);`.

---

## 12. Actual Server Code

```c
struct sockaddr_in serv_addr, cli_addr;

sockfd = socket(AF_INET, SOCK_STREAM, 0);
if (sockfd < 0) Fatal_Error("ERROR opening socket\n");

bzero((char *) &serv_addr, sizeof(serv_addr));   // zero the struct
serv_addr.sin_family      = AF_INET;             // Internet domain
serv_addr.sin_addr.s_addr = INADDR_ANY;          // accept on any local interface
serv_addr.sin_port        = htons(portno);       // port in network byte order

if (bind(sockfd, (struct sockaddr *) &serv_addr, sizeof(serv_addr)) < 0)
    Fatal_Error("ERROR on binding\n");

listen(sockfd, listen_queue_len);
```

Accept loop, spawning a thread per client:
```c
while (!done)
{
    cli_len = sizeof(cli_addr);
    client = accept(sockfd, (struct sockaddr *)&cli_addr, &cli_len);
    pthread_create(&tid, 0, process, (void*)(long)client);   // pass the fd to the worker
}
// Note: you may pass NULL for cli_addr / cli_len if you don't need the client's address.
```

---

## 13. Actual Client Code

```c
int sockfd;
struct sockaddr_in serv_addr;

sockfd = socket(AF_INET, SOCK_STREAM, 0);
if (sockfd < 0) Fatal_Error("ERROR opening socket");
```

### Resolving the server's address

**Old / obsolete way — `gethostbyname`:**
```c
struct hostent *server;
server = gethostbyname("unix.cset.oit.edu");
if (server == NULL) FatalError("No such host");

bzero((char *) &serv_addr, sizeof(serv_addr));
serv_addr.sin_family = AF_INET;
bcopy((char *)server->h_addr,
      (char *)&serv_addr.sin_addr.s_addr,
      server->h_length);
serv_addr.sin_port = htons(port);
```

**Preferred way — `getaddrinfo`:**
```c
struct addrinfo hints;
struct addrinfo *addr;

memset(&hints, 0, sizeof(hints));
hints.ai_family = AF_INET;

if (getaddrinfo("unix.cset.oit.edu", NULL, &hints, &addr) != 0)
{
    perror("Error getting address info: ");
    Fatal_Error("Error getting address info\n");
}

memcpy(server_addr, addr->ai_addr, addr->ai_addrlen);
server_addr->sin_port = htons(g_service_port);
freeaddrinfo(addr);          // always free what getaddrinfo allocated
```

### Connecting

```c
if (connect(sockfd, (struct sockaddr *) serv_addr, sizeof(serv_addr)) < 0)
{
    perror("Error connecting to socket: ");
    Fatal_Error("ERROR connecting to port\n");
}
```

### What you have at the end

Both sides now hold a **file descriptor** they can `read()`/`write()` to talk to each other. It's much like the two-way chat program — except a **single fd** carries traffic in **both directions** (instead of two separate pipes).

---

## 14. Quick Reference

```c
/* redirection */
int fd = fileno(fopen("out","w"));
dup2(fd, 1);                       /* stdout now goes to the file */

/* pipes */
int p[2]; pipe(p);                 /* p[0]=read end, p[1]=write end */
mkfifo("my.pipe");                 /* named pipe (shell) */

/* TCP server */
s = socket(AF_INET, SOCK_STREAM, 0);
bind(s, &addr, sizeof addr);  listen(s, backlog);
c = accept(s, &cli, &len);    read(c,...); write(c,...);

/* TCP client */
s = socket(AF_INET, SOCK_STREAM, 0);
connect(s, &serv, sizeof serv);   read(s,...); write(s,...);

/* byte order */
addr.sin_port = htons(portno);     /* host -> network short */
```

| Concept | One-liner |
|---|---|
| fd 0/1/2 | stdin / stdout / stderr |
| lowest unused fd | the basis of redirection |
| `dup2(old,new)` | point `new` at `old`'s file |
| TCP | reliable, ordered, byte stream, long-lived |
| UDP | unreliable, unordered, datagrams, fast |
| server fds | one to listen + one per client |
| `htons` | needed for ports (network byte order) |
| DNS | name → IP address |

---
### Related
- **Hub:** [[Linux]]
- **Previous:** [[Linux 03 - Python, Processes and Threads]]
- **See also:** [[Linux 01 - Shell and Bash Scripting]] (shell pipes), [[Docker]] (container networking)
