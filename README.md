# MacAnonymizer

A small Python command-line tool that changes the MAC address of a network interface on Linux. You can set a specific address or generate a random one, and the tool checks the result afterwards.

![Python](https://img.shields.io/badge/python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/platform-Linux-informational?style=flat-square&logo=linux&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-yellow?style=flat-square)

## Features

- Sets a specific MAC address and rejects malformed or multicast addresses
- `--random` generates a valid unicast, locally administered address
- Uses `ip` (iproute2) and falls back to `ifconfig` on older systems
- Reads the address back after the change, and prints the command to restore the original
- Brings the interface back up even if the driver refuses the change

## Requirements

- Linux
- Python 3.8 or later
- Root privileges to change an address (showing it doesn't need root)
- Optional: `colorama` for coloured output

```bash
git clone https://github.com/Cyb0rgbytes/MacAnonymizer.git
cd MacAnonymizer
pip install -r requirements.txt   # optional, colour output only
```

## Usage

```text
usage: MacAnonymizer.py [-h] -i INTERFACE (-m MAC | -r | -s)

  -i, --interface   interface to change, e.g. eth0 or wlan0
  -m, --mac         new MAC address, e.g. 00:11:22:33:44:55
  -r, --random      use a random locally administered MAC
  -s, --show        only show the current MAC address
```

```bash
# Show the current address
python3 MacAnonymizer.py -i wlan0 --show

# Set a specific address
sudo python3 MacAnonymizer.py -i eth0 -m 02:11:22:33:44:55

# Set a random address
sudo python3 MacAnonymizer.py -i wlan0 --random
```

Example output:

```text
Current MAC = 3c:52:82:4f:1a:09
[+] Changing MAC address of wlan0 to 5e:91:0c:7a:e2:14 (using ip)
[+] MAC address of wlan0 changed: 3c:52:82:4f:1a:09 -> 5e:91:0c:7a:e2:14
[+] To restore it later: sudo python3 MacAnonymizer.py -i wlan0 -m 3c:52:82:4f:1a:09
```

The change lasts until the next reboot or until the interface is reset.

## Notes

- Some drivers and virtual interfaces don't allow MAC changes. The tool reports that clearly and leaves the interface up.
- NetworkManager may reset the address when it reconnects. If that happens, set `wifi.cloned-mac-address` or `ethernet.cloned-mac-address` in the connection profile instead.

## Legal

Use this tool only on devices and networks that you own or are authorised to test. Spoofing a MAC address to get around access controls can break laws or network policies.

## License

MIT
