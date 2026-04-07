# Shieldify — Phase 1: ARP Spoofing + Credential Capture Demo

> **For educational / FYP demo purposes only.**
> Run only on a network you own or have explicit written permission to test.

---

## Setup

```bash
pip install -r requirements.txt
```

---

## How to Run the Demo

### Attacker Laptop (User 2)

**Step 1 — Start the Flask credential-capture server**

```bash
cd attacker
python server.py
```

**Step 1.5 — Note the IP printed in the terminal**

The server prints something like:

```
[*] Share this URL with victims:  http://192.168.1.5:8080/
```

Keep this IP — you'll need it in the steps below.

---

### Victim (User 1) — Before the Attack

**Step 2 — Open a browser and navigate to the attacker's server**

```
http://192.168.1.5:8080
```

*(Replace `192.168.1.5` with the IP printed in Step 1.5)*

**Step 3 — Log in with any roll number and password**

At this point, nothing is stolen — the victim is typing directly into the
server URL, so they would normally notice the wrong address.
This step demonstrates the *baseline* before ARP poisoning forces traffic
through the attacker.

---

### Start the Attack

**Step 4 — Find the required IPs**

| Value | How to find it |
|---|---|
| `VICTIM_IP` | Run `arp -a` on the attacker laptop — identify the victim's IP |
| `GATEWAY_IP` | Run `ipconfig` (Windows) or `ip route` (Linux) — look for "Default Gateway" |

**Step 5 — Configure `arp_spoof.py`**

Open `attacker/arp_spoof.py` and fill in the two variables at the top:

```python
VICTIM_IP  = "192.168.1.105"   # victim's IP from arp -a
GATEWAY_IP = "192.168.1.1"     # router IP from ipconfig
```

**Step 6 — Run the ARP spoof (requires admin/sudo)**

```bash
# Linux / macOS
sudo python attacker/arp_spoof.py

# Windows — run terminal as Administrator, then:
python attacker/arp_spoof.py
```

**Step 7 — Tell the victim to log in again**

The victim types the *same* URL (or the real university portal URL if DNS
redirects are configured).  ARP poisoning now silently routes their traffic
through the attacker's machine.

**Step 8 — Watch the captured credentials appear**

Terminal (red output):
```
[CAPTURED] Roll: 21SW01 | Pass: secret123 | Time: 2026-04-07 14:32:10
```

Log file: `logs/captured_creds.txt`

---

## Requirements

- Both laptops connected to the **same WiFi network**
- Python 3.x installed on the attacker laptop
- `sudo` / Administrator privileges on the attacker laptop
- Dependencies installed via `pip install -r requirements.txt`

---

## Project Structure

```
shieldify-phase1/
├── requirements.txt
├── README.md
├── attacker/
│   ├── server.py          # Flask credential-capture server
│   ├── arp_spoof.py       # ARP poisoning script
│   └── templates/
│       └── login.html     # Fake SSUET login page
└── logs/
    └── captured_creds.txt # Auto-created; stores captured credentials
```
