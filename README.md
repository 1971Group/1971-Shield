
# 1971-Shield
<img width="957" height="475" alt="1971-Shield" src="https://github.com/user-attachments/assets/7252976c-17ef-4a28-bc15-f29eb7ff9db5" />

A lightweight Windows defensive monitor by **1971 Group**, focused on suspicious PowerShell activity associated with XWorm and other remote access trojans (RATs).

1971-Shield aims to help users identify and stop suspicious activity that could allow an attacker to connect to a device after a malicious payload has been run.

> **Important:** 1971-Shield is an early-stage defensive tool. It is not a guaranteed malware remover or a network firewall, and it cannot guarantee that a device is protected.

## Features

- Monitors PowerShell process activity
- Flags command-line patterns that may be suspicious
- Helps users review activity associated with potentially malicious payloads
- Provides an optional process-termination setting
- Displays status and alerts in the terminal

## Requirements

- Windows
- Python 3
- `psutil`

## Setup

1. Install Python 3 if it is not already installed.
2. Open Command Prompt in the project folder.
3. Install the required dependency:

   ```bash
   py -m pip install psutil
   ```

4. Run the monitor:

   ```bash
   py 1971-Shield.py
   ```

   Replace `1971-Shield.py` with the actual Python filename if it is different.

## Configuration

The `KILL_ALL_SHELLS` setting controls the optional kill-all behavior.

```python
KILL_ALL_SHELLS = False
```

To enable it, change `False` to `True`:

```python
KILL_ALL_SHELLS = True
```

**Use this setting with caution:** enabling it may terminate PowerShell sessions unrelated to suspicious activity and interrupt legitimate work. Keep it set to `False` unless you understand the consequences.

## Limitations

- A flagged command line is not proof that a process is malicious.
- A clean scan does not prove that a computer is safe.
- Terminating processes can interrupt legitimate programs or work.
- The current tool monitors local process activity; it does not directly block network connections or guarantee prevention of XWorm or other RAT activity.

## Disclaimer

1971-Shield is provided for defensive monitoring and educational use. You are responsible for reviewing any action before taking it. The project is provided “as is,” without guarantees of detection, protection, or fitness for a particular purpose.

## Credits

Developed by **[ķola](https://github.com/3vlx)**  
**1971 Group** — [GitHub](https://github.com/1971Group)
