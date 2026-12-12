---
tags:
  - school/linux
aliases:
  - "01_Shell_and_Linux"
---
[[Linux]]
# Shell, Linux, and Bash Scripting

Covers: the Linux environment, the file system, basic commands, the shell, file permissions, pipes/redirection, and full bash scripting.

---

## 1. The Linux Environment

When you connect to a Linux server (e.g. `unix.cset.oit.edu`) from a Windows or Mac machine, you are working **on the server**, not on your local computer.

- The terminal window is a *window into* the remote Linux machine.
- Everything you type runs on the server. Your local OS is (almost) irrelevant.
- No drag-and-drop, no Windows Explorer view, (almost) no mouse — **everything is done with typed commands**.
- The server keeps your files persistently; it doesn't reset on reboot and rarely reboots.

**Tools to connect:**
- **PuTTY** (Windows): an SSH client. Macs/Linux don't need it — just run `ssh username@unix.cset.oit.edu` from a terminal.
- **FileZilla** (client, not server): a graphical SFTP tool to transfer files between your machine and the server.
- On Windows you can export PuTTY settings to a `.reg` file:
  `reg export HKEY_CURRENT_USER\Software\Simontatham putty.reg`

**Key philosophy:** *Learn the tools.* Time spent learning the editor, the shell, and the command set is repaid many times over. Employers expect fluency.

---

## 2. The Linux File System

### Windows vs. Linux paths

| | Windows | Linux |
|---|---|---|
| Path form | `drive:\dir\dir\name.ext` | `/dir/dir/dir/name` |
| Drives | explicit (`C:`, `D:`) | hidden / unified under `/` |
| Extensions | meaningful to the OS | **convention only** — the OS doesn't care |

The Linux file system is a single **tree** rooted at `/`. There are no drive letters; everything hangs off the root.

### Everything is a file

In Linux, almost everything is represented as a file:
- conventional files
- directories
- devices (e.g. `/dev/...`)
- sockets, pipes, etc.

Each file has: a **location**, a **name**, an **owner**, and a **mode** (permissions).

### Filenames

Linux technically allows spaces and special characters in filenames (they're just C strings/byte sequences). **Don't do it.** Spaces and special characters make files painful to work with on the command line. Stick to letters, digits, `_`, `-`, and `.`.

### Absolute vs. relative paths

- **Absolute** path starts at root: `/home2/philip.howard/classes`
- **Relative** path starts from your current directory: `home2/philip.howard/classes` or `this/that/other`

Special path symbols:

| Symbol | Meaning |
|---|---|
| `.` | the current directory |
| `..` | the parent directory |
| `../something` | sibling via parent |
| `../../something` | two levels up |
| `~` | **your** home directory |
| `~philip.howard` | the home directory of user `philip.howard` |
| `~/something` | `something` inside your home directory |

Quick reading exercise — directory or file? The path syntax alone doesn't tell you; only the file system knows. `~`, `~some.user`, `/home2/some.user`, `.`, `..`, `../someDir` are typically directories; whether a given name is a file or directory depends on what was created.

---

## 3. Basic Commands

| Command | Mnemonic | What it does |
|---|---|---|
| `ls` | LiSt | list files in current directory |
| `ls -a` | All | include hidden files (those starting with `.`) |
| `ls -l` | Long | detailed listing (permissions, owner, size, date) |
| `ls -al` / `ls -la` | — | long listing **including** hidden files |
| `cd dir` | Change Directory | move into `dir` |
| `cd` (alone) | — | go to your home directory |
| `pwd` | Print Working Directory | show where you are |
| `mkdir name` | MaKe DIRectory | create a directory |
| `cp from to` | CoPy | copy a file |
| `mv from to` | MoVe | move/rename a file |
| `rm file` | ReMove | **delete** a file (no undo, no trash) |
| `cat file` | conCATenate | dump a file's contents to the screen |
| `vi file` | — | edit a file with the vi/vim editor |

**Danger:** `rm` deletes permanently. There is no recycle bin. Likewise `gcc hello.c -o hello.c` would overwrite your *source* file with the compiled output — unrecoverable.

A useful config step: `cp ~philip.howard/.vimrc .` copies a vim config file (note the leading `.` and the trailing `.` meaning "into the current directory"). Files starting with `.` are "hidden" / config files (e.g. `.bashrc`, `.bash_profile`, `.vimrc`).

---

## 4. The vi / vim Editor

vi has two main modes. The single biggest source of confusion for beginners is *which mode you're in*.

- **Command mode** — keystrokes are commands. This is the default; stay here unless actively typing text.
- **Insert mode** — keystrokes are inserted as text.

| Key (in command mode) | Action |
|---|---|
| `i` | enter **i**nsert mode |
| `<Esc>` | return to command mode |
| `:w` | **w**rite (save) |
| `:q` | **q**uit |
| `:wq` | write then quit |

Rule of thumb: hit `<Esc>` whenever you're unsure — it always returns you to command mode.

---

## 5. The Shell

A **shell** is a program that reads commands and runs them. **A command is just an executable program.** Built-ins aside, when you type a command the shell finds and runs a program of that name.

### Compiling and running your first program

```bash
gcc hello.c          # compiles to default executable name: a.out
ls                   # see the new a.out
./a.out              # run it
```

Why `./`? The shell, by default, assumes a *user* (not a *developer*) and looks for commands in a list of standard directories (the **PATH**) — not the current directory. `./a.out` explicitly says "run the program named `a.out` *in this directory*." You can configure things later so `./` isn't needed for your own programs.

```bash
gcc hello.c -o hello   # -o names the output "hello" instead of a.out
rm a.out               # remove the default-named executable
```

### Shell configuration & important files

| File / variable | Role |
|---|---|
| `/etc/passwd` | system-wide user account info (one line per user) |
| `~/.bashrc`, `~/.bash_profile` | your personal shell startup scripts |
| `PATH` | colon-separated list of directories the shell searches for commands |

You can put things like `export CC="gcc"` and `export CFLAGS="-g -Wall -O0"` in `.bashrc` so they're set every time you log in (handy for "automatic" make defaults).

### Getting help

| Command | Gives you |
|---|---|
| `man command` | the manual page for a command |
| `man 3 printf` | the **section 3** (C library) man page — distinct from the shell's `printf` |
| `info command` | the (often more detailed) GNU info page |

The chapter/section number matters: `man printf` shows the shell builtin; `man 3 printf` shows the C function. Sections: 1 = user commands, 2 = system calls, 3 = library functions.

---

## 6. File Permissions

Every file has permissions for three classes of user, each with three possible rights:

- **Classes:** Owner, Group, World (everyone else)
- **Rights:** Read (r), Write (w), Execute (x)

### Octal codes

Each right has a numeric value; add them up per class:

| Value | Right |
|---|---|
| 4 | read |
| 2 | write |
| 1 | execute |

The order of the three digits is **Owner, Group, World**.

```
chmod 754 this.file
       │││
       ││└── World: 4 = r--      (read only)
       │└─── Group: 5 = r-x      (read + execute)
       └──── Owner: 7 = rwx      (read + write + execute)
```

Other common examples:
- `chmod 700 file` → owner full access (rwx), nobody else anything. Used to make a script runnable only by you.
- `chmod 644 file` → owner read/write, group & world read.

To **run a text file as a program**, it must be marked executable:
```bash
chmod 700 myscript
./myscript
```

---

## 7. Pipes and Redirection

### Pipes — chaining commands

```
cmd1 | cmd2 | cmd3
```

The standard output of each command becomes the standard input of the next. You can chain as many as you like (up to resource limits).

Examples:
```bash
ps -ef | grep philip                 # all processes, keep only lines containing "philip"
who | sort                           # list logged-in users, sorted
cat /etc/passwd | sort | grep bash   # accounts whose shell is bash, sorted
ls -l | grep rwx
```

### Redirection — files instead of the terminal

```
cmd < input > output
```

- `< input` — `cmd` reads its standard input from the file `input`
- `> output` — `cmd` writes its standard output to the file `output` (created/overwritten)
- You can use either, both, and combine them with pipes where it makes sense.

```bash
ls -l > out          # write directory listing into the file "out"
./io < io.c          # feed io.c in as the program's input
./io < io.c > out     # read from io.c, write results to out
```

### stdout vs. stderr

There are **two** output streams:
- **stdout** (file descriptor 1) — normal output
- **stderr** (file descriptor 2) — error messages

`>` redirects stdout only. To redirect stderr use `2>`:
```bash
cmd > out 2> errors    # normal output to "out", errors to "errors"
cmd > out 2>&1         # send stderr to wherever stdout currently goes
```

`>>` appends instead of overwriting:
```bash
listtest params >  time.dat   # overwrite
listtest params >> time.dat   # append
```

---

## 8. Bash Scripting

### What is a script?

A bash script is just a text file containing shell commands, run as a program. Two ways to run one:

```bash
bash textfile     # explicitly ask bash to interpret it
./textfile        # run it directly (requires execute permission + a shebang)
```

### The shebang

The first line tells the system which interpreter to use:

```bash
#!/usr/bin/bash
ls -l
echo "I'm all done"
```

- `#` is the comment character — everything after it on a line is ignored.
- `#!` (the **shebang**) at the very top is special: it names the interpreter.
- `/usr/bin/bash` is the program used to interpret the rest of the file.

To make the file runnable: `chmod 700 textfile`, then `./textfile`.

### Variables

```bash
VAR=5            # NO SPACES around the = sign!
echo $VAR        # prints 5
```

Assignment must have **no spaces**: `VAR=5`, never `VAR = 5`.

Arithmetic:
```bash
let VAR=VAR+1
VAR=$((VAR+1))   # arithmetic expansion
```

**Special variables:**

| Variable | Meaning |
|---|---|
| `$?` | exit status of the last command (0 = success) |
| `$$` | PID of the current shell |
| `$#` | number of arguments passed |
| `$@` | all arguments |
| `$0` | the script's own name |
| `$1`, `$2`, … | individual positional arguments |

### Quoting

Quoting controls how the shell interprets `$`, spaces, and special characters.

```bash
VAR=5
echo $VAR        # 5         — normal variable expansion
echo "$VAR"      # 5         — double quotes: variables STILL expand
echo '$VAR'      # $VAR      — single quotes: NOTHING expands (literal)
echo `$VAR`      # runs the value "5" as a command (backticks = command substitution)
echo ${VAR}      # 5         — braces delimit the variable name explicitly
echo $(VAR)      # command substitution: runs command "VAR"
echo $((VAR))    # 5         — arithmetic expansion
```

Summary:
- **Double quotes** `"..."` — expand variables, but treat the whole thing as one token (preserves spaces).
- **Single quotes** `'...'` — completely literal, no expansion.
- **Backticks** `` `...` `` (or `$(...)`) — **command substitution**: run the command inside and substitute its output.
- `${VAR}` — useful when the variable name butts up against other text, e.g. `${VAR}_suffix`.
- `$((...))` — **arithmetic**.

### Conditionals / test

```bash
test expression
[ expression ]        # identical to test; note the spaces inside the brackets!
```

`[ ` and ` ]` must be surrounded by spaces — they are actually a command. See `man test` for operators. Common file tests:

| Test | True if… |
|---|---|
| `-e file` | file exists |
| `-s file` | file exists and has size > 0 |
| `-d file` | file is a directory |
| `-f file` | file is a regular file |
| `-r/-w/-x file` | file is readable / writable / executable |

String/number comparisons (from `man test`): `=`, `!=` for strings; `-eq`, `-ne`, `-lt`, `-le`, `-gt`, `-ge` for integers.

### if statements

```bash
if [ expression ]
then
    commands
fi
```

One-line form (note the semicolon before `then`):
```bash
if [ expression ]; then
    commands
fi
```

Short-circuit form:
```bash
[ expression ] && commands     # run commands only if expression is true
```

**Mind the spaces** — inside `[ ]` and around operators.

### if / else

```bash
if [ expression ]; then
    statements
else
    statements
fi
```

### Loops

**while:**
```bash
while [ expression ]; do
    statements
done
```

**for (over a literal list):**
```bash
for item in 1 3 5 bob; do
    statements
done
```

**for (over a generated sequence):**
```bash
for ii in `seq 1 10`; do
    statements
done

for INDEX in {1..20}; do
    statements
done
```

**for (over files via globbing):**
```bash
for FILE in *.bash; do
    echo " $FILE"
done
```

**for (over a variable holding a list):**
```bash
NAMES="Phil Bob Sam Julie Els"
for NAME in $NAMES; do
    ...
done
```

### case statements

Bash's equivalent of switch:
```bash
VALUE=5
case $VALUE in
    0)
        echo "A zero"
        ;;
    5)
        echo "A 5"
        ;;
    10)
        echo "A 10"
        ;;
    *)                       # default — matches anything
        echo "A strange value"
        ;;
esac
```

Each branch ends with `;;`. `*)` is the catch-all default.

### Worked example — file tests

```bash
FILE="hello_world.bash"
if [ -e $FILE ]
then
    echo "The file $FILE exists"
    if [ -s $FILE ]
    then
        echo " The file $FILE has a size greater than zero"
    fi
else
    echo "The file $FILE does not exist"
fi
```

### Functions

Two equivalent declaration styles:
```bash
myfunc()
{
    echo "This is me!"
}

function otherFunc
{
    echo "Other"
}

# call it — just use its name, no parentheses
myfunc
```

**Function arguments** work exactly like script arguments — `$#`, `$1`, `$2`, etc., are scoped to the function:
```bash
args()
{
    echo "There are $# arguments"
    echo "argument 0: $0"      # still the SCRIPT name, not the function name
    echo "argument 1: $1"
    echo "argument 2: $2"
}
args "this" "that"
```

### getopts — parsing command-line options

`getopts` is the standard way to handle flags like `-d dir`, `-a`, `-n`. See `man getopts`. Skeleton:

```bash
process_directory()
{
    # behavior driven by arguments passed in
    ...
}

DIR="."          # default to current directory
MODE="dirs"      # default behavior

while getopts "d:an" opt; do
    case $opt in
        d) DIR="$OPTARG" ;;     # the colon after d means -d takes an argument
        a) MODE="all" ;;
        n) MODE="nondirs" ;;    # later flag "wins" if both -a and -n given
        *) echo "Unknown option" ;;
    esac
done
```

In the option string `"d:an"`, the **colon** after `d` means `-d` requires an argument, made available in `$OPTARG`. `-a` and `-n` take no argument. If mutually-exclusive flags are both given, the *last one processed* wins because each just overwrites `MODE`.

---

## 9. Quick Reference Cheatsheet

```bash
# files & navigation
ls -al            # list everything, detailed
cd ~/dir          # go to a dir under home
pwd               # where am I
cp a b ; mv a b ; rm a ; mkdir d ; cat f

# permissions
chmod 700 script  # owner rwx only
chmod 644 file    # owner rw, others r

# redirection & pipes
cmd > out 2> err  # split stdout/stderr
cmd >> out        # append
a | b | c         # pipe chain

# scripting essentials
VAR=5             # no spaces!
echo "$VAR"       # expands ; '$VAR' does not
[ -e file ] && echo exists
for f in *.txt; do echo "$f"; done
while [ $i -lt 10 ]; do ...; done
case $x in 1) ... ;; *) ... ;; esac
```

---
### Related
- **Hub:** [[Linux]]
- **Next:** [[Linux 02 - C Programming and Build Tools]]
- **See also:** [[Linux 04 - Files, Pipes and Networking]] (pipes and redirection in depth), [[Docker]]
