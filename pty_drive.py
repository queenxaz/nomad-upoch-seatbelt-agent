#!/usr/bin/env python3
"""Drive an interactive CLI through a real pty, answering prompts as they appear.

Usage: pty_drive.py <outfile> -- <cmd...>  (answers from env PTY_ANSWERS, JSON list of [match, reply])
Or: pty_drive.py <outfile> <answers.json> -- <cmd...>
Each answer: {"wait": "substring to wait for", "send": "text to send (\\r appended if missing)"}
"""
import json, os, pty, select, sys, time

def main():
    args = sys.argv[1:]
    outfile = args[0]
    if args[1] == "--":
        answers = json.loads(os.environ.get("PTY_ANSWERS", "[]"))
        cmd = args[2:]
    else:
        answers = json.load(open(args[1]))
        cmd = args[3:]
    log = open(outfile, "wb", buffering=0)
    pid, fd = pty.fork()
    if pid == 0:
        os.execvp(cmd[0], cmd)
    buf = b""
    ai = 0
    deadline = time.time() + 240
    exit_status = None
    try:
        while time.time() < deadline:
            r, _, _ = select.select([fd], [], [], 0.5)
            if r:
                try:
                    data = os.read(fd, 65536)
                except OSError:
                    break
                if not data:
                    break
                log.write(data)
                buf += data
                # try to answer pending prompts
                while ai < len(answers):
                    w = answers[ai]["wait"]
                    if w.encode() in buf:
                        time.sleep(0.3)
                        s = answers[ai]["send"]
                        if not s.endswith("\r") and not s.endswith("\n"):
                            s += "\r"
                        os.write(fd, s.encode())
                        ai += 1
                    else:
                        break
            # check child exit
            wpid, status = os.waitpid(pid, os.WNOHANG)
            if wpid == pid:
                exit_status = status
                # drain remaining output
                try:
                    while True:
                        r, _, _ = select.select([fd], [], [], 0.2)
                        if not r:
                            break
                        data = os.read(fd, 65536)
                        if not data:
                            break
                        log.write(data)
                except OSError:
                    pass
                break
        else:
            print("TIMEOUT waiting for child", file=sys.stderr)
    finally:
        log.close()
    if exit_status is None:
        try:
            os.kill(pid, 15)
        except OSError:
            pass
        print("KILLED (timeout)", file=sys.stderr)
        sys.exit(124)
    code = os.waitstatus_to_exitcode(exit_status)
    print(f"EXIT:{code} ANSWERS_SENT:{ai}/{len(answers)}", file=sys.stderr)
    sys.exit(code)

main()
