# Beginner's Guide: Publishing Minot Events Hub Online (Free & Automated)

You do **not** need to rent a server, pay monthly hosting fees, or manually update anything. Here is how the three free pieces fit together:

1. **GitHub** — Free online home for your project's files.
2. **GitHub Actions** — A free cloud robot built into GitHub. Every **6 hours**, it wakes up, runs `scraper/sync.py` to pull fresh events from 5th FSS, MRPC, Visit Minot, etc., and rebuilds the calendar files.
3. **GitHub Pages** — Free web hosting built into GitHub that serves your `site/` folder to anyone on the internet at `https://<your-username>.github.io/minot-events/`.

---

## Step-by-Step Setup (Takes ~5 Minutes)

### 1. Create & Secure a Free GitHub Account (Important!)
- Go to [github.com](https://github.com) and sign up for a free account (or sign in).
- **Lock down your account right away** (this is the #1 way to protect visitors):
  - Use a strong, unique password saved in Apple Passwords or a password manager.
  - Go to GitHub **Settings -> Password and authentication** and turn on **Two-Factor Authentication (2FA)** using a **Passkey (Face ID / Touch ID)** or an **Authenticator app** (avoid SMS text codes).

### 2. Create a New Repository
- Click the **+** icon in the top-right corner of GitHub → **New repository**.
- **Repository name:** `minot-events`
- **Visibility:** **Public** *(GitHub Pages & unlimited Actions minutes are 100% free on public repos)*.
- Leave "Add a README" **unchecked** (we already have one).
- Click **Create repository**.

### 3. Push Your Project Folder to GitHub
Open Terminal on your Mac and run these commands (replace `YOUR_USERNAME` with your GitHub username):

```bash
cd "/Users/tylerprete/.gemini/antigravity/scratch/minot-events"
git init
git branch -M main
git add .
git commit -m "Initial Minot Events Hub"
git remote add origin https://github.com/YOUR_USERNAME/minot-events.git
git push -u origin main
```

### 4. Turn On GitHub Pages (One-Time Setting)
- In your GitHub repo page, click **Settings** (top tab) → **Pages** (left sidebar).
- Under **Build and deployment → Source**, choose **GitHub Actions**.
- That's it!

### 5. Turn On Automatic Bot Permissions (One-Time Setting)
- Still in **Settings**, click **Actions → General** (left sidebar).
- Scroll down to **Workflow permissions**, select **Read and write permissions**, and click **Save**.

### 6. Watch Your First Auto-Deploy!
- Click the **Actions** tab at the top of your repo.
- Click **Sync Minot Events & Deploy Site** → click **Run workflow** → **Run workflow**.
- In ~45 seconds, you'll see a green checkmark and your live website link (`https://YOUR_USERNAME.github.io/minot-events/`)!
- From that moment on, the bot runs automatically every 6 hours with zero manual effort.

---

## Optional Later: Custom Domain (e.g., `minotevents.org`)
If you ever want a cleaner link to share around base or on flyers/QR codes:
1. Buy a domain from **Cloudflare Registrar** or **Namecheap** (~$10–12/year).
2. In GitHub **Settings → Pages → Custom domain**, type your domain and enable **Enforce HTTPS**.
3. Add the 4 GitHub Pages DNS records at your registrar (GitHub walks you through the exact 4 numbers).

## How to Share Calendar Subscriptions
Once live, anyone (including your base rifle/pistol team!) can subscribe directly in Apple Calendar or Google Calendar using:
- **All Minot Events:** `https://YOUR_USERNAME.github.io/minot-events/data/minot-events.ics`
- **On-Base (Minot AFB) Only:** `https://YOUR_USERNAME.github.io/minot-events/data/on-base.ics`
- **Shooting Sports & MRPC Matches:** `https://YOUR_USERNAME.github.io/minot-events/data/shooting-sports.ics`
