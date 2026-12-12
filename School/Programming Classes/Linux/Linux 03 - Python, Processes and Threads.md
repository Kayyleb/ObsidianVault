---
tags:
  - school/linux
aliases:
  - "03_Python_Processes_and_Threads"
---
[[Linux]]
# Python, Processes, Threads, and Building a Shell

Covers: Python basics, running subprocesses from Python, POSIX threads (pthreads), race conditions and locking, thread performance, and writing a Unix shell in C (fork/exec/wait).

---

## PART 1 — Python

### 1.1 What Python is

- A **scripting language** like Perl or PHP — a compromise between shell scripts and C/C++/Java.
- **Interpreted**, not (normally) compiled.
- **Dynamically typed** — variables take whatever type you assign; no declarations.
- **Object oriented.**
- Created by Guido van Rossum (late 1980s) as a replacement for ABC. Use **Python 3** (the class server runs 3.6.8); avoid Python 2.

### 1.2 The interpreter (REPL)

Start it by typing `python` (or `python3`). You get a `>>>` prompt — the **REPL** (Read-Evaluate-Print Loop). Exit with `exit()` (parentheses required) or **Ctrl-D**.

You can type expressions and get immediate results:
```python
>>> 7 * 21
147
>>> 19 / 3        # Python 3 -> float by default
6.333333333333
>>> 19 // 3       # floor division -> 6
```

### 1.3 Operators

**Arithmetic:** `+  -  *  /  %  **` (exponent) `//` (floor division).
Note Python 3: `/` is floating point even with two ints; `//` is integer/floor division.

**Comparison:** `==  !=  >  <  >=  <=`. (`<>` existed in Python 2, removed in 3.)

**Assignment:** `=  +=  -=  *=  /=  %=  **=  //=`.

**Bitwise:** `&  |  ^  ~  <<  >>`.

**Logical / identity:** `and`, `or`, `not`; `is`, `is not` (test whether two names point to the **same object**).

**Built-in constants:** `True`, `False`, `None` (`None` represents the absence of a value).

### 1.4 Variables and types

No declarations; a variable's type is whatever you last assigned. The same name can change type.
```python
a = 7
b = 9.0
c = 'a string'
d = "double-quoted string"
a = b = 7        # multiple assignment
c = 7            # c was a string, now it's an int — legal
```

### 1.5 Strings

```python
s = "this " + "is " + "concatenation"   # + concatenates
s = "this " "is " "also a concatenation" # adjacent literals join (literals only)

# multi-line literals:
s = '''this string
spans lines'''                          # triple quotes, no continuation char needed
```

**Indexing & slicing** (0-based, just like C):
```python
a = 'this is a string'
a[0]      # 't'
a[5]      # 'i'
len(a)    # 16

a[0:6]    # 'this i'  -> from index 0 up to BUT NOT INCLUDING index 6
a[3:9]    # 's is a'
a[:6]     # omit start -> from 0
a[6:]     # omit end   -> to the end
a[-2]     # 'n'  -> second-to-last char
a[-2:]    # 'ng' -> last two
a[:-2]    # everything except the last two
```
The second slice number is an **index, not a length** — the slice stops *before* it.

**Strings are immutable:** `a[0] = 'x'` raises `TypeError`. You cannot change a character or a slice in place.

### 1.6 Lists

Ordered, mutable, mixed-type:
```python
a = ["burrito", 'taco', 100, 1234.0]   # types can be mixed
a[0]        # 'burrito'
a[1:]       # slicing works like strings

a += ["hamburger"]   # append one element (note the brackets)
a += "hamburger"     # WRONG-ish: extends with each character 'h','a','m',...

a += [[4, 5, 6, 7]]  # nest a list inside a list
a[4]                 # [4, 5, 6, 7]

a[0] = 'deli mustard'  # lists ARE mutable (unlike strings)
```

**Common list methods:**

| Method | Description |
|---|---|
| `list.append(x)` | add `x` to the end |
| `list.insert(i, x)` | insert `x` at position `i` |
| `list.remove(x)` | remove first item equal to `x` (error if none) |
| `list.pop([i])` | remove & return item at `i` (last if omitted) |
| `list.index(x)` | position of first item equal to `x` |
| `list.count(x)` | how many times `x` appears |
| `list.sort([f])` | sort in place (numbers before strings) |
| `list.reverse()` | reverse in place |

### 1.7 Dictionaries

Unordered key→value pairs; keys must be unique:
```python
d = {'one': 1, 'two': 2, 'three': 3, 'four': 4}
d['three']        # 3
d['five'] = 5     # add a pair
del d['two']      # remove a pair

list(d.keys())    # wrap in list() in Python 3 (keys()/values() return views)
list(d.values())

'three' in d      # True   — membership test
d['zero']         # KeyError if missing (use "in" to check first)
```

### 1.8 Control flow

**if / elif / else** — note the **colons** and that **indentation defines blocks** (Python has no switch/case):
```python
x = 5
if x < 0:
    print('negative')
elif x == 0:
    print('zero')
else:
    print('positive')
```

**while:**
```python
a, b = 0, 1
while b < 10:
    print(b)
    a, b = b, a + b      # tuple (simultaneous) assignment
```

**range()** (Python 3 returns a range object, not a list):
```python
range(10)          # 0..9
range(3, 15)       # 3..14  (stops before 15)
range(3, 60, 17)   # 3, 20, 37, 54  (start, end, step)
range(-10, -20, -1)# counts down
range(-10)         # empty
```

**for:**
```python
for i in range(5):
    print(i)

for item in ["one", "two", "three"]:
    print(item, len(item))
```

**Loop control:**
- `break` — exit the loop entirely.
- `continue` — jump back to the top of the loop for the next iteration.
- `pass` — do nothing (a placeholder where a statement is syntactically required).

### 1.9 Input / output

- **Python 3 `input("prompt")`** returns what the user typed as a **string** (it behaves like Python 2's `raw_input`; `raw_input` is gone in 3).
- **`print(...)`** is a **function** in Python 3 — arguments go in parentheses.
```python
print("This is a %s formatted string" % str_var)
print("a number: %2d" % value)
```

### 1.10 Functions

```python
def add(x, y):
    return x + y

add(4, 3)
```
- No return type is declared; parameter types aren't declared.
- **Every function returns a value** — `None` if you don't `return` one.

Default arguments and recursion:
```python
def factorial_iter(x=None):
    if x is None:
        print("you must supply an argument value")
        return 0
    ans = 1
    for i in range(2, x + 1):
        ans = ans * i
    return ans

def factorial_recur(x):
    if x == 0:
        return 1
    return x * factorial_recur(x - 1)
```

**Multiple return values** (returns a tuple):
```python
def func():
    return 42, "stuff"

number, text = func()
```

### 1.11 Modules, main, and style

```python
import subprocess   # spawn new processes
import os           # OS-dependent functionality
import time         # time functions
import sys          # argv, etc.
```

A module is a Python file of definitions. To make code run only when the file is executed directly (not imported):
```python
def func():
    print("stuff")

if __name__ == '__main__':
    print("Running main code")
```
When run as `python3 file.py`, Python sets the variable `__name__` to `"__main__"`.

**Command-line args:** `sys.argv` — `sys.argv[0]` is the script name, `sys.argv[1]` the first argument.

**Exception handling:**
```python
while True:
    try:
        x = int(input("Please enter a number: "))
        break
    except ValueError:
        print("That was not a valid number. Try again...")
```

**Pythonic style:** 4-space indentation (no hard tabs), lines ≤ 79 chars, blank lines between functions/classes, docstrings, spaces around operators and after commas, `CamelCase` for classes, `lower_case_with_underscores` for functions.

**File I/O:**
```python
f = open(file_name, access_mode)
f.read([size])     # read a chunk, return a string
f.readline()       # one line (keeps the trailing \n)
f.readlines()      # list of all lines
f.write(str)       # write; returns None; does NOT add a newline
f.close()
```

---

## PART 2 — Running Processes from Python

### 2.1 The `subprocess` module

Run an external command and capture its output:
```python
import subprocess

result = subprocess.run(['ls', '-l'],
                        stdout=subprocess.PIPE)
data  = bytes.decode(result.stdout)   # bytes -> str
lines = data.split('\n')
```
- The command is given as a **list** of arguments (`['ls', '-l']`).
- `stdout=subprocess.PIPE` captures the output instead of letting it go to the terminal.
- `result.stdout` is **bytes**; decode it to a string before splitting.

### 2.2 Workflow advice

- Read the docs when unsure.
- **Experiment** by typing directly into the REPL.
- Test: do valid inputs give valid outputs, and do invalid inputs fail gracefully?

Typical exercises: print all command-line args; count words per line of `ps -ef` output; print details about processes owned by a given user (filter `ps -ef` lines by a username prefix).

---

## PART 3 — Threading (pthreads)

### 3.1 Why thread?

Three reasons (a recurring theme):
1. **Programmer's convenience** — some problems are naturally expressed as concurrent tasks.
2. **Response time** — keep a GUI event loop or a server responsive while work happens.
3. **Performance** — do work in parallel on multiple cores.

### 3.2 The core API

Compile and link with **`-pthread`**.

```c
#include <pthread.h>

int pthread_create(pthread_t *thread,
                   const pthread_attr_t *attr,
                   void *(*start_routine)(void *),
                   void *arg);

int pthread_join(pthread_t thread, void **retval);
int pthread_detach(pthread_t thread);
```

- `pthread_create` starts a new thread running `start_routine(arg)`.
- The thread function has the signature `void *func(void *param)`.
- `pthread_join` **waits** for a thread to finish (and collects its return value).
- `pthread_detach` says "I won't wait for this thread; clean it up automatically when it ends."

### 3.3 Basic example

```c
void *func(void *param);
pthread_t pid;
int status;
void *result;

status = pthread_create(&pid, NULL, func, NULL);
status = pthread_join(pid, &result);
// or, instead of joining:
status = pthread_detach(pid);
```

### 3.4 Two common patterns

**Pattern 1 — fork a batch, then wait for all (compute-driven):**
```c
for (int ii = 0; ii < n_threads; ii++)
    pthread_create(...);
for (int ii = 0; ii < n_threads; ii++)
    pthread_join(...);
```

**Pattern 2 — one thread per incoming request (server):**
```c
while (!done)
{
    request = get_request_from_client();
    pthread_create(... request ...);
    pthread_detach(...);          // never need to join; let it clean up
}
```

### 3.5 Passing parameters to a thread function

The argument is a `void *` (an **opaque pointer**); cast it back inside the function:
```c
typedef struct { int a; int b; } my_struct;

void *func(void *p)
{
    my_struct *param = (my_struct*)p;
    ...
}

my_struct data = {...};
pthread_create(&pid, NULL, func, &data);
```

### 3.6 The classic parameter-passing bug

```c
// BROKEN: all threads share ONE struct that the loop keeps overwriting
someStruct params = {...};
for (int ii = 0; ii < num_threads; ii++)
{
    params.thread_number = ii;            // overwrites before threads read it
    pthread_create(&tid, NULL, func, &params);
}
```
Every thread receives a pointer to the **same** `params`, and the loop mutates it underneath them — a data race on the argument itself. Two fixes:

**Fix A — allocate a fresh struct per thread:**
```c
someStruct *params;
for (int ii = 0; ii < num_threads; ii++)
{
    params = malloc(sizeof(someStruct));   // note: no "&", params is already a pointer
    params->stuff = values;
    params->thread_number = ii;
    pthread_create(&tid, NULL, func, params);
}
// Question: who frees params? -> typically the thread frees its own struct.
```

**Fix B — an array of structs, one slot per thread:**
```c
someStruct params[num_threads];
for (int ii = 0; ii < num_threads; ii++)
{
    params[ii].stuff = values;
    params[ii].thread_number = ii;
    pthread_create(&tid, NULL, func, &params[ii]);  // distinct slot per thread
}
```

### 3.7 Threads vs. processes

- **Virtual memory:** threads in one process **share** the same address space (same globals, same heap). Separate processes do not.
- Because they share memory, threads are exposed to **data races**.

### 3.8 Race conditions

A **race condition**: multiple threads access the same data at the same time, and **at least one access is a write**.

Analogy: everyone can *read* a web page at once safely; but if someone is *editing* the HTML while others read, you get inconsistency.

The `++` operator is three steps and therefore racy:
1. **read** the value,
2. **increment** it,
3. **write** it back.

If two threads interleave those steps, an update can be lost.

Example of shared data without protection (also illustrates the "board/paper" analogy — read value, copy it, add one, write it back; if everyone does this at once, updates collide):
```c
static int some_value = 0;

void *thread_1(void *arg) { while ( some_value) { do_something();      } return NULL; }
void *thread_2(void *arg) { while (!some_value) { do_something_else(); } return NULL; }
```

### 3.9 Locking (mutexes)

A **lock / mutex** lets threads take turns. Analogy: you may only touch the shared number while holding the single eraser.

```c
int pthread_mutex_lock(pthread_mutex_t *mutex);
int pthread_mutex_unlock(pthread_mutex_t *mutex);
int pthread_mutex_init(pthread_mutex_t *restrict mutex,
                       const pthread_mutexattr_t *restrict attr);
int pthread_mutex_destroy(pthread_mutex_t *mutex);

pthread_mutex_t mutex = PTHREAD_MUTEX_INITIALIZER;   // static initializer
```

Semantics:
- Returning from `lock()` means **you now hold** the lock ("you got the eraser").
- `unlock()` releases it.
- If you call `lock()` while another thread holds it, you **block** until it's free.

**Important caveat:** locks don't actually *lock the data*. They work only if **everyone agrees** to acquire the lock before touching the shared data — a "gentleman's agreement." A thread that ignores the lock can still corrupt the data.

### 3.10 Monitors

A **monitor** is a bundle of data + the code that touches it, all protected by one lock. Every public operation locks on entry and unlocks on exit:

```c
// counter.h  (public interface)
int get_value();
int increment();
int decrement();
```
```c
// implementation
static int g_value = 0;
static pthread_mutex_t g_lock = PTHREAD_MUTEX_INITIALIZER;

int get_value()
{
    int value;
    pthread_mutex_lock(&g_lock);
    value = g_value;
    pthread_mutex_unlock(&g_lock);
    return value;
}
// increment(), decrement() follow the same lock/.../unlock shape
```

### 3.11 Deadlock

**Deadlock** — two (or more) threads each hold a lock the other needs, so both wait forever:
```
Thread 1        Thread 2
lock(A)         lock(B)
lock(B)  <--->  lock(A)     // each waits on what the other holds
```
Avoid it by always acquiring locks in a **consistent global order**.

**Self-deadlock** — a single thread locks the same (non-recursive) mutex twice:
```c
lock(A);
lock(A);   // blocks forever on yourself
```
There is a *recursive* lock that permits this, but if you think you need one, the standard advice is: you're wrong — **refactor** instead.

### 3.12 Lab note

A typical lab: make your **linked list thread-safe** by adding a mutex and locking around every operation. Deliverables must include **all files needed to build**, and must implement the **entire** specified interface exactly as given.

---

## PART 4 — Thread Performance

### 4.1 Serial vs. parallel parts

To reason about speedup, split the work:

| Serial part (one at a time) | Parallel part (truly concurrent) |
|---|---|
| starting threads | work done by threads **while not holding a lock** |
| acquiring the lock | |
| anything done **while holding a lock** | |

Only the parallel part benefits from more cores. Time spent starting threads, acquiring locks, or inside critical sections is effectively serial and limits your speedup (the intuition behind Amdahl's Law).

### 4.2 Example: a thread-safe linked list

- **Parallel part:** the artificial `delay` each thread does outside the lock.
- **Serial part:** the locked list operations (insert/search) — only one thread can be inside at a time.
- `Insert_In_Order` is **O(N²)** overall when inserting N items in order (each insert walks the list, O(N), done N times). You'd measure this by timing inserts as N grows.

### 4.3 Measuring scalability

Have the program print machine-readable results, then collect many runs into a data file:
```c
printf("Result: %d threads %d items %f seconds\n",
       n_threads, n_items, elapsed);
```
```bash
listtest params >  time.dat
listtest params >> time.dat        # append more runs
listtest params >> time.dat
grep "Result:" time.dat > data     # pull just the result lines for plotting
```
Vary the number of threads, the item count, and the delay value, and watch how runtime changes to characterize scalability.

---

## PART 5 — Writing a Shell Program (in C)

A shell reads command lines and runs them. Goal: support **internal** (built-in) commands, **external** commands (any executable), input/output **redirection**, and **pipes**.

### 5.1 Capabilities to build

- **Internal commands:** built into the shell executable itself (e.g. `exit`, `cd`).
- **External commands:** any accessible executable; each runs in a **separate process**.
- Redirect input/output; pipe commands together.

### 5.2 General outline

```c
while (fgets(line, sizeof(line), stdin) != NULL)
{
    if (internal command)
        call function;
    else
    {
        fork();   // create a new process
        exec();   // run the command in the child
        wait();   // parent waits for it to finish
    }
}
```

### 5.3 Parsing the line with strtok()

`strtok` splits a string into tokens on delimiter characters:
```c
char *first_word = strtok(line, DELIMS);   // DELIMS e.g. " \t\n"
char *next_word  = strtok(NULL, DELIMS);   // pass NULL to continue the SAME string
// strtok returns NULL when there are no more tokens
```
First call takes the string; subsequent calls pass `NULL`. Returns `NULL` at end of line.

Warm-up exercise: read a line, print one word per line until EOF.

### 5.4 Dispatching internal commands

```c
while (fgets(line, sizeof(line), stdin) != NULL)
{
    command = strtok(line, DELIMS);
    if (strcmp(command, "hello") == 0)
        do_hello();
    else if (strcmp(command, "exit") == 0)
        do_exit();
    else
        run_external(command);
}
```

**`strcmp` notes:** it returns the difference of the first differing characters (`string1[i] - string2[i]`); **0 means equal**. The sign lets you sort.

Typical milestone: implement `hello` (prints a greeting) and `exit` (cleanly leaves the shell); anything else prints "Command not found".

### 5.5 fork() — creating a process

`fork()` duplicates the current process. It returns **twice**:
- in the **child**, it returns **0**;
- in the **parent**, it returns the child's **PID**;
- on failure, it returns **-1**.

**The cardinal rule:** it must be **impossible for the child to return back to the `fgets()` loop** — otherwise the child becomes a second shell reading input. Every control path in the child must end in `exec` or `exit`.

```c
pid = fork();
if (pid == 0)
{
    // child
    do_stuff();
    fprintf(stderr, "Something terrible happened\n");
    exit(1);                 // child MUST exit on every path
}
// parent continues here
```

Debugging tip from the slides: temporarily turn your `while (fgets(...))` into `if (fgets(...))` so the shell handles one line and stops — easier to test the fork/exec/wait logic.

### 5.6 wait() and zombies

The parent calls `wait()` (see `man 3 wait`) to wait for the child and collect its exit status.

A **zombie** is a process that has finished but whose parent **hasn't `wait()`ed** for it. Zombies hold a slot in the process table and can linger a long time. They're undesirable; if the parent dies, PID 1 (init) adopts and reaps them.

### 5.7 exec() — replacing the child with a new program

`exec()` **replaces** the current process image with a new program. The whole family:

| Function | Args style | Uses PATH? | Environment |
|---|---|---|---|
| `execl` | **l**ist of args | no (full path) | inherited |
| `execlp` | list of args | **yes** | inherited |
| `execle` | list of args | no | **explicit** `envp` |
| `execv` | **v**ector (array) of args | no (full path) | inherited |
| `execvp` | array of args | **yes** | inherited |
| `execvpe`| array of args | yes | explicit `envp` |

Signatures:
```c
int execl (const char *path, const char *arg, ... /* NULL */);
int execlp(const char *file, const char *arg, ... /* NULL */);
int execle(const char *path, const char *arg, ... /* NULL */, char *const envp[]);
int execv (const char *path, char *const argv[]);
int execvp(const char *file, char *const argv[]);
int execvpe(const char *file, char *const argv[], char *const envp[]);
```

**Mnemonics:** `l` = pass args as a **list** in the call; `v` = pass args as a **vector/array**; `p` = search the **PATH** so you give just the program name, not a full path; `e` = supply an explicit **environment**.

Examples:
```c
execl("/bin/ls", "ls", "-l", NULL);   // full path required
execlp("ls",     "ls", "-l", NULL);   // PATH finds ls; first arg is still the name
```

**Conventions / gotchas:**
- `arg0` should be the command **name** (convention, not enforced) — *not* a full path.
- Both the list form and the array form must **end in `NULL`** — forgetting it is a classic bug.
- `exec` only returns if it **failed** (so code after a successful `exec` never runs).

### 5.8 Where external commands live, and how to find them

External programs sit in directories like:
```
/usr/share/Modules/bin
/usr/local/bin
/usr/bin
/usr/local/sbin
/usr/sbin
```
Rather than search these yourself, use the **`p`** versions of `exec` (`execvp`, `execlp`), which consult the **PATH** environment variable for you.

### 5.9 Variable-length argument lists

`execl` and `printf` use C's varargs (`...`):
```c
int printf(const char *format, ...);
int execl(const char *path, const char *arg, ...);
```
The first fixed argument tells the function how to find the rest: `printf` parses the format string for `%` specifiers; `execl` reads arguments until it hits the terminating `NULL`. That's why the `NULL` sentinel is mandatory.

### 5.10 Running an arbitrary user command

When the user types `cmd> stuff a b c d e f g`, you don't know how many args there are at compile time — so the **array** form (`execvp`) is easiest: build an `argv[]` array from the parsed tokens (terminated by `NULL`) and hand it to `execvp`. This mirrors `int main(int argc, char **argv)` — that's exactly where a program's own `argv` comes from.

### 5.11 Putting it together

```c
if (fgets(line, sizeof(line), stdin) != NULL)   // (while in the real shell)
{
    command = strtok(line, DELIMS);
    // ... build argv[] from strtok tokens, NULL-terminated ...

    pid = fork();
    if (pid == 0)
    {
        // child: never returns to fgets
        execvp(argv[0], argv);
        fprintf(stderr, "Command not found\n");
        exit(1);
    }
    else
    {
        wait(NULL);   // parent waits for the child
    }
}
```

---

## Quick Reference

```c
/* threads — link with -pthread */
pthread_create(&tid, NULL, func, arg);   /* func: void *func(void *) */
pthread_join(tid, &result);              /* or pthread_detach(tid); */
pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;
pthread_mutex_lock(&m);  /* ...critical section... */  pthread_mutex_unlock(&m);

/* processes / shell */
pid = fork();            /* 0 in child, child-PID in parent, -1 on error */
if (pid == 0) { execvp(argv[0], argv); exit(1); }   /* child never returns */
else          { wait(NULL); }                       /* parent reaps child  */
char *tok = strtok(line, " \t\n"); tok = strtok(NULL, " \t\n");
```

---
### Related
- **Hub:** [[Linux]]
- **Previous:** [[Linux 02 - C Programming and Build Tools]] · **Next:** [[Linux 04 - Files, Pipes and Networking]]
- **See also:** [[Linux 02 - C Programming and Build Tools]] (C and build tools)
