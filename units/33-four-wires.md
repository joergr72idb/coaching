# Unit 33: Four wires - build a FujiNet for the serial port

Two ready-made boards, four wires and a USB cable: that is a whole network adapter for a computer from the 1990s. In this unit you
build one. You work out on paper why the wires go where they go, look at what the flash tool writes *before* you let it write, read the
board's log like a doctor reads a chart, and put it onto the network. Answers go into `notes/33.md`.

**When:** after B7 (voltages), B9 (rules at the table) and unit 26 (serial lines). You need the folder `../poorman-fujinet-rs232`.
Per group: one Freenove ESP32-S3-WROOM board **N16R8**, one MAX**3**232 module with a DB9 socket, four jumper wires, a USB cable, a multimeter. Without
hardware, exercises 1, 2, 4 and 7 still work. Exercise 6 needs an old PC with a serial port, one for the whole class is enough. Stay in the course folder for
all commands.

## The parts

```sh
ls ../poorman-fujinet-rs232 ../poorman-fujinet-rs232/firmware/bin
```

```
 old PC            MAX3232 module              ESP32-S3 board               your network
 COM1  ==========  RS232 | 3.3 V  -----------  serial port | Wi-Fi  )))))))  router
       -12 / +12 V       |        four wires               |
```

The ESP32-S3 runs the FujiNet firmware. It speaks Wi-Fi on one side and a serial port on the other. The module in the middle changes only
voltages, not one bit of the content.

## Exercise 1 - on paper first

Look at the drawing `../poorman-fujinet-rs232/docs/images/wiring.png` only **after** you have answered:

1. A PC's serial port sends a 1 as a negative voltage and a 0 as a positive one, up to 12 V. What happens to an ESP32-S3 pin that gets this directly? (B7)
2. The module works from 3 V to 5.5 V. Its output is as high as its supply. Why **must** its VCC be on 3V3 here, although 5 V would run it, too?
3. A `MAX232` without the 3 looks the same. Why is it wrong here?
4. The board sends on GPIO 42 and receives on GPIO 47. The module's pins are called TXD and RXD. "TXD" from whose point of view? Find two answers, and
   say how you'd find out which one is true for your module.
5. No null-modem cable is needed. What does that say about the role the FujiNet plays: another PC, or a modem?

## Exercise 2 - what will be overwritten? (read only)

Before you let a program write onto a chip, find out what it writes. Read `../poorman-fujinet-rs232/tools/flash.sh`: four files, four
addresses. Then let the computer draw the map:

```sh
mkdir -p sandbox/u33
cat > sandbox/u33/table.py <<'END'
"""What lies where in the board's flash, and what does flash.sh write there?"""
import os, struct
BIN = "../poorman-fujinet-rs232/firmware/bin/"
print("the board's partition table")
for i, entry in enumerate(struct.iter_unpack("<2sBBII16sI", open(BIN + "partitions.bin", "rb").read())):
    magic, kind, sub, start, size, name, flags = entry
    if magic != b"\xaa\x50":
        break
    print("   %-8s %06X to %06X  %5d KB" % (name.rstrip(b"\0").decode(), start, start + size - 1, size // 1024))
print("what flash.sh writes")
for start, name in (0, "bootloader"), (0x8000, "partitions"), (0x10000, "firmware"), (0xA70000, "littlefs"):
    size = os.path.getsize(BIN + name + ".bin")
    print("   %-10s %06X to %06X  %5d KB" % (name, start, start + size - 1, size // 1024))
END
python3 sandbox/u33/table.py
```

1. Which part of the flash does `flash.sh` **not** write? (There are two.)
2. Until 2026-12-31 the script's comment said "Everything that was on the board is overwritten". Was that right? How would you put it?
3. How large may the firmware become before it no longer fits?
4. Before you flash a board that isn't empty: what do you do first, and why?

Compare with your neighbours before you go on.

## Exercise 3 - flash it

The module isn't connected yet. Plug the USB cable into the socket marked **UART** or **COM**. Find the port, then flash:

```sh
ls /dev/ttyACM* /dev/ttyUSB*
../poorman-fujinet-rs232/tools/flash.sh /dev/ttyACM0
```

(Another port, or a Mac: put its name behind the command.) It takes about a minute. Which line proves that the chip really holds what was sent? Four
lines like that must be there.

## Exercise 4 - read the log

The board tells its story over the same USB cable. This program restarts it and listens:

```sh
cat > sandbox/u33/log.py <<'END'
"""Restarts the board and shows its log for some seconds. Lines with a password are left out."""
import re, sys, time
import serial
port, seconds = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 15
s = serial.Serial()
s.port, s.baudrate, s.timeout, s.dtr, s.rts = port, 460800, 0.5, False, False
s.open()
s.rts = True; time.sleep(0.2); s.rts = False        # RTS is wired to the reset
end, log = time.time() + seconds, b""
while time.time() < end:
    log += s.read(4096)
for line in re.sub(r"\x1b\[[0-9;]*m", "", log.decode("latin1")).splitlines():
    if line.isprintable() and line.strip() and not re.search("pass|psk", line, re.I):
        print(line[:110])
print("--- %d bytes, started %d times" % (len(log), log.count(b"Started @")))
END
P=$(cd ../poorman-fujinet-rs232 && pwd)
"$P/build/venv-flash/bin/python" sandbox/u33/log.py /dev/ttyACM0
```

No board? Then use this one. It is from a real board, shortened, with the names changed:

```
FujiNet v1.6.2-dev 2026-06-18 09:35:40 (RS232) Started @ 11
Starting heap: 8552228
LittleFS mounted.
E (280) vfs_fat_sdmmc: sdmmc_card_init failed (0x108).
SD mount failed with code #264, "ESP_ERR_INVALID_RESPONSE"
fnConfig::load read 176 bytes from config file
RS232 SETUP: Baud rate: 19200
Setup complete @ 479 (468ms)
WiFiManager::start() complete
```

1. Which number says that the 8 MB of extra memory (PSRAM) are there?
2. Two lines look like errors. Are they? What is missing?
3. How long does the start take? How often did it start? What would the last line of the program say if the board started again and again?
4. The log ends with the Wi-Fi, and nothing about a connection. Why is that right at this point?

## Exercise 5 - onto the network

```sh
../poorman-fujinet-rs232/tools/wifi.sh /dev/ttyACM0
```

The password isn't shown, and it goes onto the board only. Use the network your trainer gives you for this. Then run the log program from exercise 4 again.

1. Find: the connection, the board's IP address, the time from the internet.
2. Open the address in a browser. Which baud rate is set? Which firmware version? Does it match the log?
3. `rssi: -57` is the signal strength. -65 is weaker, -80 is bad. Hold your hand around the antenna end of the board and restart it. What changes?
4. You want to post your log in a forum and ask for help. What do you take out first? (Our program already leaves out some lines. Why shouldn't you rely on it?)

## Exercise 6 - four wires, one PC

**USB cable out. PC off.** Wire it as in the drawing, then follow B9:

1. **Power off:** the beeper on every wire, end to end. Then: is there a short between 3V3 and GND?
2. A second person compares every wire with the table. Never the one who wired it.
3. **USB in, PC still not connected:** measure VCC against GND at the module. What must it say? What do you do if it says 5 V?
4. Now the DB9 socket onto the PC, and the PC on with the boot floppy `../poorman-fujinet-rs232/disk/fujinet-dos.img` (how to write it: the README there). Choose the speed
   that is set on the web page.
5. Nothing arrives? Which **two** wires may you swap without breaking anything? Which two never?

Then make a mistake on purpose: choose 115200 in the boot menu while the FujiNet is on 19200. **Predict** first: an error, nonsense, or silence? Put it back afterwards.

## Exercise 7 - the board that started for ever

When the first of these boards was flashed, it started, stopped, started again, without end. The flash tool had reported success. The
facts:

| | |
|---|---|
| 1 | All parts were written, all checksums were right. |
| 2 | The same board had run with other firmware before. |
| 3 | Nothing was connected but the USB cable. |
| 4 | The name says `N16R8`: 16 MB flash, 8 MB PSRAM. The PSRAM of an R8 is connected with **eight** data lines. |
| 5 | This board had no settings file of its own in the source, so the build took the standard: PSRAM with **four** lines. |

1. Which fact clears the cable and the flash tool? Which one clears the board?
2. "The flash tool says OK" - what exactly has it checked, and what not?
3. Find the line in `../poorman-fujinet-rs232/firmware/build.sh` that prevents this today, and the comment above it. What would the next person do
   without the comment?

## Check questions

1. What does the MAX3232 change, and what doesn't it change?
2. Why does VCC belong on 3V3, although the module takes 5 V?
3. Name three things that `flash.sh` can't know about your board.
4. The log shows an IP address, but the PC sees no drive. Which parts are proven to work, which aren't?
5. In which order do you test: PC, wires, supply, Wi-Fi, firmware? Why?

## If you get stuck

B7 for levels, B9 for the order at the table. `../poorman-fujinet-rs232/README.md` has the parts, the wiring and the limits. If the PC says
`Serial port is 8250` and hangs, its COM port is switched off in the setup. If about half of the answers fail, you have met the fault from
[unit 32](32-junk-on-the-line.md).
