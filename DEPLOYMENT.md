# Deployment Guide

This guide covers different deployment options for the Birthday Scavenger Hunt Template.

## 🚀 Quick Start Options

### Option 1: Local Development (Easiest)

Perfect for testing and development:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py

# Access at http://localhost:5000
```

**Pros:**
- ✅ Quick setup
- ✅ Easy to customize and test
- ✅ Photos persist locally in `uploads/` folder

**Cons:**
- ❌ Only accessible from your computer
- ❌ Requires Python installation

---

### Option 2: Docker Deployment (Recommended for Events)

Best for hosting at parties or events on your local network:

#### Prerequisites
- Docker Desktop installed and running
- Docker Compose installed

#### Steps

1. **Create environment file** (optional):
   ```bash
   cp .env.example .env
   # Edit .env to customize password and secret key
   ```

2. **Start the application**:
   ```bash
   docker-compose up -d
   ```

3. **Access the website**:
   - From the host computer: `http://localhost:5000`
   - From other devices on the same network: `http://YOUR_IP:5000`

   To find your IP:
   - **Windows**: Run `ipconfig` in Command Prompt
   - **Mac/Linux**: Run `ifconfig` in Terminal

4. **Stop the application**:
   ```bash
   docker-compose down
   ```

**Pros:**
- ✅ Photos persist in Docker volumes
- ✅ Accessible from any device on the same WiFi
- ✅ Professional deployment setup
- ✅ Consistent environment

**Cons:**
- ❌ Requires Docker installation
- ❌ Only accessible on local network (unless port-forwarded)

---

### Option 3: Cloud Deployment

Deploy to the internet so anyone can access from anywhere:

#### **A. PythonAnywhere (Free, Photos Persist)**

Best free option for persistent photo storage:

1. **Sign up** at [pythonanywhere.com](https://www.pythonanywhere.com)
2. **Upload project files** via the Files tab
3. **Create virtual environment**:
   ```bash
   mkvirtualenv --python=/usr/bin/python3.10 birthday-env
   pip install -r requirements.txt
   ```
4. **Configure web app**:
   - Go to Web tab → Add a new web app
   - Choose Manual configuration
   - Set Python version to 3.10
   - Point WSGI file to your `app.py`
5. **Set environment variables**:
   - In Web tab, add variables in virtualenv section
   - Set `PASSCODE=your_password`
6. **Reload web app**

**Pros:**
- ✅ FREE forever
- ✅ Photos persist in `uploads/` folder
- ✅ Accessible from anywhere
- ✅ Easy setup

**Cons:**
- ❌ Limited to 512MB storage on free tier
- ❌ App sleeps after inactivity (wakes on first request)

---

#### **B. Vercel (Free, Photos DO NOT Persist)**

**⚠️ WARNING:** Vercel uses serverless functions with **ephemeral file systems**. Uploaded photos will **NOT persist** between sessions or function restarts.

Use Vercel **only if**:
- You don't need photo persistence
- You want instant deployment
- You just want to demo the site

**Setup:**

1. **Create `vercel.json`**:
   ```json
   {
     "builds": [
       {
         "src": "app.py",
         "use": "@vercel/python"
       }
     ],
     "routes": [
       {
         "src": "/(.*)",
         "dest": "app.py"
       }
     ]
   }
   ```

2. **Install Vercel CLI**:
   ```bash
   npm install -g vercel
   ```

3. **Deploy**:
   ```bash
   vercel
   ```

4. **Set environment variables in Vercel dashboard**:
   - `PASSCODE=your_password`
   - `SECRET_KEY=your_secret_key`

**Pros:**
- ✅ Free
- ✅ Instant deployment
- ✅ Automatic HTTPS
- ✅ Accessible from anywhere

**Cons:**
- ❌ **Photos DO NOT persist** (deleted when serverless function restarts)
- ❌ Not suitable for actual events where photo persistence is needed

---

#### **C. Heroku (Paid)**

Photos can persist with add-ons:

1. **Create `Procfile`**:
   ```
   web: gunicorn app:app
   ```

2. **Deploy**:
   ```bash
   heroku create your-app-name
   git push heroku main
   ```

3. **Set environment variables**:
   ```bash
   heroku config:set PASSCODE=your_password
   heroku config:set SECRET_KEY=your_secret_key
   ```

**Pros:**
- ✅ Reliable hosting
- ✅ Can add persistent storage with AWS S3 add-on
- ✅ Accessible from anywhere

**Cons:**
- ❌ No longer free (starts at $5/month)
- ❌ Requires credit card

---

## 📊 Deployment Comparison

| Option | Cost | Photo Persistence | Accessibility | Setup Difficulty |
|--------|------|------------------|---------------|-----------------|
| **Local Development** | Free | ✅ Yes | Local only | ⭐ Easy |
| **Docker (Local)** | Free | ✅ Yes | WiFi network | ⭐⭐ Medium |
| **PythonAnywhere** | Free | ✅ Yes | Internet | ⭐⭐ Medium |
| **Vercel** | Free | ❌ No | Internet | ⭐⭐ Medium |
| **Heroku** | $5+/month | ✅ With add-ons | Internet | ⭐⭐⭐ Advanced |

---

## 🔐 Security Considerations

### Before Deploying:

1. **Change the default password**:
   - Edit `app.py` line 37: Change `'0000'` to your password
   - Or set `PASSCODE` environment variable

2. **Set a secure SECRET_KEY**:
   - Generate a random key: `python -c "import secrets; print(secrets.token_hex(32))"`
   - Set it in `.env` file or environment variables

3. **Never commit secrets**:
   - `.env` files are already in `.gitignore`
   - Use `.env.example` as a template

4. **For production deployment**:
   - Set `FLASK_ENV=production` in environment variables
   - Use HTTPS (automatic with Vercel, PythonAnywhere, Heroku)

---

## 📁 File Locations by Deployment Type

### Local Development
- **Photos**: `./uploads/`
- **Metadata**: `./photos_db.json`

### Docker
- **Photos**: Docker volume mapped to `./uploads/`
- **Metadata**: Docker volume mapped to `./photos_db.json`

### PythonAnywhere
- **Photos**: `~/birthdayTemplate/uploads/`
- **Metadata**: `~/birthdayTemplate/photos_db.json`

### Vercel (Ephemeral)
- **Photos**: `/tmp/uploads/` (deleted on restart)
- **Metadata**: `/tmp/photos_db.json` (deleted on restart)

---

## 🆘 Troubleshooting

### Can't access from other devices?
1. Check if all devices are on the same WiFi
2. Use your computer's IP, not `localhost`
3. Check firewall settings (port 5000 should be open)

### Photos disappearing?
1. Using Vercel? Photos won't persist (use PythonAnywhere instead)
2. Check if `uploads/` folder has write permissions
3. Check if `photos_db.json` exists and is writable

### Docker container won't start?
1. Check if port 5000 is already in use
2. Run `docker-compose logs` to see error messages
3. Ensure Docker Desktop is running

---

## 🎯 Recommendation

For the best experience:

- **Testing locally**: Use `python app.py`
- **Hosting an event**: Use Docker deployment on local network
- **Permanent online hosting**: Use PythonAnywhere (free with persistence)
- **Quick demo only**: Use Vercel (but photos won't persist)

---

Need more help? Check the main [README.md](README.md) for customization instructions!
