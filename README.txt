TALON 1.0.0 — private vault for Windows and Android
"Hide anything. Share everything."

Contents
  TalonSetup.exe       Windows 10/11 installer (per-user, no admin needed)
  Talon-1.0.0.apk      Android 10+ app (Android 10 = API 29 or newer)
  Talon-logo.png       Transparent-background red padlock emblem (no background), 512 x 512
  talon.ico            Windows icon
  README.txt           This file

------------------------------------------------------------------
1. WINDOWS
------------------------------------------------------------------
Run TalonSetup.exe and follow the wizard.

  * Installs for the current user into %LOCALAPPDATA%\Talon\App
  * Adds Start-menu and desktop shortcuts plus an uninstall entry
  * Requires Microsoft Edge WebView2 Runtime (the installer links to it
    if it is missing; Windows 11 and current Windows 10 already have it)
  * No administrator rights are required

First launch asks you to create a six-digit PIN. The app then shows a
20-character recovery key once. Write that key down and keep it
somewhere safe: it is the only way back in if you forget the PIN.

The encrypted vault lives in %LOCALAPPDATA%\Talon\Vault. The folder is
marked hidden and everything inside is AES-256-GCM ciphertext. Deleting
or moving that folder with the app closed is the same as deleting the
vault.

Uninstalling removes the program, shortcuts and startup entry but keeps
the Vault folder on purpose, so a reinstall can unlock the same files.
Remove %LOCALAPPDATA%\Talon\Vault manually for a clean wipe.

------------------------------------------------------------------
2. ANDROID
------------------------------------------------------------------
Copy Talon-1.0.0.apk to the phone, tap it, and allow installs from that
source when Android asks. Minimum version is Android 10 (API 29); target
is Android 14 (API 34). The APK is signed and can be updated in place
with a newer build signed by the same key.

  * Files are stored in the app's private area (files/vault), which is
    not readable by the gallery, file managers or other apps
  * The window uses FLAG_SECURE, so screenshots and the recent-apps
    preview are blocked while the vault is open
  * Auto-lock after 5 minutes in the background (adjustable), plus an
    immediate lock when the app is closed or the panic button is used
  * Android cannot hide files that live in other apps; import a file to
    move a protected copy into the Talon vault

The Android build is provided as a sideloadable APK, not a Play Store
listing. It has been compiled and static-checked here; this machine has
no Android device or emulator, so do a first-run check on your phone.

------------------------------------------------------------------
3. SHARING AND DOWNLOAD LINKS
------------------------------------------------------------------
Talon is its own file host: the Windows app and the Android app each run
a small HTTPS-free HTTP server on your local network and stream the
encrypted file, decrypting it on the fly for the recipient.

  * Open Share, pick files, and create a link
  * The link looks like http://192.168.x.x:47100/s/<token>
  * Anyone on the same Wi-Fi can open it in a normal browser; there is
    no size limit and no cloud upload, so even multi-GB videos work
  * Optional password, expiry time and download limit
  * Revoke a link at any time; the token stops working immediately
  * Keep Talon open while a link is being used. The PC or phone must
    stay awake and on the same network as the recipient

This is not a public internet relay. A recipient outside your Wi-Fi
cannot reach the link unless you forward the port or use a VPN. The
trade-off is that nothing ever leaves your device.

------------------------------------------------------------------
4. SECURITY MODEL
------------------------------------------------------------------
  * AES-256-GCM for file chunks, metadata and thumbnails
  * PBKDF2-SHA256, 150,000 iterations, derives a key-encryption key
    from the PIN; the random 256-bit master key is wrapped by it
  * Per-file random nonces, authenticated frames, tamper detection
  * Unlock key exists in memory only while the vault is unlocked
  * Changing the PIN re-wraps the master key; files are not re-encrypted
  * Recovery key is an independent 20-character key that unwraps the
    master key if the PIN is lost

There is no back door and no cloud account. If both the PIN and the
recovery key are lost, the data cannot be recovered.

------------------------------------------------------------------
5. TROUBLESHOOTING
------------------------------------------------------------------
Windows app does not start
  Install the WebView2 Runtime, then launch Talon again. Logs are in
  %LOCALAPPDATA%\Talon\logs\talon.log.

Share link does not open on another device
  Confirm both devices are on the same Wi-Fi, Talon is still running,
  and Windows Firewall allows Talon on private networks. The address
  shown in the Share card is the one to use.

Android says "App not installed"
  The APK is signed; if an older build with a different signing key is
  already installed, uninstall it first, then install this APK.

Forgot the PIN
  Choose "Recovery code" on the unlock screen and enter the 20-character
  key shown during setup.

------------------------------------------------------------------
6. BUILD FINGERPRINT
------------------------------------------------------------------
Product:   Talon 1.0.0
Windows:   .NET 8 WPF + WebView2, self-contained win-x64
Android:   com.talon.vault, versionCode 1, minSdk 29, targetSdk 34
Crypto:    AES-256-GCM / PBKDF2-SHA256 (150k)
