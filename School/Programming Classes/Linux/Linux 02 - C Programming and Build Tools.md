---
tags:
  - school/linux
aliases:
  - "02_C_Programming_and_Build_Tools"
---
[[Linux]]
# C Programming, Debugging, and Build Tools

Covers: C as "C++ without classes", formatted/file/binary I/O, structs & typedefs, memory management, the build process, gcc options, gdb, and Makefiles (including automatic dependencies).

---

## 1. C vs. C++

C is, roughly, **C++ without classes**.

**What's missing in C:**
- No classes (and structs have **no methods**).
- No `cin`/`cout` — use `printf`/`scanf` and friends.
- No C++ `string` class — only **C strings** (null-terminated `char` arrays).
- No exceptions.
- No pass-by-reference — only **by value** and **by address** (pointers).
- Standard headers use a `.h` extension (`#include <stdio.h>`).

**What's the same:**
- Control structures (`if`, `while`, `for`, `switch`).
- `struct`s (almost — see below).
- Compilation semantics.

**C struct rules to remember:**
- structs have no methods.
- all data members are **public**.
- structs should not have initializers.
- you need the keyword `struct` when referencing a struct's name (unless you `typedef` it — strongly recommended).

---

## 2. Formatted I/O

```c
#include <stdio.h>

printf("format", variables);
printf("%s %d %f\n", cstring, integer, floatvar);

scanf("format", &variables);   // note the & — scanf needs addresses
```

The `scanf` format string should contain **only format specifiers and spaces — no newline.**

### Format specifiers

A specifier can set width, precision, alignment, prefix, etc.

| Specifier | Meaning |
|---|---|
| `%d` | decimal integer |
| `%f` | floating point |
| `%s` | string |
| `%x` / `%X` | hexadecimal |
| `%04X` | 4-character hex, zero-padded |
| `%10.2f` | float in a 10-char-wide field, 2 digits after the decimal (width includes the `.` and the decimals) |
| `%-10s` | left-justified string in a 10-char field |

Example output alignment:
```
value 1:    5.123
value 3: 1234.567
```
produced with something like `printf("value %d: %8.3f\n", n, x);`.

---

## 3. File I/O (stream-based, `FILE *`)

### The classic read loop

```c
FILE *myfile;
char line[100];
myfile = fopen("somefile.txt", "r");
if (myfile != NULL)
{
    fgets(line, sizeof(line), myfile);     // prime the loop
    while (!feof(myfile))
    {
        printf(line);
        fgets(line, sizeof(line), myfile); // update the condition
    }
}
fclose(myfile);
```

**Important pattern note.** A correct `while` loop is:
```
init condition
while (condition) {
    do stuff
    update condition
}
```
A common bug is to put `fgets` *inside* the loop at the top and check `feof` first — that processes one garbage/duplicate line at EOF. The fix (shown above) is to read once **before** the loop, then read again at the **end** of each iteration. `feof()` only becomes true *after* a read fails, so checking it before reading is the subtle trap.

### Core stream functions

```c
FILE *fopen(char *name, char *mode);
int   fclose(FILE *stream);
int   feof(FILE *stream);
char *fgets(char *buff, int size, FILE *stream);
int   getc(FILE *stream);
int   fprintf(FILE *stream, char *format, ...);
int   fscanf(FILE *stream, char *format, ...);
```

Three streams are always open: `stdin`, `stdout`, `stderr`.

**Key identity:**
```c
printf(format, a, b, c);
// is identical to:
fprintf(stdout, format, a, b, c);
```
Same for `scanf` ↔ `fscanf`. **But `gets` and `fgets` behave differently** — prefer `fgets` (it takes a size limit and is safe).

### File modes

| Mode | Meaning |
|---|---|
| `"r"` | read only — file must already exist |
| `"w"` | write only — file created or **overwritten** |
| `"a"` | append — file created or appended to |
| `"r+"` | read/write — positioned at start, must exist |
| `"w+"` | read/write — created or overwritten |
| `"a+"` | read/write — output always goes to the end |

---

## 4. Binary I/O (low-level, file descriptors)

Instead of the `FILE *` stream functions, you can use raw **system calls** that work with integer **file descriptors**.

| Stream (FILE*) | Low-level (fd) |
|---|---|
| `fopen` | `open` |
| `fscanf`/`fread` | `read` |
| `fprintf`/`fwrite` | `write` |
| `fclose` | `close` |

```c
int     open(const char *pathname, int flags, int mode);
ssize_t write(int fd, const void *buf, size_t count);
ssize_t read(int fd, void *buf, size_t count);
int     close(int fd);
```

### File descriptors

The OS keeps a per-process **table of open files**, indexed by a small integer (the file descriptor). The first three are always:

| FD | Stream |
|---|---|
| 0 | stdin |
| 1 | stdout |
| 2 | stderr |

**Opening a file always uses the lowest-numbered unused file descriptor.** (This fact is the key to redirection — see the Files & Pipes notes.)

### Opening for binary access

```c
// read-only
FILE *str1 = fopen(filename, "r");
int   fd1  = open(filename, O_RDONLY);

// write: create, truncate, set permissions
FILE *str2 = fopen(filename, "w");
int   fd2  = open(filename,
                  O_WRONLY | O_CREAT | O_TRUNC,
                  S_IRUSR | S_IWUSR);
```

### Reading/writing raw bytes

```c
bytes = read(fd1, buff, sizeof(buff));
bytes = write(fd2, buff, sizeof(buff));
```

`read`/`write` return the number of bytes transferred.

### Positioning within a binary file

```c
loc = lseek(fd, offset, whence);
```

| `whence` | offset is relative to… |
|---|---|
| `SEEK_SET` | the beginning of the file |
| `SEEK_CUR` | the current position |
| `SEEK_END` | the end of the file |

**Thought questions:**
- *How big is a file?* `lseek(fd, 0, SEEK_END)` returns the offset of the end = the size.
- *How to bump the age of the next struct to be read?* `read` it, modify, `lseek` back by `sizeof(struct)`, then `write` it.

**Bridge to the man pages:** `man 3 printf` for the C library version; `man 2 open` / `man 2 read` for the system calls (section 2 = system calls).

---

## 5. structs and typedefs

### typedef basics

```c
typedef type synonym;

typedef struct {
    int value1;
    int value2;
} mytype_t;        // now use "mytype_t" instead of "struct {...}"
```

### Self-referential structs

A struct that contains a pointer to its own type (the basis of linked lists) needs a **named** (tagged) struct so it can refer to itself before the typedef finishes:

```c
typedef struct list_s        // "list_s" is the struct tag
{
    int data;
    struct list_s *next;     // can use the tag here, mid-definition
} list_t;
```

You can't use the not-yet-defined `list_t` for the `next` pointer, but you *can* use the tag `struct list_s`.

### Command-line arguments

```c
int main(int argc, char **argv)
{
    int ii;
    for (ii = 0; ii < argc; ii++)
        printf("Arg %d %s\n", ii, argv[ii]);
    return 0;
}
```

- `argv` is an **array of C strings**.
- `argc` is the count.
- `argv[0]` is the command name itself; `argv[1]` is the first real argument.

---

## 6. Memory Management

C has **no `new`/`delete`.** Use the C library:

```c
char *str;
str = malloc(50);          // 50 uninitialized bytes
str = realloc(str, 100);   // grow/shrink to 100 bytes (may move the block)
free(str);

str = calloc(1, 50);       // 1 block of 50 bytes, zero-initialized ("cleared")
free(str);
```

| Function | What it does |
|---|---|
| `malloc(n)` | allocate `n` **uninitialized** bytes |
| `calloc(count, size)` | allocate and **zero** `count*size` bytes |
| `realloc(p, n)` | resize a previous allocation |
| `free(p)` | release memory |

### C vs C++ allocation semantics
- `new` = `malloc` + **construct** the object; `malloc` only gets raw memory.
- `delete` = **destruct** the object + `free`; `free` only releases memory.

### The classic `sizeof` pitfall

```c
// RIGHT — buff1 is an array; sizeof gives its real size (100)
char buff1[100];
fgets(buff1, sizeof(buff1), stdin);

// WRONG — buff2 is a pointer; sizeof(buff2) is the pointer size (e.g. 8), NOT 100
char *buff2 = malloc(100);
fgets(buff2, sizeof(buff2), stdin);   // only reads ~8 bytes!
```

`sizeof` on a pointer gives the size of the *pointer*, not the buffer it points to. For malloc'd buffers, track the length yourself.

### Checking for leaks — valgrind

```bash
valgrind <valgrind options> myprog <myprog options>
```
Reports memory leaks and invalid accesses. Run it on every program that allocates memory.

---

## 7. public vs. private in C

C has no access keywords, but the **header/source split** plus `static` gives you encapsulation.

- Anything declared in a **header file** (`.h`) is effectively **public**.
- Anything declared in a **`.c` file** is effectively **private** to that file.
- Use **`static`** on file-scope functions/variables to keep them private (file-local).
- Keep as many implementation details private as possible. For a linked list, the *node* type usually does **not** need to be public — only the list interface does.

### Common linked-list structs

```c
typedef struct node_s
{
    int value;
    struct node_s *prev;
    struct node_s *next;
} node_t;

typedef struct list_s
{
    int count;
    node_t *first;
    node_t *last;
} list_t;
```

### Opaque pointers — hiding the implementation entirely

The public header exposes a type the caller can hold but **cannot inspect**:

```c
// public interface (header)
typedef void* list_t;
list_t List_Init();
int    List_Insert(list_t list, int value);
```

The implementation casts the opaque pointer back to the real type:

```c
// private implementation (.c file)
typedef struct { ... } my_list_t;

list_t List_Init()
{
    my_list_t *list = malloc(sizeof(my_list_t));
    ...
    return list;
}

int List_Insert(list_t l, int value)
{
    my_list_t *list = (my_list_t*)l;   // C-style cast back to the real type
    ...
}
```

The public never learns the layout of `my_list_t`. Note the pointer notation disappears from the public API.

---

## 8. The Build Process

Going from source to executable has two phases: **compile** each `.c` into an object file `.o`, then **link** the objects into an executable.

```
file1.c ── compile ──> file1.o ┐
file2.c ── compile ──> file2.o │
file3.c ── compile ──> file3.o ├─ link ─> file (executable)
file4.c ── compile ──> file4.o ┘
```

```bash
gcc -c file1.c              # compile only -> file1.o
gcc -c file2.c
gcc -c file3.c
gcc -c file4.c
gcc file1.o file2.o file3.o file4.o -o file   # link -> executable "file"
```

**File extension conventions:**
- C source: `.c`
- header: `.h`
- object file: `.o` (compiled but not yet linked machine code)
- executable: **no extension** (by convention on Linux)

### Useful gcc options

| Option | Meaning |
|---|---|
| `-c` | compile but **don't link** (produce a `.o`) |
| `-Wall` | enable **all** warnings ("whine about everything") — **required for all labs** |
| `-o name` | name the output |
| `-g` | include **debug** information (needed for gdb) |
| `-O0` | "oh-zero": optimizer **off** (best for debugging) |
| `-O1` | minimal optimization |
| `-O3` | maximum optimization |
| `-std=c99` | choose the language standard (c99, c11, c17, …) |
| `-MM` | output make **dependencies** (see Makefiles) |

Rule for labs: compile with `-Wall`, produce **no warnings or errors**, and `-g` with `-O0` or `-O1` is highly recommended.

---

## 9. gdb — the GNU Debugger

A command-line debugger that's as capable as Visual Studio's — just not graphical. Worth learning thoroughly; it pays off across many courses and on the job.

### Getting started

```bash
gcc -g program.c -o program     # compile with -g (and -O0/-O1 recommended)
gdb program
```

Inside gdb:
```
br main                # set a breakpoint at main
run <command line args>
quit
```

### Essential commands

| Command | Action |
|---|---|
| `br <loc>` | set a **breakpoint** (can be made conditional) |
| `c` | **continue** to the next breakpoint |
| `n` | **next** — step **over** a function call |
| `s` | **step** — step **into** a function call |
| `p <var>` | **print** a variable's value |
| `bt` | **backtrace** — print the call stack |
| `up` | move **up** one stack frame (toward callers) |
| `down` | move **down** one stack frame |
| `l` | **list** source near the current location |
| `l <n>` | list source near line `<n>` |
| `q` | quit |

### "Automatic" make defaults

Putting these in `~/.bashrc` lets `make` build single files without an explicit Makefile, using your preferred flags:

```bash
export CC="gcc"
export CFLAGS="-g -Wall -O0"
```

---

## 10. Makefiles

`make` is a program that uses **recipes** to build things — most commonly programs. It only rebuilds what has actually changed.

### Recipe (rule) format

```
target: dependency_1 dependency_2
<TAB>command_1
<TAB>command_2
```

Read it as: *"To make **target**, which depends on these **dependencies**, run these **commands**. Rebuild target if any dependency is newer than it."* Commands **must be indented with a hard TAB**, not spaces.

### Variables and line continuation

```make
NAME  = def
NAME2 = part1 \
        part2 \
        part3

target: dependency1 dependency2
	command1 $(NAME)
	command2 $(NAME) $(NAME2)
```

- Define a variable with `NAME = value`; reference it with `$(NAME)`.
- `\` at end of line is the **line-continuation** character.
- Use **hard tabs** to indent commands.

### Conventions

```make
CFLAGS = -Wall -g -O0
OBJS = this.o \
       that.o

all: exe

clean:
	rm -f $(OBJS)
	rm -f exe
```

Rules/conventions for this style of Makefile:
1. If you don't name a target on the command line, make builds the **first** target in the file.
2. The first target is usually called `all` and builds everything.
3. Object files are collected in `OBJS`, one per line with continuation characters.
4. There should be a `clean` target that undoes everything make produced.
5. The default Makefile name is `makefile` or `Makefile`.

### Sample targets

```make
obj1.o: obj1.c other.h
	gcc $(CFLAGS) -c obj1.c -o obj1.o

exe: $(OBJS)
	gcc $(OBJS) -o exe
```

`obj1.o` depends on its source **and** the header it includes — if `other.h` changes, `obj1.o` is rebuilt.

### Automatic variables

Inside a recipe, make defines these shortcuts:

| Variable | Meaning |
|---|---|
| `$@` | the name of the **target** |
| `$<` | the name of the **first** prerequisite |
| `$?` | the names of **all prerequisites newer than the target** |
| `$*` | the **stem** of an implicit rule (target name minus its suffix) |

Example using them:
```make
.c.o:
	gcc $(CFLAGS) $? -o $@
```

### Implicit rules

make already knows how to:
- turn `.c` into `.o` or an executable,
- turn `.cpp` into `.o` or an executable,
- and various other language conversions.

It also defines standard variables you can override:
```make
CC = gcc
CFLAGS = -Wall -g -O0
# LDFLAGS is used when creating executables from object files
```

### Rules required for this class

- Provide both an `all` and a `clean` target; `all` is the first target.
- Always compile with `-Wall`; compilation must produce **no warnings or errors**.
- `-g` plus `-O0` or `-O1` highly recommended.
- **All dependencies must be specified.**

### Practice example — three-file project

For `main.c`, `funcs.c`, `utils.c` producing an executable:

```make
CC = gcc
CFLAGS = -Wall -g -O0
OBJS = main.o \
       funcs.o \
       utils.o

all: program

program: $(OBJS)
	$(CC) $(OBJS) -o program

main.o: main.c
	$(CC) $(CFLAGS) -c main.c -o main.o

funcs.o: funcs.c
	$(CC) $(CFLAGS) -c funcs.c -o funcs.o

utils.o: utils.c
	$(CC) $(CFLAGS) -c utils.c -o utils.o

clean:
	rm -f $(OBJS)
	rm -f program
```

---

## 11. Automatic make Dependencies

Hand-maintaining dependency lines (which `.o` depends on which `.h`) is tedious and error-prone — get them wrong and your project won't rebuild correctly. **make can generate them for you** using `gcc -MM`.

`gcc -MM file.c` prints a make rule listing the headers `file.c` depends on. Capture that into a file and `include` it.

### Full pattern

```make
CC = gcc
OBJS = main.o \
       foo.o \
       bar.o \
       grump.o

SOURCES = main.c \
          foo.c \
          bar.c \
          grump.c

INCLUDES = item1.h \
           item2.h \
           item3.h \
           item4.h \
           grump.h

.PHONY: all clean depend

all: main

clean:
	rm -f main
	rm -f $(OBJS)
	rm -f depend.mk

depend: depend.mk

depend.mk: $(SOURCES) $(INCLUDES)
	gcc -MM $(SOURCES) > depend.mk

include depend.mk

main: $(OBJS)
	gcc $(LDFLAGS) $(OBJS) -o main
```

How it works:
- `depend.mk` is regenerated (via `gcc -MM`) whenever any source or header changes.
- `include depend.mk` pulls those auto-generated dependency rules into the Makefile.
- `.PHONY` marks targets (`all`, `clean`, `depend`) that aren't real files, so make never confuses them with same-named files.

---

## 12. Quick Reference

```c
/* I/O */
printf("%-10s %8.3f\n", name, value);
fgets(buf, sizeof(buf), stdin);        /* array: sizeof works */
FILE *f = fopen("file","r"); /* "r" "w" "a" "r+" "w+" "a+" */

/* low-level / binary */
int fd = open(path, O_RDONLY);
read(fd, buf, sizeof(buf));  write(fd, buf, n);  lseek(fd, 0, SEEK_END);

/* memory */
p = malloc(n); p = realloc(p, m); p = calloc(c, sz); free(p);
```

```bash
# build
gcc -c file.c                  # compile only
gcc -Wall -g -O0 a.o b.o -o exe

# debug
gcc -g prog.c -o prog ; gdb prog
# (gdb)  br main ; run ; n ; s ; p var ; bt ; c ; q
valgrind ./prog                # leak check

# make
make            # builds first target
make clean
gcc -MM *.c     # generate dependencies
```

---
### Related
- **Hub:** [[Linux]]
- **Previous:** [[Linux 01 - Shell and Bash Scripting]] · **Next:** [[Linux 03 - Python, Processes and Threads]]
