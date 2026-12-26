# Unit 17: Root, sudo and "Permission denied" - why the setups refuse to run as root

In December 2026 the kits were tested under Windows, in WSL. The first try ran the setups with `sudo`.
It worked, once, and every later run as the normal user would fail with "Permission denied". Later
the same day, a WSL shell turned out to be root without anyone typing `sudo` (the prompt ended in `#`).
That day every setup script got a check that stops it when it runs as root. This unit explains why: users, file owners, what `sudo` really does,
and how to see whether you are root. Answers go into `notes/17.md`.

**When:** before you run any kit's setup yourself. After unit 4 is a good place.

**Nothing in this unit needs `sudo`.** Everything happens in `sandbox/` with your own files.

## Users and owners

Linux knows every user by a number, the **user ID** (uid). **root** is uid **0**: the
administrator, allowed to do everything. Your own account is usually uid 1000.

Every file and folder has an **owner** (a user) and **permission bits** for three groups of people:
the owner, the file's group, everyone else. Each gets **r** (read), **w** (write), **x** (execute; for a
folder: enter it).

```
$ ls -l
drwxr-xr-x  2 anna anna  4096 Dec 26 10:00 build
-rw-r--r--  1 anna anna   812 Dec 26 10:00 Makefile
^^^^^^^^^^    ^^^^ ^^^^
type + bits   owner group
```

`rwxr-xr-x`: the owner may do everything, the others may only read and enter. Only the owner (and
root) can change the bits (`chmod`).

**What you can delete depends on the folder, not on the file.** Deleting a file means changing
the folder's list of names: you need **w** on the folder. A read-only file in your own folder can be
deleted. A file in a folder you can't write to can't be deleted, even if it is yours.

## What `sudo` does

`sudo COMMAND` runs one command **as root**. It asks for *your* password (you must be in the `sudo` group),
writes the command to the system log and then runs it with uid 0. Everything the command creates
then **belongs to root**: the files, the folders, and the caches in your home folder too (pip,
meson, git settings).

That's why the setups never call `sudo` themselves. They check which packages are missing, print
**one line** to copy (`sudo apt install ...`), and stop. Only `apt` needs root, because it writes
to `/usr`, which belongs to root. The kit itself lives in your own folder and needs no root at all.

## What goes wrong with `sudo tools/setup-linux.sh`

```
sudo tools/setup-linux.sh        # the first run: works (root may do everything)
  -> opt/, src/, build/ now belong to root
make                             # the next day, as yourself
  -> "Permission denied": build/ belongs to root, you can't write into it
tools/setup-linux.sh             # an update, as yourself
  -> "Permission denied" in src/ and opt/
```

The way out needs root again: `sudo chown -R "$USER": FOLDER` gives everything back to you. Better not to
get there at all.

**WSL** (Linux inside Windows) has its own trap: when Ubuntu was installed without a user, or
started with `wsl -u root`, every shell is root without anyone typing `sudo`. The prompt shows it:

```
anna@notebook:~$      <- $: a normal user
root@notebook:~#      <- #: root
```

The fix in Windows PowerShell: `wsl --manage Ubuntu --set-default-user anna`. Or create a user first
(`adduser anna`, then `usermod -aG sudo anna`).

## The check in every setup

Since 2026-12-26, all 18 kit setups, `get-kits.sh` and `get-workbench.sh` start like this, right after
`set -e`:

```sh
if [ "$(id -u)" = 0 ] && [ "${RETRO_ALLOW_ROOT:-}" != 1 ]; then
    echo "Please run this as your normal user, not as root or with sudo: files made as root block" >&2
    echo "every later run. Only the sudo lines this script prints (packages) need sudo." >&2
    echo "(A container that only has root: RETRO_ALLOW_ROOT=1.)" >&2
    exit 1
fi
```

- `id -u` prints the uid: `0` means root.
- `RETRO_ALLOW_ROOT=1` is the way out for a **container**: some containers have only root, and they
  are thrown away after use. There is no later run as another user, so nothing gets blocked.
- `>&2` writes to the error channel, `exit 1` tells the caller "failed". The workbench and `make` see it too.

## Exercise 1 - who am I? (read only)

```sh
id
id -u
whoami
ls -ld ~ . /usr /etc
```

Predict before you run: which uid do you have? Who owns your home folder, this folder, `/usr`? Which
groups are you in, and which one allows `sudo`? Look at your prompt: `$` or `#`?

## Exercise 2 - "Permission denied" without root

You can't make root-owned files without `sudo`, but a folder without **w** behaves the same for you:

```sh
mkdir -p sandbox/u17/kit/build
echo old > sandbox/u17/kit/build/old.o
chmod 555 sandbox/u17/kit/build          # r-x: like a folder that belongs to someone else
touch sandbox/u17/kit/build/new.o
rm sandbox/u17/kit/build/old.o
```

Predict both results first. Then:

```sh
chmod 755 sandbox/u17/kit/build
chmod 444 sandbox/u17/kit/build/old.o    # the file read-only, the folder writable again
echo more >> sandbox/u17/kit/build/old.o
rm -f sandbox/u17/kit/build/old.o
```

Which of the four commands failed? Write down the rule: what does deleting need, what does writing need?

## Exercise 3 - the check, tried safely

Copy the check out of a real setup into a little script of your own. Never test it with the
setup itself:

```sh
mkdir -p sandbox/u17/fake
sed -n '/not as root/,/^fi/p' ../development-kit-cpc-and-m4/tools/setup-linux.sh > sandbox/u17/rootcheck.sh
echo 'echo "the setup would start here"' >> sandbox/u17/rootcheck.sh
sh sandbox/u17/rootcheck.sh; echo "exit code: $?"
```

Now pretend to be root. The script asks `id -u`, so give it an `id` that lies, and put it first in the `PATH`:

```sh
printf '#!/bin/sh\n[ "$1" = -u ] && echo 0 || exec /usr/bin/id "$@"\n' > sandbox/u17/fake/id
chmod +x sandbox/u17/fake/id
PATH=$PWD/sandbox/u17/fake:$PATH sh sandbox/u17/rootcheck.sh; echo "exit code: $?"
PATH=$PWD/sandbox/u17/fake:$PATH RETRO_ALLOW_ROOT=1 sh sandbox/u17/rootcheck.sh; echo "exit code: $?"
```

Predict the output and the exit code of all three runs. Why does the fake `id` work? (Where does the shell
look for `id`?) And why does that mean the check is a seatbelt, not a lock?

## Exercise 4 - is anything here owned by root? (read only)

```sh
find .. -maxdepth 3 ! -user "$(id -un)" 2>/dev/null | head
```

This lists files and folders next to this course that are *not* yours, three levels deep. What do you
expect on a PC where everything was set up properly? If something shows up: write down the path, don't
fix it yourself. The trainer fixes it with `sudo chown`.

## Exercise 5 - read a setup's sudo line

```sh
grep -n "sudo" ../development-kit-cpc-and-m4/tools/setup-linux.sh
```

Find the line that prints the `apt` command. Does the script run `sudo` anywhere itself? Why do you think
the kits are written that way, and not with a `sudo apt install` inside the script?

## Check questions

1. What does uid 0 mean, and how do you see whether your shell is root?
2. You ran a setup with `sudo` yesterday. Today `make` says "Permission denied". Explain in two
   sentences what happened.
3. Why may you delete a read-only file in your own folder, but not your own file in a folder that
   belongs to root?
4. Why is `RETRO_ALLOW_ROOT=1` fine in a container, but a bad idea on your notebook?
5. Which one command in a kit's setup really needs root, and why?

## If you get stuck

`man chmod`, `man sudo`, and the guide's troubleshooting section in `../retro-getting-started`
(GETTING-STARTED.md: "Permission denied"). Write down which command gave which message.
