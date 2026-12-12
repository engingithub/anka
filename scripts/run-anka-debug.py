#!/usr/bin/env python3
"""Tee a Rust test command and stop its own process group on prolonged silence."""
import argparse
from datetime import datetime, timezone
import math
import os
from pathlib import Path
import re
import selectors
import shlex
import signal
import subprocess
import sys
import time


def seconds(value):
    try:
        number = float(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("expected seconds") from error
    if not math.isfinite(number) or number < 0:
        raise argparse.ArgumentTypeError("seconds must be finite and nonnegative; 0 disables a deadline")
    return number


def stop_process_group(child, sig, grace, reap_timeout, note):
    """Bounded best-effort cleanup of the session created for this command.

    The reported macOS run raised EPERM in killpg(pgid, 0) after TERM.
    Remove that probe rather than relying on platform-specific group liveness.
    A permission error does not establish that descendants have exited, either.
    Keep reporting the original timeout and explicitly report uncertain cleanup.
    """
    def send_group_signal(value):
        try:
            os.killpg(child.pid, value)
        except ProcessLookupError:
            pass
        except OSError as error:
            note(f"cleanup: signal {value} to command group {child.pid} failed: {error}; "
                 "descendant termination is unconfirmed")
            # Popen knows whether its own child has been reaped. Its signal
            # method also tolerates the child exiting between poll and signal.
            if child.poll() is None:
                try:
                    child.send_signal(value)
                except ProcessLookupError:
                    pass
                except OSError as direct_error:
                    note(f"cleanup: direct child signal failed: {direct_error}")

    send_group_signal(sig)
    end = time.monotonic() + grace
    while time.monotonic() < end:
        # Reap the leader if ready, but preserve the grace period for children
        # that still belong to its group after the leader has exited.
        child.poll()
        time.sleep(min(0.05, max(0, end - time.monotonic())))
    send_group_signal(signal.SIGKILL)
    try:
        child.wait(timeout=reap_timeout)
    except subprocess.TimeoutExpired:
        note(f"cleanup: child {child.pid} did not exit within {reap_timeout}s after escalation; "
             "termination is unconfirmed; returning without another wait")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path)
    parser.add_argument("--silence-secs", type=seconds,
                        default=os.environ.get("ANKA_DEBUG_SILENCE_SECS", "60"))
    parser.add_argument("--startup-secs", type=seconds,
                        default=os.environ.get("ANKA_DEBUG_STARTUP_SECS", "900"))
    parser.add_argument("--kill-grace-secs", type=seconds,
                        default=os.environ.get("ANKA_DEBUG_KILL_GRACE_SECS", "2"))
    parser.add_argument("--reap-secs", type=seconds,
                        default=os.environ.get("ANKA_DEBUG_REAP_SECS", "2"))
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("supply a command after --")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    path = args.log or Path("target/compiler-strings-debug") / f"{stamp}-{os.getpid()}.log"
    path.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.setdefault("ANKA_EXECUTION_DEBUG", "1")
    env.setdefault("ANKA_DEBUG_INTERVAL_SECS", "5")
    env.setdefault("ANKA_DEBUG_TIMEOUT_SECS", "300")
    with path.open("wb") as log:
        def emit(data):
            log.write(data)
            log.flush()
            sys.stdout.buffer.write(data)
            sys.stdout.buffer.flush()

        def note(message):
            emit(f"[host watchdog] {message}\n".encode())

        note(f"log={path.resolve()}")
        note(f"command={shlex.join(command)}")
        note(f"silence={args.silence_secs}s after test start; startup={args.startup_secs}s; "
             f"debug={env['ANKA_EXECUTION_DEBUG']} interval={env['ANKA_DEBUG_INTERVAL_SECS']}s "
             f"phase-timeout={env['ANKA_DEBUG_TIMEOUT_SECS']}s "
             f"kill-grace={args.kill_grace_secs}s reap={args.reap_secs}s")
        try:
            child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     env=env, start_new_session=True)
        except OSError as error:
            note(f"could not start command: {error}")
            return 127

        stopping = False

        def stop_group(sig):
            nonlocal stopping
            if stopping:
                return
            stopping = True
            stop_process_group(child, sig, args.kill_grace_secs, args.reap_secs, note)

        started = last_output = time.monotonic()
        test_started = False
        tail = b""
        status = None
        with selectors.DefaultSelector() as selector:
            selector.register(child.stdout, selectors.EVENT_READ)
            try:
                while selector.get_map() or child.poll() is None:
                    for key, _ in selector.select(timeout=0.1):
                        data = os.read(key.fileobj.fileno(), 65536)
                        if not data:
                            selector.unregister(key.fileobj)
                            continue
                        emit(data)
                        last_output = time.monotonic()
                        tail = (tail + data)[-8192:]
                        if re.search(rb"(?:^|\n)running [0-9]+ tests?\r?\n", tail):
                            test_started = True
                    now = time.monotonic()
                    reason = None
                    if test_started and args.silence_secs and now - last_output >= args.silence_secs:
                        reason = f"no test output for {now - last_output:.1f}s"
                    elif not test_started and args.startup_secs and now - started >= args.startup_secs:
                        reason = f"test harness did not start within {args.startup_secs}s"
                    if reason and (selector.get_map() or child.poll() is None):
                        note(f"TIMEOUT: {reason}; stopping command process group. "
                             "The last phase/PC above is the last observed state, not proof of an infinite loop.")
                        stop_group(signal.SIGTERM)
                        status = 124
                        break
            except KeyboardInterrupt:
                note("interrupted; stopping command process group; partial log preserved")
                stop_group(signal.SIGINT)
                status = 130
            except BaseException:
                stop_group(signal.SIGTERM)
                raise
            finally:
                child.stdout.close()
        if status is None:
            # Normal loop completion already observed child exit and pipe EOF.
            # A cleanup timeout must never fall through to an unbounded wait.
            code = child.poll()
            if code is None:
                note("child exit was not observed; refusing an unbounded wait")
                stop_group(signal.SIGTERM)
                return 125
            status = code if code >= 0 else 128 - code
        note(f"exit={status} elapsed={time.monotonic() - started:.3f}s log={path.resolve()}")
        return status


if __name__ == "__main__":
    raise SystemExit(main())
