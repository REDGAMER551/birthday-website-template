# 🎂 Birthday Scavenger Hunt Template

A fully customizable birthday scavenger hunt web application that turns a special day into an interactive adventure! Create a series of activities (eating, shopping, museum visits, etc.) where each location reveals a riddle leading to the next destination. Perfect for birthdays, anniversaries, or any special celebration!

## ⚠️ IMPORTANT: Security Notice

**This is a template with intentionally insecure default values for demonstration purposes.**

### Before Deploying to Production:

#### 🔴 **MUST CHANGE** (Critical):
- **`SECRET_KEY`** - Generate a strong random key:
  ```bash
  python -c "import secrets; print(secrets.token_hex(32))"
  ```
- **`PASSCODE=0000`** → Replace with a strong password
- **`ADMIN_PASSCODE=1111`** → Replace with a different strong password

#### 🟡 **HIGHLY RECOMMENDED** (Add Before Public Deployment):
- **Rate Limiting** - Prevents brute force attacks and bot spam (saves $$$ on cloud costs!)
- **CAPTCHA Protection** - Stops automated bots from flooding your app
- **Review [SECURITY.md](SECURITY.md)** - Complete security implementation guide

**Default credentials are intentionally weak to ensure you customize them. Do not skip this step!**

📖 **For complete security guidance, deployment instructions, and best practices, see [SECURITY.md](SECURITY.md)**

## 🎯 How It Works

This template creates an **interactive birthday adventure** where:

1. **Each page = One activity/location** (restaurant, museum, shopping mall, photobooth, etc.)
2. **Upload photos** - Users must upload at least one photo to unlock the riddle
3. **Solve a riddle** - After uploading photos, solve the riddle to discover the next location
4. **Sequential progression** - Can't skip ahead, must complete activities in order
5. **Final gallery page** - View all photos from the entire day organized by activity

**Key Mechanic:** Photos must be uploaded before the riddle appears! This ensures participants capture memories at each location before moving forward.

### Example Flow:
```
Login with passcode
    ↓
Birthday Letter (personalized message)
    ↓
Start Adventure (introduction)
    ↓
Activity 1: Lunch at a Restaurant 🍽️
    → Upload photos (riddle unlocks) → Solve riddle
    ↓
Activity 2: Museum Visit 🎨
    → Upload photos (riddle unlocks) → Solve riddle
    ↓
Activity 3: Photobooth Session 📸
    → Upload photos (choice unlocks) → Choose to continue
    → Solve riddle
    ↓
Activity 4: Shopping Spree 🛍️
    → Complete adventure
    ↓
Final Gallery: View all memories together 🎉
```

## ✨ Features

- 🔐 **Secure Login** with customizable passcode
- 🎪 **Activity-Based Pages** - Each page represents a real-world activity/location
- 🗺️ **Sequential Navigation** - Pages unlock only after solving riddles
- 📸 **Photo Uploads** - Capture memories at each location
- 🎁 **Interactive Riddles** - Clues that lead to the next destination
- 🖼️ **Photo Gallery** - View all uploaded photos organized by activity
- 🚫 **Access Control** - Prevents skipping ahead in the journey
- 🎨 **Fully Customizable** - Change activities, riddles, messages, and styling

## 💡 Customization Ideas

You can completely customize this template for **any occasion**:

### Birthday Adventures:
- 🍰 Brunch at favorite restaurant
- 🎨 Art museum or gallery visit
- 🎭 Theater show or concert
- 🛍️ Shopping at favorite stores
- 🎢 Amusement park visit
- 🍦 Ice cream parlor stop

### Anniversary Celebrations:
- 💐 Flower shop pickup
- 🍷 Wine tasting experience
- 🌅 Sunset viewing spot
- 🎵 Concert or music venue
- 🍝 Special dinner reservation

### Proposal Ideas:
- 📍 Significant location from relationship
- 🌳 Park or nature spot
- 🏛️ Museum or cultural site
- 🎆 Scenic overlook
- 💍 Final destination

**Each activity page can be customized to match your unique plan!**

## 🚀 Quick Start Guide

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Download or Clone this repository**
   ```bash
   # If using git
   git clone <your-repository-url>
   cd birthdayTemplate
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Application**
   ```bash
   python app.py
   ```

4. **Access the Website**
   - Open your browser and go to: `http://localhost:5000`
   - Default password: `0000` (unlocks first page only)
   - Admin password: `1111` (unlocks all pages for testing)

## 🎨 Customization Guide

### 1. Change the Password

The template comes with two default passwords:
- `0000` - Regular password (unlocks only the first page, users progress through riddles)
- `1111` - Admin password (unlocks all pages immediately for testing)

**Method 1: In app.py (Recommended)**
- Open [app.py](app.py:145-148)
- Find the `PASSWORD_CONFIG` dictionary:
  ```python
  PASSWORD_CONFIG = {
      '0000': ['birthday'],  # Default password - only birthday page
      '1111': PAGE_SEQUENCE.copy(),  # Admin password - all pages unlocked
  }
  ```
- Change the passwords or add new ones
- You can create multiple passwords that unlock different pages

**Method 2: Using Environment Variables**
- Create a `.env` file in the project root
- Add: `PASSCODE=your_password_here`
- Note: This only sets the default password in `CORRECT_PASSCODE`

### 2. Customize Activities & Pages

**The template includes pre-built activity pages that you can customize for YOUR adventure!**

#### Current Activities (Customize These!)

| Page | Template Type | Customization Tips |
|------|--------------|-------------------|
| **Birthday** | Birthday letter | Write your personal message ([templates/birthday.html](templates/birthday.html:88-94)) |
| **Start** | Adventure intro | Set the tone for your day ([templates/start.html](templates/start.html:24-38)) |
| **Activity 1 (makan.html)** | Example Activity | **Example page** - Use as reference for customization ([templates/makan.html](templates/makan.html:30-37)) |
| **Activity 2 (icecream.html)** | Base Template | Replace with YOUR activity ([templates/icecream.html](templates/icecream.html:31-44)) |
| **Activity 3 (picture.html)** | Base Template | Customize for YOUR activity ([templates/picture.html](templates/picture.html:31-44)) |
| **Activity 4 (shop.html)** | Base Template | Change to YOUR activity ([templates/shop.html](templates/shop.html:24-55)) |
| **Gallery** | Final memories | Edit final message ([templates/gallery.html](templates/gallery.html:110-119)) |

**Important:** Activity 1 (makan.html) is kept as a **complete example** showing how to customize an activity. Use it as a reference when customizing Activities 2-4!

#### How to Customize Each Activity:

**Example: Customize Activity 2 to "Museum Visit"**

1. **Open** [templates/icecream.html](templates/icecream.html)
2. **Change the title** (line 20): "Museum of Ice Cream" (or your activity name)
3. **Update icons** (line 26-28): Change ⭐✨🎉 to 🍦🍨🍧 (or your activity icons)
4. **Update the message** (line 31-32): Describe your museum/activity
5. **Add location details** (line 43-44): Your museum name and address
6. **Optional: Add image** (uncomment line 46-48, add your image to `static/images/`)
7. **Add your riddle** (line 136-139): Write a riddle leading to Activity 3
8. **Update riddle answer** in [app.py](app.py) (see section 3 below)
9. **Update navbar** (optional): Change emoji in [app.py](app.py:155) from 🎯 to 🍦 (or your activity emoji)

**You can change:**
- ✏️ Page titles and descriptions
- 🖼️ Images (add your own to `static/images/`)
- 🎨 Activity themes (restaurant → park, museum → beach, etc.)
- 🎯 Photo upload prompts
- 💬 Custom messages and quotes

### 3. Understanding Photo Upload & Riddle System

**🔒 How the Lock/Unlock System Works:**

On each activity page (Activities 1-4), the riddle section starts **locked**. Users must:

1. **Upload at least one photo** from the current activity
2. Once uploaded, the **riddle unlocks automatically**
3. Users can then **solve the riddle** to unlock the next activity page

This ensures participants capture memories at each location before moving forward!

**Note:** The START page is different - it has a riddle but no photo upload requirement.

### 4. Customize Riddles and Answers

**Each activity page can have a riddle that leads to the NEXT activity!**

Riddle answers are validated in [app.py](app.py). Here's how to customize them:

1. **Open [app.py](app.py)**
2. **Find the `RIDDLE_ANSWERS` dictionary** (around line 436-441):
   ```python
   RIDDLE_ANSWERS = {
       'start': None,              # No riddle (birthday -> start just needs button click)
       'makan': 'restaurant',      # Riddle on START page, answer unlocks MAKAN
       'icecream': 'museum',       # Riddle on MAKAN page, answer unlocks ICECREAM
       'picture': 'photobooth',    # Riddle on ICECREAM page, answer unlocks PICTURE
       'shop': 'shopping',         # Riddle on PICTURE page, answer unlocks SHOP
       'gallery': 'final',         # Riddle on SHOP page, answer unlocks GALLERY
   }
   ```

3. **Change the answers** to match YOUR activities:
   ```python
   RIDDLE_ANSWERS = {
       'start': None,
       'makan': 'beach',           # If next activity is beach picnic
       'icecream': 'arcade',       # If next activity is arcade
       'picture': 'cinema',        # If next activity is movie theater
       'shop': 'park',             # If next activity is park
       'gallery': 'final',         # Keep this as 'final'
   }
   ```

4. **Update the riddle text** in the HTML files to match:
   - Riddle on START page → hints at answer for 'makan'
   - Riddle on MAKAN page → hints at answer for 'icecream'
   - And so on...

**Example Workflow:**
1. Change activity name from "Museum" to "Arcade"
2. Update [app.py](app.py): `'icecream': 'arcade'`
3. Update previous page riddle to hint at "arcade"
4. User solves riddle → types "arcade" → unlocks arcade page!

**Tips:**
- Answers are **case-insensitive** ("BEACH" = "beach" = "Beach")
- Use **single words** (no spaces)
- Make riddles fun but not too hard!

### 5. Add Your Own Images

1. **Create the images folder** (if it doesn't exist):
   ```bash
   mkdir static/images
   ```

2. **Add your images** to `static/images/`

3. **Reference them in HTML templates**:
   ```html
   <img src="{{ url_for('static', filename='images/your-image.jpg') }}" alt="Description">
   ```

**Example locations where you might add images:**
- `templates/start.html` - Gift box section (commented out)
- `templates/icecream.html` - Location banner (line 45-47, currently commented)
- `templates/makan.html` - Restaurant photos
- `templates/birthday.html` - Birthday letter images

### 6. Customize Navbar Names & Emojis

The navigation bar displays activity names and emojis. To customize them:

**Update in [app.py](app.py:151-159)**, in the `PAGE_CONFIG` dictionary:
```python
PAGE_CONFIG = {
    'birthday': {'name': 'Home', 'emoji': '🎂', ...},
    'start': {'name': 'Start', 'emoji': '🚀', ...},
    'makan': {'name': 'Activity 1', 'emoji': '🍽️', ...},      # Change emoji to match your activity
    'icecream': {'name': 'Activity 2', 'emoji': '🍦', ...},   # e.g., 🍦 for ice cream, 🎨 for museum
    'picture': {'name': 'Activity 3', 'emoji': '📸', ...},    # e.g., 📸 for photobooth, 🎳 for bowling
    'shop': {'name': 'Activity 4', 'emoji': '🛍️', ...},      # e.g., 🛍️ for shopping, 🎮 for arcade
    'gallery': {'name': 'Gallery', 'emoji': '📸', ...},
}
```

**Tips:**
- Keep names short (1-2 words) for better mobile display
- Choose emojis that clearly represent each activity
- Navbar updates automatically - no need to modify navbar.html

## 🔧 Advanced Configuration

### Page Sequence

The order of pages is defined in [app.py](app.py:134-142):

```python
PAGE_SEQUENCE = [
    'birthday',   # Always first
    'start',
    'makan',
    'icecream',
    'picture',
    'shop',
    'gallery',    # Always last
]
```

You can reorder or rename these (advanced users only).

### Photo Upload Settings

In [app.py](app.py:42-43):
- `ALLOWED_EXTENSIONS` - File types allowed (png, jpg, jpeg, gif, webp)
- `MAX_FILE_SIZE` - Maximum file size (default: 100MB)

### Session Configuration

In [app.py](app.py:21-25):
- `SESSION_COOKIE_SECURE` - HTTPS only in production
- `SESSION_COOKIE_HTTPONLY` - Prevent JavaScript access
- `PERMANENT_SESSION_LIFETIME` - Session expiry time (default: 1 hour)

## 📱 Deployment Options

### Option 1: Local Network (Free)

Perfect for parties or events:

1. **Find your computer's IP address**:
   - Windows: Run `ipconfig` in Command Prompt
   - Mac/Linux: Run `ifconfig` in Terminal
   - Look for something like `192.168.1.x`

2. **Run the app**:
   ```bash
   python app.py
   ```

3. **Share with guests**:
   - Give them the URL: `http://YOUR_IP:5000`
   - Example: `http://192.168.1.100:5000`

**Note:** Everyone must be on the same WiFi network!

### Option 2: Deploy to Vercel (Recommended - Free + Persistent Photos)

**⚡ Vercel + Cloudflare R2** is the recommended deployment method for this template.

**Why Vercel?**
- ✅ **Free hosting** with automatic HTTPS
- ✅ **Global CDN** for fast access worldwide
- ✅ **Automatic deployments** from GitHub
- ✅ **Zero configuration** - works out of the box

**⚠️ Important**: Vercel requires **Cloudflare R2** for photo storage (local storage won't work on Vercel's serverless platform)

#### Quick Start

1. **Set up Cloudflare R2** (required for photo storage):
   - See **[R2_SETUP.md](R2_SETUP.md)** for complete guide
   - Takes ~5 minutes to create bucket and get credentials

2. **Deploy to Vercel**:
   - See **[VERCEL_DEPLOYMENT.md](VERCEL_DEPLOYMENT.md)** for complete guide
   - Push to GitHub → Import to Vercel → Add environment variables → Deploy!

3. **Cost**: FREE for hosting + ~$0.05/month for R2 storage

The template includes `vercel.json` configuration - just add your R2 credentials and deploy!

For detailed instructions, see: **[VERCEL_DEPLOYMENT.md](VERCEL_DEPLOYMENT.md)**

---

### Option 3: Other Cloud Platforms

#### **PythonAnywhere (Free - Local Storage Works)**

PythonAnywhere works with local file storage (no R2 required):

1. **Sign up** at [pythonanywhere.com](https://www.pythonanywhere.com)
2. **Upload your files** via the Files tab
3. **Create a virtual environment** and install requirements
4. **Configure web app** pointing to your `app.py`
5. **Photos will persist** in the `uploads/` folder

#### **Heroku (Paid)**

1. **Create `Procfile`**:
   ```
   web: gunicorn app:app
   ```

2. **Deploy**:
   ```bash
   heroku create your-app-name
   git push heroku main
   ```

3. **Set config vars**:
   ```bash
   heroku config:set PASSCODE=your_password
   ```

## 🗂️ File Structure

```
birthdayTemplate/
├── app.py                     # Main Flask application
├── vercel.json               # Vercel deployment configuration
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
├── templates/                # HTML templates
│   ├── login.html           # Login page
│   ├── birthday.html        # Birthday message page
│   ├── start.html           # Adventure start page
│   ├── makan.html           # Activity 1 (example page)
│   ├── icecream.html        # Activity 2 (base template)
│   ├── picture.html         # Activity 3 (base template)
│   ├── shop.html            # Activity 4 (base template)
│   ├── gallery.html         # Final photo gallery
│   └── navbar.html          # Navigation bar component
├── static/                  # Static assets
│   ├── css/
│   │   └── style.css      # Main stylesheet
│   ├── js/                # JavaScript files
│   └── images/            # Your custom images go here
├── uploads/               # Uploaded photos storage
├── photos_db.json         # Photo metadata database
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create this)
├── .gitignore            # Git ignore file
└── README.md             # This file
```

## 🔒 Security Features

- ✅ Passcode-protected login
- ✅ Secure session management
- ✅ HTTPOnly cookies
- ✅ CSRF protection (SameSite cookies)
- ✅ Sequential page access control
- ✅ URL manipulation prevention
- ✅ File type validation on uploads
- ✅ File size limits

## 🐛 Troubleshooting

### Photos not showing up?
- Check if the `uploads/` folder exists
- Verify file permissions
- Check browser console for errors

### Can't access website from other devices?
- Make sure you're using your computer's IP address, not `localhost`
- Verify all devices are on the same WiFi network
- Check if your firewall is blocking port 5000

### "Module not found" error?
- Run `pip install -r requirements.txt` again
- Make sure you're in the correct directory

### Riddle answer not working?
- Answers are case-insensitive
- Check for typos in [app.py](app.py) `RIDDLE_ANSWERS` dictionary
- Make sure there are no extra spaces

## 💡 Tips and Best Practices

1. **Test Before the Event**: Run through the entire experience to catch any issues
2. **Backup Photos**: Periodically copy the `uploads/` folder to a safe location
3. **Keep it Simple**: Don't overcomplicate riddles - you want them to be fun, not frustrating
4. **Add Personal Touches**: Use inside jokes, favorite memories, or special moments
5. **Set Clear Instructions**: Tell participants to upload at least one photo per location
6. **Have a Backup Plan**: Save a copy of answers in case someone gets stuck

## 📝 Customization Checklist

Before deploying for your event:

- [ ] Change the default password from `0000`
- [ ] Customize all page messages and riddles
- [ ] Add your own images to replace placeholders
- [ ] Update the final gallery message
- [ ] Test all riddles and answers
- [ ] Verify photo uploads work
- [ ] Test on mobile devices
- [ ] Share the URL with participants

## 🤝 Contributing

This is a template project. Feel free to fork and customize for your own celebrations!

## 📄 License

This project is provided as-is for personal use. Customize freely for your own events and celebrations!

## 🎉 Credits

Created as a birthday gift template. Modified and generalized for anyone to use for their special occasions!

---

**Need Help?** Check the code comments in [app.py](app.py) or the HTML template files for more detailed information about specific features.

**Have Fun!** 🎊 The best part of this project is seeing the joy it brings to your loved ones!
