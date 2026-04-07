# Shieldify Phase 1 — Complete Explanation
### (Written so simply, even a 5-year-old can understand)

---

## Table of Contents

1. [What is this project?](#1-what-is-this-project)
2. [The Big Story — what is happening?](#2-the-big-story--what-is-happening)
3. [The Real World Idea — ARP Spoofing](#3-the-real-world-idea--arp-spoofing)
4. [Folder & File Structure](#4-folder--file-structure)
5. [Programming Language Used](#5-programming-language-used)
6. [Libraries Used](#6-libraries-used)
7. [File 1 — legit-server/server.py (The Real Bank)](#7-file-1--legit-serverserverpy-the-real-bank)
8. [File 2 — attacker/arp_spoof.py (The Fake Postman)](#8-file-2--attackerarp_spoofpy-the-fake-postman)
9. [File 3 — attacker/proxy.py (The Spy in the Middle)](#9-file-3--attackerproxypy-the-spy-in-the-middle)
10. [File 4 — attacker/dashboard.py (The Attacker's Screen)](#10-file-4--attackerdashboardpy-the-attackers-screen)
11. [The Log Files](#11-the-log-files)
12. [HTML Templates](#12-html-templates)
13. [Ports — What listens where](#13-ports--what-listens-where)
14. [How to Run — Step by Step](#14-how-to-run--step-by-step)
15. [Full Flow Diagram](#15-full-flow-diagram)

---

## 1. What is this project?

**Shieldify** is a university Final Year Project (FYP) that demonstrates a **Man-in-the-Middle (MITM) attack** on a local WiFi network.

Think of it like this — imagine you send a secret letter to your friend, but a sneaky person stands in the middle, reads your letter, copies it, and then passes it on to your friend. Your friend never knows the letter was read.

This project shows **exactly that**, but with:
- A student portal website (like a university login page)
- A victim who logs in on their phone or laptop
- An attacker who steals the password **without the victim ever knowing**

The word **"Shieldify"** means the project is about understanding the attack so you can later build a **shield** (defence) against it.

---

## 2. The Big Story — what is happening?

Imagine three people are on the same WiFi:

| Person | Role | Device |
|---|---|---|
| **Ali (Victim)** | A student who wants to log in to the university portal | His phone |
| **The Attacker** | A hacker running our scripts | His laptop |
| **The Router (Gateway)** | The WiFi box that connects everyone to each other | The router |

### Normal world (no attack):
```
Ali's Phone  ──────────────────────────►  Router  ──►  Legit Server
             "I want to log in!"
```

### With our attack:
```
Ali's Phone  ──►  ATTACKER'S LAPTOP  ──►  Router  ──►  Legit Server
             (attacker reads Ali's
              password here silently)
```

Ali's phone thinks it is talking directly to the server. But it is actually going through the attacker's laptop first. The attacker reads the password, then forwards everything normally. **Ali logs in successfully and never suspects anything.**

---

## 3. The Real World Idea — ARP Spoofing

### What is ARP?

Every device on a WiFi network has two addresses:
- **IP address** — like a house number. Example: `192.168.18.9`
- **MAC address** — like a person's face. Example: `AA:BB:CC:DD:EE:FF`

When Ali's phone wants to talk to the router, it asks:
> "Hey everyone! Who has IP address `192.168.18.1`? Tell me your MAC address!"

The router answers:
> "That's me! My MAC is `11:22:33:44:55:66`"

Ali's phone remembers this. This memory is called the **ARP Cache (ARP Table)**.

### How ARP Spoofing works (the trick):

The attacker **lies**. He sends fake "ARP Reply" packets:

**To Ali's phone:**
> "Hey Ali! The router's IP `192.168.18.1`? That's MY MAC address! `AA:BB:CC:DD:EE:FF`"

**To the Router:**
> "Hey Router! Ali's IP `192.168.18.9`? That's MY MAC address! `AA:BB:CC:DD:EE:FF`"

Now both Ali and the Router think the attacker is the other person. **All traffic flows through the attacker.** This is called **ARP Cache Poisoning**.

The attacker keeps sending these fake messages every second so the real entries never get restored.

When the attacker stops (presses Ctrl+C), he sends the **correct** ARP information back so Ali and the Router can talk directly again. Nobody ever knew.

---

## 4. Folder & File Structure

```
shieldify-phase1/
│
├── requirements.txt              ← list of Python libraries to install
├── HOW_IT_WORKS.md               ← this file you are reading
│
├── legit-server/                 ← THE REAL UNIVERSITY PORTAL
│   ├── server.py                 ← the main web application
│   ├── portal.db                 ← SQLite database (student accounts)
│   └── templates/
│       ├── login.html            ← the login page students see
│       └── portal.html           ← the student dashboard after login
│
├── attacker/                     ← THE ATTACKER'S TOOLS
│   ├── arp_spoof.py              ← poisons the network (the trick)
│   ├── proxy.py                  ← intercepts and logs credentials
│   └── dashboard.py              ← attacker's live stolen-creds screen
│
└── logs/                         ← auto-created when attack starts
    ├── attack_active.flag        ← a signal file: attack is ON
    └── stolen_creds.txt          ← all stolen passwords saved here
```

### What talks to what:

```
legit-server/server.py   port 8082 (internal, not visible to victim)
attacker/proxy.py        port 8080 (victim connects here, thinks it's the real server)
attacker/dashboard.py    port 9000 (attacker's browser only)
attacker/arp_spoof.py    no port   (sends raw network packets)
```

---

## 5. Programming Language Used

**Python 3.13** — everything is written in Python.

Python is used because:
- It has **Scapy**, a powerful library for making and sending raw network packets (needed for ARP spoofing)
- It has **Flask**, a simple library to make web servers quickly
- It has built-in **socket** library for making a raw TCP proxy without needing any extra tools

---

## 6. Libraries Used

| Library | What it does | Used in |
|---|---|---|
| **scapy** | Lets us craft and send raw ARP network packets | `arp_spoof.py` |
| **flask** | Micro web framework — makes the website and dashboard | `server.py`, `dashboard.py` |
| **werkzeug** | Comes with Flask — used to hash and check passwords securely | `server.py` |
| **sqlite3** | Built into Python — stores student accounts in a database file | `server.py` |
| **socket** | Built into Python — lets us write a raw TCP proxy | `proxy.py` |
| **threading** | Built into Python — handles many victims at same time | `proxy.py` |
| **urllib.parse** | Built into Python — reads form data from HTTP POST body | `proxy.py` |
| **subprocess** | Built into Python — runs `ping` and `ipconfig` commands | `arp_spoof.py` |
| **pathlib** | Built into Python — handles file paths cleanly | everywhere |

Install the non-built-in libraries with:
```
pip install -r requirements.txt
```

---

## 7. File 1 — `legit-server/server.py` (The Real Bank)

Think of this as the **real university website**. It is not evil — it is the innocent target.

### What it does:

- Creates a **SQLite database** (`portal.db`) with 5 fake student accounts
- Each student has a **roll number** and a **hashed password** (password is scrambled using `werkzeug` so nobody can read it directly from the database)
- Shows a **login page** — student enters roll number + password
- If correct → redirects to their **personal portal page** with their name, CGPA, courses
- If wrong → shows error message
- Has a `/logout` route to clear the session

### Pre-seeded student accounts:

| Roll Number | Password |
|---|---|
| 2021-CS-001 | ali123 |
| 2021-CS-002 | sara456 |
| 2022-EE-010 | bilal789 |
| 2022-SE-005 | nimra321 |
| 2023-CS-033 | usman654 |

### Two modes it can run in:

**Mode 1 — Standalone (no attacker):**
```
python server.py
```
Listens on `0.0.0.0:8080` — anyone on the network can open it in their browser.

**Mode 2 — Behind proxy (with attacker):**
```
$env:BEHIND_PROXY="1"
python server.py
```
Listens only on `127.0.0.1:8082` — hidden from the network. Only the proxy on the same machine can reach it.

### Key code explained simply:

```python
# This creates the database table and fills it with students
def init_db():
    ...

# This checks the login form data
@app.route("/login", methods=["GET", "POST"])
def login():
    roll = request.form.get("roll_number")
    password = request.form.get("password")
    # Look up roll number in database
    student = db.execute("SELECT * FROM students WHERE roll_number = ?", (roll,))
    # check_password_hash compares typed password against stored scrambled version
    if check_password_hash(student["password_hash"], password):
        session["roll"] = roll   # remember logged in user
        return redirect("/portal")
```

### What makes it "realistic":

- Passwords are **hashed** (scrambled) in the database — even if someone steals the database file, passwords are not readable
- Uses **sessions** (like a temporary pass) so the browser stays logged in
- Wrong password = error message, not a crash
- Looks exactly like a real university portal with SSUET design

---

## 8. File 2 — `attacker/arp_spoof.py` (The Fake Postman)

This is the **core attack script**. It is what makes the victim's traffic come to us instead of going directly to the server.

### Simple analogy:

Imagine a postman delivers letters between houses. The evil postman lies to both houses:
- He tells **House A**: "To reach House B, give letters to ME"
- He tells **House B**: "To reach House A, give letters to ME"

Now all letters go through the evil postman. He reads them, then delivers them normally.

### What happens when you run it:

1. It asks you: **Victim IP** (the device you want to spy on)
2. It asks you: **Gateway IP** (your router — usually auto-detected)
3. It shows all network interfaces and asks which one to use (pick Wi-Fi)
4. It pings the victim and router to find their **MAC addresses**
5. It creates a **flag file** (`logs/attack_active.flag`) — this tells the proxy to start stealing
6. It enters a loop, sending fake ARP packets every **1 second** to both victim and router
7. When you press **Ctrl+C**: it sends the real MAC addresses back (restores everything) and deletes the flag file

### Key functions explained:

```python
def auto_detect_gateway():
    # Runs "ipconfig" and reads "Default Gateway" line
    # Returns your router's IP automatically
    ...

def get_mac(ip):
    # Step 1: ping the device to wake it up
    # Step 2: read "arp -a" output to find its MAC
    # Step 3: if not found, send a raw ARP probe using scapy
    ...

def spoof(target_ip, spoof_ip, target_mac):
    # Sends one fake ARP Reply packet
    # op=2 means "ARP Reply (is-at)"
    # "I am claiming that spoof_ip is at MY MAC address"
    pkt = ARP(op=2, pdst=target_ip, hwdst=target_mac, psrc=spoof_ip)
    sendp(Ether(dst=target_mac) / pkt)

def restore(target_ip, real_ip, target_mac, real_mac):
    # Sends 5 correct ARP replies to undo the damage
    # Sets hwsrc to the real MAC so the victim rebuilds its correct ARP table
    ...
```

### The main loop:

```python
while True:
    spoof(victim_ip, gateway_ip, victim_mac)   # Lie to victim: "I am the router"
    spoof(gateway_ip, victim_ip, gateway_mac)   # Lie to router: "I am the victim"
    time.sleep(1)                               # Wait 1 second, repeat forever
```

### The flag file system:

The `logs/attack_active.flag` file is a simple signal:
- **File exists** → attack is ON → proxy steals credentials
- **File missing** → attack is OFF → proxy just forwards silently

This lets the **proxy** know whether to log credentials or not.

---

## 9. File 3 — `attacker/proxy.py` (The Spy in the Middle)

This is the **middle-man**. It sits between the victim and the real server.

### Simple analogy:

Imagine you are whispering a secret to your friend through a pipe. The spy puts his ear on the pipe, listens to the secret, then lets it continue through. You and your friend never know.

The proxy does exactly this for HTTP web traffic.

### How it works:

1. Listens on **port 8080** — the same port the victim's browser connects to
2. ARP spoofing already redirected the victim's traffic to this machine
3. When a request arrives:
   - If it is a **POST /login** (the login form being submitted): extract and log the credentials
   - Then **forward the exact same request** to the real server at `127.0.0.1:8082`
4. Gets the response from the real server and sends it back to the victim
5. Victim gets the exact right response — they log in successfully, see their portal, no idea anything happened

### Key functions explained:

```python
def read_full_request(sock):
    # Reads all bytes of the HTTP request, including the body
    # (The body contains the form data: roll number + password)
    ...

def extract_creds(body):
    # The login form sends data like: roll_number=2021-CS-001&password=ali123
    # urllib.parse.parse_qs splits this into a dictionary
    # Returns (roll, password)
    ...

def log_stolen(roll, password):
    # Prints in RED to the terminal
    # Writes to logs/stolen_creds.txt with timestamp
    # Format: [STOLEN] Roll: 2021-CS-001 | Pass: ali123 | Time: 2026-04-07 22:00:00
    ...

def handle_client(client_sock, client_addr):
    # Called for every victim connection (in its own thread)
    # 1. Read the full HTTP request
    # 2. If POST /login → extract and log credentials
    # 3. Forward request to legit server
    # 4. Send real server's response back to victim
    ...
```

### Threading:

Every victim connection runs in its **own thread** so multiple victims can be handled at the same time:
```python
t = threading.Thread(target=handle_client, args=(client_sock, client_addr))
t.start()
```

### The is_attack_active() check:

```python
def is_attack_active():
    return ATTACK_FLAG.exists()   # True if logs/attack_active.flag exists
```

The proxy only steals credentials when `arp_spoof.py` is running. If `arp_spoof.py` is stopped, the flag file is deleted and the proxy just forwards silently. This is a safety feature for the demo — you can run the proxy without stealing.

---

## 10. File 4 — `attacker/dashboard.py` (The Attacker's Screen)

This is the **live display** for the attacker. Open it in the attacker's browser at `http://127.0.0.1:9000/`.

### What it shows:

- A dark, hacker-style screen
- **Status badge**: "ATTACK ON — stealing credentials" or "ATTACK OFF"
- A table of stolen credentials: Roll Number | Password | Time
- **Auto-refreshes every 3 seconds** — new stolen creds appear automatically

### How it works:

1. Flask serves a webpage at port 9000
2. Every page load → reads `logs/stolen_creds.txt`
3. Parses each `[STOLEN]` line into roll, password, and time
4. Builds an HTML table and returns it
5. The `<meta http-equiv="refresh" content="3">` tag makes the browser reload every 3 seconds

```python
def parse_creds_log():
    # Reads stolen_creds.txt line by line
    # Each line looks like: [STOLEN] Roll: X | Pass: Y | Time: Z
    # Splits on "Roll:", "Pass:", "Time:" to extract the values
    # Returns a list of dicts, newest first
    ...
```

The dashboard is **only accessible on the attacker's own machine** (`127.0.0.1:9000`) — the victim cannot open this URL.

---

## 11. The Log Files

### `logs/attack_active.flag`

- Created by `arp_spoof.py` when the attack starts
- Contains just the word `active`
- Deleted by `arp_spoof.py` when Ctrl+C is pressed
- Read by `proxy.py` and `dashboard.py` to know if the attack is on

### `logs/stolen_creds.txt`

- Created and written to by `proxy.py`
- Each stolen credential is one line:
  ```
  [STOLEN] Roll: 2021-CS-001 | Pass: ali123 | Time: 2026-04-07 22:00:00
  ```
- The dashboard reads this file every 3 seconds to update its display
- This file **persists** — credentials from previous attack sessions are still there

---

## 12. HTML Templates

### `legit-server/templates/login.html`

The login page that the victim sees. It looks like a real SSUET (Sir Syed University) portal:
- Navy blue header with university logo
- Roll number and password fields
- Submit button that sends a `POST` request to `/login`
- Error message area (shown if wrong password)

### `legit-server/templates/portal.html`

The page the victim sees after logging in:
- Shows their name, roll number, program, semester, CGPA
- Shows their enrolled courses
- A logout button

The victim has **no idea** their password was stolen. They logged in and see their own real information.

---

## 13. Ports — What listens where

| Port | Who uses it | Visible to victim? |
|---|---|---|
| **8080** | `proxy.py` — intercepts victim connections | YES — this is the port victim connects to |
| **8082** | `server.py` in proxy mode — real backend | NO — only on localhost |
| **9000** | `dashboard.py` — attacker's display | NO — only on localhost |

In **standalone mode** (no attacker), `server.py` also uses port **8080** and is visible to everyone.

---

## 14. How to Run — Step by Step

### Mode A: Run WITHOUT attacker (just the portal)

```
python legit-server/server.py
```

Open in browser: `http://192.168.x.x:8080/` (your WiFi IP shown at startup)

---

### Mode B: Run WITH the full attack

**Step 1 — Start the legit server (hidden, internal)**
```powershell
$env:BEHIND_PROXY="1"
python legit-server/server.py
```
Runs at `127.0.0.1:8082` — internal only.

**Step 2 — Start the intercepting proxy**
```powershell
python attacker/proxy.py
```
Listens on port `8080` — this is what the victim's browser hits.

**Step 3 — Start the dashboard (attacker's screen)**
```powershell
python attacker/dashboard.py
```
Open `http://127.0.0.1:9000/` in the attacker's browser.

**Step 4 — Start ARP spoofing (must run as Administrator)**
```powershell
python attacker/arp_spoof.py
```
Enter when asked:
- **Victim IP**: the IP of the device you are targeting (find with `arp -a`)
- **Gateway IP**: press Enter to accept auto-detected router IP
- **Interface**: press Enter for default, or choose the one with your WiFi IP from the list

**Attack is now running.** The victim goes to the server's URL, logs in, and their credentials appear on the dashboard.

**Press Ctrl+C on `arp_spoof.py`** to stop — it restores the network and cleans up.

---

## 15. Full Flow Diagram

```
BEFORE ATTACK:
──────────────
Victim Phone                    Router                 Legit Server
192.168.18.9       ──────────►  192.168.18.1  ──────►  server.py
                    (direct)                            port 8082


AFTER ARP POISONING:
────────────────────

arp_spoof.py sends fake ARP packets every 1 second:
  → Tells Victim:  "Router IP = Attacker's MAC"
  → Tells Router:  "Victim IP = Attacker's MAC"

Now traffic flows like this:

Victim Phone                    Attacker Laptop                    Router         Legit Server
192.168.18.9  ──── HTTP ────►  proxy.py (port 8080)  ──────────►  Router  ────►  server.py
                                    │                                               port 8082
                                    │ reads POST /login
                                    ▼
                               log_stolen()
                                    │
                                    ▼
                          logs/stolen_creds.txt
                                    │
                                    ▼
                          dashboard.py (port 9000)
                          [Attacker sees it live]


WHEN VICTIM LOGS IN:
────────────────────

1. Victim types roll=2021-CS-001, password=ali123 → hits Submit
2. Browser sends HTTP POST to http://attacker-ip:8080/login
   (victim thinks it's going to the real server — ARP fooled them)
3. proxy.py receives the POST, extracts roll + password
4. proxy.py writes to stolen_creds.txt: [STOLEN] Roll: 2021-CS-001 | Pass: ali123
5. proxy.py forwards the EXACT SAME POST to server.py at 127.0.0.1:8082
6. server.py verifies the real password, creates session, sends back 302 redirect
7. proxy.py forwards the 302 redirect back to the victim
8. Victim's browser follows redirect, sees their portal — everything looks normal
9. Attacker's dashboard at http://127.0.0.1:9000/ shows the stolen credential


WHEN ATTACK STOPS (Ctrl+C on arp_spoof.py):
────────────────────────────────────────────

1. arp_spoof.py sends 5 correct ARP replies to victim and router
2. Victim and router update their ARP caches with real MAC addresses
3. attack_active.flag file is deleted
4. proxy.py continues running but stealing stops (is_attack_active() returns False)
5. All traffic goes directly between victim and router again
6. Victim never knew anything happened
```

---

> **This project is for educational purposes only.**
> It demonstrates a real-world MITM attack on a controlled test network.
> The goal of Shieldify is to understand how such attacks work so that
> defences (like ARP inspection, HTTPS enforcement, HSTS) can be built and taught.
