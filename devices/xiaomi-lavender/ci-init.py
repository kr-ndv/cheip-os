#!/usr/bin/env python3
"""Drive pmbootstrap init for the lavender CI build without guessing prompts.

Only the Nura edge channel, Xiaomi/lavender target, Shenchao kernel and
console-only UI are selected explicitly. All unrelated prompts use their
displayed defaults. This script never accesses a connected phone.
"""
from __future__ import annotations

import os
import re
import sys

import pexpect


def answer_for(prompt: str) -> str:
    label = prompt.lower()
    if "channel" in label:
        return "edge"
    if "vendor" in label:
        return "xiaomi"
    if "device codename" in label:
        return "lavender"
    if "kernel" in label:
        return "shenchao"
    if "user interface" in label:
        return "none"
    if "extra packages" in label:
        return "none"
    return ""


def main() -> int:
    command = os.environ.get("PMBOOTSTRAP", "pmbootstrap")
    child = pexpect.spawn(
        command,
        ["init", "--shallow-initial-clone"],
        encoding="utf-8",
        timeout=900,
    )
    child.logfile_read = sys.stdout

    # Current pmbootstrap prompts have descriptive text before
    # their default value (e.g. "Location of the 'work' path.").
    # Match the final [default]: token rather than hard-coding the label.
    default_prompt = re.compile(r"\[[^\]\r\n]*\]\s*:\s*$")
    # These two device-selection prompts may have no default value.
    device_prompt = re.compile(r"(?:Vendor|Device codename):\s*$")
    confirm_prompt = re.compile(r"\[(?:Y/n|y/N|y/n|N/y)\]\s*:?\s*$")

    prompt_count = 0
    while True:
        index = child.expect(
            [default_prompt, device_prompt, confirm_prompt, pexpect.EOF, pexpect.TIMEOUT],
            timeout=900,
        )
        if index == 3:
            break
        if index == 4:
            print("ERROR: pmbootstrap init prompt timed out.", file=sys.stderr)
            print(child.before[-4000:], file=sys.stderr)
            child.close(force=True)
            return 1

        prompt_count += 1
        if prompt_count > 100:
            print("ERROR: Too many pmbootstrap init prompts; refusing to continue.",
                  file=sys.stderr)
            child.close(force=True)
            return 1

        prompt = child.before.rsplit("\n", 1)[-1] + child.after
        answer = answer_for(prompt) if index in (0, 1) else ""
        child.sendline(answer)
        if answer:
            print(f"\n[lavender-ci] selected: {answer}", flush=True)

    child.close()
    if child.exitstatus != 0:
        print(f"ERROR: pmbootstrap init exited with status {child.exitstatus}.",
              file=sys.stderr)
        return child.exitstatus or 1

    print("pmbootstrap init completed.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
