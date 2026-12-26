#!/usr/bin/env python3
"""mcp_talk.py - talk to an MCP server by hand and see every message (unit 16).

    tools/mcp_talk.py SERVER.py [TOOL ['{"arg": value}']] ...

Starts the MCP server SERVER.py (a kit's tools/*_mcp.py) the way an AI agent does: as a child
process, JSON lines on its stdin and stdout. Sends the handshake (initialize, initialized), then
one tools/call per TOOL, each optionally followed by its arguments as JSON. Prints every line that
goes out (->) and comes back (<-). With no TOOL it asks for tools/list and prints the tool names.

    tools/mcp_talk.py ../development-kit-atari-xl-and-fujinet/tools/xl_mcp.py status registers
    tools/mcp_talk.py ../development-kit-atari-xl-and-fujinet/tools/xl_mcp.py \\
        read_memory '{"addr": "$0300", "length": 16}'

Python standard library only. The server needs its emulator running (make mcp in the kit).
"""
import json
import subprocess
import sys


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        return 2
    server, rest = sys.argv[1], sys.argv[2:]
    calls = []
    while rest:
        name, rest = rest[0], rest[1:]
        args = {}
        if rest and rest[0].lstrip().startswith("{"):
            args, rest = json.loads(rest[0]), rest[1:]
        calls.append((name, args))

    p = subprocess.Popen([sys.executable, server], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         text=True, bufsize=1)
    next_id = [0]

    def send(method, params=None, notify=False):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        if not notify:
            next_id[0] += 1
            msg["id"] = next_id[0]
        line = json.dumps(msg)
        print("-> " + line)
        p.stdin.write(line + "\n")
        p.stdin.flush()
        if notify:
            return None
        answer = p.stdout.readline()
        if not answer:
            print("<- (the server ended)")
            sys.exit(1)
        shown = answer.strip()
        print("<- " + (shown if len(shown) <= 400 else shown[:400] + " ..."))
        return json.loads(answer)

    send("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                        "clientInfo": {"name": "mcp_talk", "version": "1"}})
    send("notifications/initialized", notify=True)
    if not calls:
        r = send("tools/list")
        print("\ntools: " + " ".join(t["name"] for t in r["result"]["tools"]))
    for name, args in calls:
        print()
        r = send("tools/call", {"name": name, "arguments": args})
        for c in r.get("result", {}).get("content", []):
            if c.get("type") == "text":
                print("   text: " + c["text"].replace("\n", "\n         "))
            else:
                print("   (" + c.get("type", "?") + ")")
    p.stdin.close()
    p.wait(timeout=10)
    return 0


if __name__ == "__main__":
    sys.exit(main())
