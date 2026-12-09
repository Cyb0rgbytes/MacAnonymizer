#!/usr/bin/env python3
"""
MacAnonymizer - change the MAC address of a Linux network interface.

Usage:
    sudo python3 MacAnonymizer.py -i eth0 -m 00:11:22:33:44:55
    sudo python3 MacAnonymizer.py -i wlan0 --random
    python3 MacAnonymizer.py -i eth0 --show

Only use this on interfaces and networks you own or are authorised to test.
"""
import argparse
import os
import random
import re
import shutil
import subprocess
import sys

try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
except ImportError:  # colours are optional
    class _NoColour:
        def __getattr__(self, _):
            return ""
    Fore = Style = _NoColour()

MAC_RE = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$")
MAC_SEARCH_RE = re.compile(r"(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}")


def info(msg):
    print(Fore.GREEN + "[+] " + msg)


def fail(msg):
    print(Fore.RED + "[-] " + msg, file=sys.stderr)
    sys.exit(1)


def normalise_mac(mac):
    if not MAC_RE.match(mac):
        fail(f"'{mac}' is not a valid MAC address (expected format 00:11:22:33:44:55).")
    mac = mac.replace("-", ":").lower()
    if int(mac[:2], 16) & 1:
        fail("That is a multicast address (first octet is odd); pick a unicast MAC.")
    return mac


def random_mac():
    """Random unicast, locally administered MAC (x2, x6, xA or xE in the first octet)."""
    first = (random.randint(0, 255) & 0b11111100) | 0b00000010
    rest = [random.randint(0, 255) for _ in range(5)]
    return ":".join(f"{b:02x}" for b in [first] + rest)


def run(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        fail(f"Command failed: {' '.join(cmd)}\n    {result.stderr.strip()}")
    return result.stdout


def backend():
    if shutil.which("ip"):
        return "ip"
    if shutil.which("ifconfig"):
        return "ifconfig"
    fail("Neither 'ip' nor 'ifconfig' was found on this system.")


def get_current_mac(interface):
    sysfs = f"/sys/class/net/{interface}/address"
    if os.path.exists(sysfs):
        with open(sysfs) as fh:
            return fh.read().strip().lower()
    out = run(["ip", "link", "show", interface] if backend() == "ip" else ["ifconfig", interface])
    match = MAC_SEARCH_RE.search(out)
    return match.group(0).lower() if match else None


def change_mac(interface, new_mac):
    tool = backend()
    info(f"Changing MAC address of {interface} to {new_mac} (using {tool})")
    if tool == "ip":
        down = ["ip", "link", "set", "dev", interface, "down"]
        change = ["ip", "link", "set", "dev", interface, "address", new_mac]
        up = ["ip", "link", "set", "dev", interface, "up"]
    else:
        down = ["ifconfig", interface, "down"]
        change = ["ifconfig", interface, "hw", "ether", new_mac]
        up = ["ifconfig", interface, "up"]
    run(down)
    try:
        run(change)
    finally:
        # always bring the interface back up, even if the change was refused
        subprocess.run(up, capture_output=True)


def parse_args():
    p = argparse.ArgumentParser(description="Change the MAC address of a Linux network interface.")
    p.add_argument("-i", "--interface", required=True, help="interface to change, e.g. eth0 or wlan0")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("-m", "--mac", help="new MAC address, e.g. 00:11:22:33:44:55")
    group.add_argument("-r", "--random", action="store_true", help="use a random locally administered MAC")
    group.add_argument("-s", "--show", action="store_true", help="only show the current MAC address")
    return p.parse_args()


def main():
    args = parse_args()
    if not sys.platform.startswith("linux"):
        fail("MacAnonymizer currently supports Linux only.")
    if not os.path.exists(f"/sys/class/net/{args.interface}"):
        fail(f"Interface '{args.interface}' does not exist.")

    current = get_current_mac(args.interface)
    print(f"Current MAC = {current}")
    if args.show:
        return

    if os.geteuid() != 0:
        fail("Changing a MAC address needs root. Re-run with sudo.")

    new_mac = random_mac() if args.random else normalise_mac(args.mac)
    if new_mac == current:
        info("The interface already uses that MAC address. Nothing to do.")
        return

    change_mac(args.interface, new_mac)
    after = get_current_mac(args.interface)
    if after == new_mac:
        info(f"MAC address of {args.interface} changed: {current} -> {after}")
        info(f"To restore it later: sudo python3 {sys.argv[0]} -i {args.interface} -m {current}")
    else:
        fail(f"The MAC address did not change (still {after}). The driver may not allow it.")


if __name__ == "__main__":
    main()
