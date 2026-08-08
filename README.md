<div align="center">

# 🔐 CipherQR Local

### Local Network File Transfer • Messaging • Multi-Device WebRTC Audio/Video

**QR pairing • Large-file transfer • Local HTTPS • Multi-device • Group audio/video calls • Modern responsive UI**

<br>

[![GitHub stars](https://img.shields.io/github/stars/ebubekirbastama/CipherQR-Transfer-Call?style=for-the-badge&logo=github&color=gold)](https://github.com/ebubekirbastama/CipherQR-Transfer-Call/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/ebubekirbastama/CipherQR-Transfer-Call?style=for-the-badge&logo=github)](https://github.com/ebubekirbastama/CipherQR-Transfer-Call/network/members)
[![GitHub issues](https://img.shields.io/github/issues/ebubekirbastama/CipherQR-Transfer-Call?style=for-the-badge&logo=github)](https://github.com/ebubekirbastama/CipherQR-Transfer-Call/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/ebubekirbastama/CipherQR-Transfer-Call?style=for-the-badge&logo=github)](https://github.com/ebubekirbastama/CipherQR-Transfer-Call/commits/main)

<br>

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-UI-E34F26?style=flat-square&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-Responsive-1572B6?style=flat-square&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E?style=flat-square&logo=javascript&logoColor=000)
![WebRTC](https://img.shields.io/badge/WebRTC-Audio%20%26%20Video-333333?style=flat-square&logo=webrtc&logoColor=white)
![HTTPS](https://img.shields.io/badge/HTTPS-Local%20TLS-009688?style=flat-square&logo=letsencrypt&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-Supported-0078D4?style=flat-square&logo=windows11&logoColor=white)
![Android](https://img.shields.io/badge/Android-Browser-3DDC84?style=flat-square&logo=android&logoColor=white)
![LAN](https://img.shields.io/badge/Network-Local%20LAN-7C3AED?style=flat-square)
![No CDN](https://img.shields.io/badge/CDN-Not%20Required-success?style=flat-square)
![License](https://img.shields.io/badge/License-Apache%202.0-D22128?style=flat-square&logo=apache&logoColor=white)

</div>

---

<div align="center">

### 🔗 Repository

**GitHub:** `ebubekirbastama/CipherQR-Transfer-Call`

⭐ **Star** · 🍴 **Fork** · 🐛 **Issues** · 🔧 **Pull Requests**

</div>

---

## 📌 About

**CipherQR Local** is a local-network communication and transfer tool designed for devices on the same LAN/Wi‑Fi network.

QR codes are used primarily for **pairing**. After pairing, devices communicate over the local network, so there is no need to continuously scan QR frames or use a PC webcam.

The current version supports:

- 📱 Phone ↔ PC communication
- 🖥️ PC ↔ PC communication
- 👥 Multiple connected devices
- 💬 Text messaging
- 📦 Large-file transfer
- 📊 Animated transfer progress
- 🎙️ Audio calls
- 📹 Video calls
- 👥 Group audio/video meetings
- 🔐 Local HTTPS
- 🧩 QR-based device pairing
- 🛡️ Automatic Windows Firewall configuration
- 🎛️ Host-side participant controls
- ✨ Modern responsive device and camera UI

---

## ✨ Features

### 🔗 QR Pairing

CipherQR Local uses QR codes for fast device pairing.

1. Start CipherQR Local on the host PC.
2. The PC displays a pairing QR code.
3. Scan the QR code using the phone camera.
4. The phone opens the local CipherQR page.
5. The device becomes available in the connected-device list.

After pairing, file and message transfer happens over the LAN without repeated QR scanning.

---

### 🌐 Local Network Operation

- Works between devices on the same local network.
- Internet access is not required for normal local communication.
- PC webcam is not required.
- External CDN dependencies are not required by the application UI.
- Default service port: `8765`.
- Connected devices are listed automatically.
- Devices can be selected as transfer or call targets.

---

### 📱 Multi-Device Support

Multiple phones and computers can connect to the same CipherQR Local host.

Supported communication scenarios include:

- `PC → Phone`
- `Phone → PC`
- `PC → PC`
- `Phone → another connected device`
- `One PC → multiple meeting participants`

Connected devices are shown with a modern device-card interface:

- 📱 Phone icon
- 🖥️ PC icon
- ◉ Generic device icon
- Animated online indicator
- Device name
- Device role/status

---

## 💬 Messaging

CipherQR Local includes local text messaging between paired devices.

Features:

- Send text between connected devices
- Automatic incoming-message polling
- Incoming message history in the current session
- Sender name and time display
- Clear message panel
- Device-based target selection

---

## 📦 Large File Transfer

The original small-file limit has been removed.

CipherQR Local transfers large files in **4 MB chunks**, rather than loading the entire file into RAM.

### Transfer capabilities

- ✅ Large-file support
- ✅ Multi-GB file transfer
- ✅ 4 MB chunked upload
- ✅ Direct-to-disk server writing
- ✅ Animated progress bar
- ✅ Percentage display
- ✅ Transferred / total size
- ✅ Average transfer speed
- ✅ Download link on receiver

Example progress display:

```text
72.4% · 3.62 GB / 5.00 GB
84.7 MB/sn
```

> [!NOTE]
> There is no fixed 10 MB application limit anymore. The practical limit depends on available disk space, browser capabilities, operating-system limits, Wi‑Fi/LAN stability and transfer duration.

---

## 📊 Transfer Progress UI

Large-file transfers include an animated progress indicator showing:

- Transfer percentage
- Bytes / KB / MB / GB transferred
- Total file size
- Average transfer speed
- Completed state
- Transfer error state

The progress bar uses a moving gradient animation for better visual feedback.

---

## 🎙️ Audio Calls

CipherQR Local provides browser-based WebRTC audio calls over the local network.

Features:

- Separate **Audio Call** mode
- Microphone on/off
- Join with microphone disabled
- Call invitation
- Accept / reject flow
- Hang up
- Local peer-to-peer media transport

---

## 📹 Video Calls

Video calls are available separately from audio-only calls.

Features:

- Camera + microphone communication
- Join with camera disabled
- Enable/disable your own camera during the meeting
- Enable/disable your own microphone
- Remote participant video
- Local preview
- HTTPS secure-context support for browser media APIs

---

## 👥 Group Audio & Video Meetings

CipherQR Local supports multi-participant meetings.

The host can select more than one connected phone or PC and start:

- 🎙️ **Group Audio Call**
- 📹 **Group Video Call**

### Participant controls

The host PC can manage each participant separately:

- 🔇 Request microphone disable
- 🎙️ Request microphone enable
- 📷 Request camera disable
- 📹 Request camera enable
- 🚪 Remove participant from meeting

### Privacy behavior

A host cannot silently activate a microphone or camera that the participant has never granted access to.

If remote activation requires new media permission, the participant must approve it in the browser.

This behavior is intentional and follows browser security requirements.

---

## 🙈 Join Without Camera

Users may join a video meeting without enabling their camera.

Before joining:

- `Microphone enabled` can be turned on/off.
- `Camera enabled` can be turned on/off.

This makes it possible to join:

- As audio-only participant
- As listener
- Without camera
- Without microphone
- With both camera and microphone

Media can also be changed later during the session.

---

## 🖼️ Modern Meeting Interface

The meeting interface uses square participant tiles.

### Camera layout

- `1:1` square camera cards
- Centered participant grid
- `object-fit: cover`
- Center-focused crop
- Responsive layout
- Hover lift effect
- Soft glow / shadow effect
- Audio-only microphone avatar
- Participant name and connection state overlay
- Compact host moderation controls

The square layout keeps phone camera feeds visually consistent and prevents small narrow video panels.

---

## 🔒 Local HTTPS

Modern browsers restrict microphone and camera access on insecure origins such as:

```text
http://192.168.x.x
```

CipherQR Local therefore supports **local HTTPS**.

Example:

```text
https://192.168.2.169:8765
```

The application creates:

- A local CipherQR Root CA
- A server private key
- A local HTTPS server certificate
- A certificate containing the active LAN IP in its SAN field

If the PC LAN IP changes, the server certificate is regenerated for the new address.

---

## 📜 Android Certificate Setup

Audio/video calls require the CipherQR local root certificate to be trusted by the phone.

After starting the server, open:

```text
https://PC_IP:8765/ca
```

Download:

```text
CipherQR_Local_Root_CA.cer
```

On Android, the exact menu name can vary by manufacturer, but it is generally under:

```text
Settings
└── Security
    └── Encryption & credentials
        └── Install a certificate
            └── CA certificate
```

After installation:

1. Completely close Chrome.
2. Reopen Chrome.
3. Scan the CipherQR pairing QR code.
4. Allow microphone/camera access when requested.

> [!IMPORTANT]
> Never share `certs/cipherqr_root_ca.key`. It is the private key of the local CipherQR certificate authority.

---

## 🛡️ Automatic Windows Firewall Rule

`BASLAT.bat` and `BASLAT_YONETICI.bat` support automatic elevation.

On startup:

1. Administrator privileges are checked.
2. Windows UAC is opened when required.
3. CipherQR restarts with administrator privileges.
4. A Windows Firewall inbound rule is created.
5. TCP port `8765` is opened for the **Private** network profile.
6. The CipherQR Local server starts.

The firewall is **not** opened globally.

Only the application port is allowed for the intended private-network profile.

---

## 🚀 Installation

### Requirements

- Windows host PC
- Python 3.x
- Modern browser
- Phone / second PC on the same LAN
- Chrome / Edge or compatible browser for WebRTC
- Private LAN/Wi‑Fi connection

No third-party Python packages are required for the current server implementation.

---

## ▶️ Quick Start

Clone the repository:

```bash
git clone https://github.com/ebubekirbastama/CipherQR-Transfer-Call.git
cd CipherQR-Transfer-Call
```

Or download the repository as ZIP.

Then run:

```text
BASLAT.bat
```

Windows may ask for administrator permission.

Choose **Yes**.

CipherQR Local will:

- Configure its firewall rule
- Detect the LAN address
- Prepare local HTTPS certificates
- Start the Python server
- Open the PC interface
- Display the device-pairing QR

---

## 📂 Project Structure

```text
CipherQR-Transfer-Call/
│
├── index.html
├── cipherqr_local.py
├── BASLAT.bat
├── BASLAT_YONETICI.bat
├── README.md
│
├── certs/
│   ├── cipherqr_root_ca.crt
│   ├── cipherqr_root_ca.key
│   ├── cipherqr_server.crt
│   ├── cipherqr_server.key
│   └── CipherQR_Local_Root_CA.cer
│
├── cipherqr_files/
└── cipherqr_uploads/
```

Some runtime directories/files are generated automatically after startup.

---

## 🧠 Architecture

```mermaid
flowchart LR
    A[Host PC<br/>Python HTTPS Server]
    B[Phone 1<br/>Browser]
    C[Phone 2<br/>Browser]
    D[Second PC<br/>Browser]

    B -->|Pair / Messages / Files| A
    C -->|Pair / Messages / Files| A
    D -->|Pair / Messages / Files| A

    B <-->|WebRTC Media| C
    B <-->|WebRTC Media| D
    C <-->|WebRTC Media| D

    A -->|WebRTC Signaling| B
    A -->|WebRTC Signaling| C
    A -->|WebRTC Signaling| D
```

The Python server handles local coordination, signaling, file chunks and message routing.

WebRTC media is intended to flow directly between peers on the LAN.

---

## 🎥 WebRTC Architecture

The current group-call implementation uses a **mesh topology**.

For `N` participants, every participant may maintain media connections with multiple other participants.

### Recommended group size

The current architecture is most practical for approximately:

```text
2–5 participants
```

As participant count rises:

- CPU usage increases
- Upload bandwidth increases
- Wi‑Fi traffic increases
- Multiple video encoders/streams may reduce performance

For larger meetings, an SFU architecture such as **mediasoup**, **Janus** or another dedicated media server would be the appropriate next step.

---

## 🔐 Security Notes

CipherQR Local is designed for trusted local networks.

Current security-related behavior includes:

- Local HTTPS
- Locally generated Root CA
- Pairing token
- Private-network firewall rule
- Browser permission model for camera/microphone
- No silent remote camera activation
- No silent remote microphone activation

> [!WARNING]
> Do not expose port `8765` directly to the public Internet.

> [!IMPORTANT]
> The current project should not be described as end-to-end AES-encrypted messaging/file transfer unless application-layer encryption is explicitly reintroduced and audited. Current transport security is based primarily on the local HTTPS setup and local-network access controls.

---

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| 🐍 **Python 3** | Local server, routing, file chunks, signaling |
| 🌐 **HTML5** | Application structure |
| 🎨 **CSS3** | Responsive and modern UI |
| ⚡ **JavaScript** | Client logic, messaging, device state |
| 📹 **WebRTC** | Audio/video peer connections |
| 🔒 **TLS / HTTPS** | Secure browser context and local transport |
| 🔳 **QR Code** | Device pairing |
| 🪟 **Windows Batch** | Startup, UAC and firewall automation |
| 📱 **Android Browser** | Mobile client |

---

## 🗺️ Roadmap

Planned / possible future improvements:

- [ ] SFU-based large group meetings
- [ ] Screen sharing
- [ ] Drag & drop file sending
- [ ] Transfer pause / resume
- [ ] Interrupted-transfer recovery
- [ ] File checksum verification
- [ ] Persistent chat history
- [ ] Device rename interface
- [ ] Saved trusted-device list
- [ ] Incoming call ringtone
- [ ] Full-screen call mode
- [ ] Speaker selection
- [ ] Camera switch on mobile
- [ ] Desktop notification support
- [ ] Native Android client
- [ ] Windows desktop executable
- [ ] Optional application-layer end-to-end encryption

---

## 🐛 Troubleshooting

### Phone cannot open the PC address

Check:

- Both devices are on the same Wi‑Fi/LAN.
- The PC network profile is **Private**.
- `BASLAT.bat` is still running.
- TCP port `8765` is allowed.
- AP Isolation / Client Isolation is disabled in the router.
- The phone is not using a guest Wi‑Fi network.

---

### Camera / microphone is unavailable

Verify:

- CipherQR is opened over `https://`.
- CipherQR Root CA is installed on the phone.
- Chrome was restarted after certificate installation.
- Camera and microphone permissions were granted.
- Another application is not exclusively using the camera.

---

### Large-file transfer stops

Check:

- Free disk space on the host PC
- Wi‑Fi signal quality
- Browser tab remaining active
- PC sleep settings
- Firewall / antivirus behavior
- Available storage on the receiving side

---

## 📷 Screenshots

Create a `screenshots/` folder in the repository and add your application images using the following names.

<div align="center">

### 🖥️ Desktop Dashboard

![CipherQR Transfer Call Desktop Dashboard](screenshots/dashboard.png)

### 📱 Phone Pairing

![CipherQR Transfer Call Phone Pairing](screenshots/phone-pairing.png)

### 🔗 Connected Devices

![CipherQR Transfer Call Connected Devices](screenshots/connected-devices.png)

### 📦 Large File Transfer

![CipherQR Transfer Call Large File Transfer](screenshots/file-transfer.png)

### 📹 Group Video Call

![CipherQR Transfer Call Group Video Call](screenshots/group-video-call.png)

### 🎛️ Participant Controls

![CipherQR Transfer Call Participant Controls](screenshots/participant-controls.png)

</div>

> [!TIP]
> Recommended screenshot width for the README is approximately `1200–1600 px`. For phone screenshots, use a clean portrait capture and avoid exposing private IP addresses or pairing tokens in public screenshots.

---

## 🏷️ Suggested GitHub Topics

Add these topics from **About → Settings icon → Topics** on the repository page:

```text
python
javascript
html
css
webrtc
qr-code
file-transfer
local-network
lan
video-call
audio-call
group-call
p2p
https
windows
android
wifi
large-file-transfer
peer-to-peer
```

These topics make the repository easier to discover through GitHub search.

---

## 🤝 Contributing

Contributions, bug reports and feature requests are welcome.

1. Fork the repository.
2. Create a feature branch.

```bash
git checkout -b feature/my-feature
```

3. Commit your changes.

```bash
git commit -m "Add new feature"
```

4. Push the branch.

```bash
git push origin feature/my-feature
```

5. Open a Pull Request.

---

## ⭐ Support

If you find CipherQR Local useful, consider giving the repository a **Star ⭐**.

It helps the project become easier to discover and supports continued development.

<div align="center">

### ⭐ Star • 🍴 Fork • 🐛 Report issues • 🔧 Contribute

[![Star this repository](https://img.shields.io/github/stars/ebubekirbastama/CipherQR-Transfer-Call?style=social)](https://github.com/ebubekirbastama/CipherQR-Transfer-Call)
[![Fork this repository](https://img.shields.io/github/forks/ebubekirbastama/CipherQR-Transfer-Call?style=social)](https://github.com/ebubekirbastama/CipherQR-Transfer-Call/fork)

</div>

---

## 📄 License

This project is licensed under the **Apache License 2.0**.

[![License](https://img.shields.io/badge/License-Apache%202.0-D22128?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)

Under Apache License 2.0, the software may be used, modified and distributed subject to the terms of the license, including preservation of applicable copyright, license and NOTICE information.

See the [`LICENSE`](LICENSE) file for the complete license terms.

---

<div align="center">

**CipherQR Local**

Built for fast local device communication.

`QR Pairing` • `LAN Transfer` • `Large Files` • `HTTPS` • `WebRTC` • `Group Calls`

</div>
