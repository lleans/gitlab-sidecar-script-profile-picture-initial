# GitLab Initials Avatar Bot

Generates and uploads initials-based PNG avatars for GitLab users who still have the default Gravatar/identicon avatar. Users who have already uploaded a custom profile photo are never touched.

**Example:** A user named *Avery Lee* gets a circular avatar with `AL` on a deterministic colour background.

---

## How it works

- Connects to your GitLab instance via the Admin API
- Detects default avatars (Gravatar URL) vs custom uploads (`/uploads/-/system/user/avatar/…`)
- Generates a 200×200 PNG with bold white initials on a coloured circle (colour is deterministic per username)
- Uploads the PNG as the user's profile avatar
- Runs as two systemd units: a persistent webhook receiver and a manual oneshot bulk runner

---

## Requirements

- Ubuntu server running **GitLab 18.11.2** (Omnibus package)
- Python 3.10+
- A GitLab **admin personal access token** with `api` scope
- `fonts-dejavu-core` package (or the bundled `fonts/DejaVuSans-Bold.ttf` from this repo)

---

## Installation

### 1. Copy the project to the server

```bash
scp -r . your-user@gitlab-server:/tmp/gitlab-avatar-bot
```

Or clone from a remote repo:

```bash
ssh your-user@gitlab-server "git clone <repo-url> /tmp/gitlab-avatar-bot"
```

### 2. Create system user and deployment directory

```bash
sudo useradd --system --no-create-home --shell /usr/sbin/nologin gitlab-avatar
sudo mkdir -p /opt/gitlab-avatar-bot
sudo cp -r /tmp/gitlab-avatar-bot/. /opt/gitlab-avatar-bot/
sudo chown -R gitlab-avatar:gitlab-avatar /opt/gitlab-avatar-bot
```

### 3. Ensure the font is present

The font file is bundled in `fonts/DejaVuSans-Bold.ttf`. If it is missing on the server:

```bash
sudo apt-get install -y fonts-dejavu-core
sudo cp /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf /opt/gitlab-avatar-bot/fonts/
sudo chown gitlab-avatar:gitlab-avatar /opt/gitlab-avatar-bot/fonts/DejaVuSans-Bold.ttf
```

### 4. Create the virtualenv and install dependencies

```bash
sudo -u gitlab-avatar python3 -m venv /opt/gitlab-avatar-bot/venv
sudo -u gitlab-avatar /opt/gitlab-avatar-bot/venv/bin/pip install -r /opt/gitlab-avatar-bot/requirements.txt
```

### 5. Create `config.yaml`

```bash
sudo cp /opt/gitlab-avatar-bot/config.yaml.example /opt/gitlab-avatar-bot/config.yaml
sudo chown gitlab-avatar:gitlab-avatar /opt/gitlab-avatar-bot/config.yaml
sudo nano /opt/gitlab-avatar-bot/config.yaml
```

Set `gitlab_url` to your GitLab instance URL. All other defaults are fine to leave as-is.

```yaml
gitlab_url: https://gitlab.yourcompany.com   # ← change this
avatar_size: 200
font_size_two: 80
font_size_one: 100
upload_delay_ms: 200
webhook_port: 5123
color_palette:
  - "#1565C0"
  - "#00695C"
  # ... (10 colours total — edit freely)
```

### 6. Create `.env` with secrets

Generate an admin token in GitLab: **Edit profile → Access Tokens → New token**, name it `avatar-bot`, scope `api`.

Generate a random webhook secret:

```bash
openssl rand -hex 32
```

Create the `.env` file:

```bash
sudo bash -c 'cat > /opt/gitlab-avatar-bot/.env << EOF
GITLAB_TOKEN=glpat-xxxxxxxxxxxxxxxxxxxx
WEBHOOK_SECRET=paste-your-random-secret-here
EOF'
sudo chown gitlab-avatar:gitlab-avatar /opt/gitlab-avatar-bot/.env
sudo chmod 600 /opt/gitlab-avatar-bot/.env
```

Verify permissions:

```bash
sudo ls -la /opt/gitlab-avatar-bot/.env
# Expected: -rw------- 1 gitlab-avatar gitlab-avatar ...
```

### 7. Install and start the systemd units

```bash
sudo cp /opt/gitlab-avatar-bot/systemd/gitlab-avatar-webhook.service /etc/systemd/system/
sudo cp /opt/gitlab-avatar-bot/systemd/gitlab-avatar-bulk.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable gitlab-avatar-webhook.service
sudo systemctl start gitlab-avatar-webhook.service
```

Check it is running:

```bash
sudo systemctl status gitlab-avatar-webhook.service
# Expected: Active: active (running)
```

### 8. Configure the GitLab System Hook

1. Log in to GitLab as admin
2. Go to **Admin Area → System Hooks** (`/admin/hooks`)
3. Click **Add new webhook**
4. **URL:** `http://127.0.0.1:5123/hook`
5. **Secret token:** same value as `WEBHOOK_SECRET` in `.env`
6. **Triggers:** check **Member events** and **User events**
7. Click **Add system hook**
8. Click **Test → Member events** — you should see `Hook executed successfully: HTTP 200`

---

## Usage

### First run — bulk update all existing users

```bash
sudo systemctl start gitlab-avatar-bulk.service
sudo journalctl -u gitlab-avatar-bulk.service --no-pager
```

Expected output:

```
  skip  admin (custom avatar)
  done  alice.brown (AB)
  done  john.smith (JS)
  done  mary.clark (MC)

Done. 42/45 users updated.
```

Users who already have a custom-uploaded avatar are listed as `skip` and are not modified.

### Automatic — new users

Once the webhook service is running and the System Hook is configured, any new user account created in GitLab will automatically receive an initials avatar within seconds.

### Update a specific user manually

To regenerate the avatar for a single user by their GitLab user ID:

```bash
# Normal mode — skips if user has a custom avatar
sudo -u gitlab-avatar /opt/gitlab-avatar-bot/venv/bin/python /opt/gitlab-avatar-bot/avatar_gen.py --user 42

# Force mode — regenerates even if they already have an upload (e.g. after a name change)
sudo -u gitlab-avatar /opt/gitlab-avatar-bot/venv/bin/python /opt/gitlab-avatar-bot/avatar_gen.py --force-user 42
```

To find a user's ID: **Admin Area → Users**, click the user, and the ID is in the URL (`/admin/users/username`, then check the API or profile page).

### Re-run bulk at any time

The bulk run is idempotent — users who already have an initials avatar (or a custom photo) are skipped automatically.

```bash
sudo systemctl start gitlab-avatar-bulk.service
```

---

## Checking the logs

```bash
# Webhook service (live)
sudo journalctl -u gitlab-avatar-webhook.service -f

# Last bulk run
sudo journalctl -u gitlab-avatar-bulk.service --no-pager
```

---

## Known limitations

| Situation | Behaviour |
|---|---|
| User has a custom photo | Never touched — always skipped |
| User renames after getting an initials avatar | Webhook skips them (their upload URL looks the same as a custom photo). Use `--force-user <id>` to regenerate. |
| System/bot users (ghost, alert-bot) | Will receive initials avatars if they have a Gravatar URL. Harmless but visible. |
| Admin token rotated | Update `GITLAB_TOKEN` in `.env` and restart the webhook: `sudo systemctl restart gitlab-avatar-webhook.service` |

---

## Configuration reference

| Key | Default | Description |
|---|---|---|
| `gitlab_url` | *(required)* | Base URL of your GitLab instance |
| `avatar_size` | `200` | PNG dimensions in pixels (square) |
| `font_size_two` | `80` | Font size for two-letter initials |
| `font_size_one` | `100` | Font size for one-letter initials |
| `upload_delay_ms` | `200` | Delay between uploads in bulk mode (ms) |
| `webhook_port` | `5123` | Port the webhook receiver listens on (localhost only) |
| `color_palette` | 10 colours | List of hex colours; user colour is deterministic based on username |

Secrets go in `.env` only — never in `config.yaml`:

| Variable | Description |
|---|---|
| `GITLAB_TOKEN` | Admin personal access token (`glpat-…`) with `api` scope |
| `WEBHOOK_SECRET` | Random secret shared with GitLab System Hook |
