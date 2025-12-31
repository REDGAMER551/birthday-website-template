from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from functools import wraps
import os
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
from PIL import Image, ImageOps
import io
from datetime import datetime
import uuid
import json
import sys
import traceback

# Optional: Cloudflare R2 / S3-compatible storage
try:
    import boto3
    from botocore.client import Config
    R2_AVAILABLE = True
except ImportError:
    R2_AVAILABLE = False
    print("Warning: boto3 not installed. R2 storage will not be available.")

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-here-change-this-in-production')

# Secure session configuration
app.config['SESSION_COOKIE_SECURE'] = os.getenv('FLASK_ENV') == 'production'  # HTTPS only in production
app.config['SESSION_COOKIE_HTTPONLY'] = True  # Prevent JavaScript access to session cookie
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # CSRF protection
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # Session expires after 1 hour
app.config['SESSION_COOKIE_NAME'] = 'birthday_session'  # Custom session cookie name
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max request size

# Add error handler for debugging on Vercel
@app.errorhandler(500)
def internal_error(error):
    print(f"500 Error: {error}", file=sys.stderr)
    traceback.print_exc()
    return "Internal Server Error - Check Vercel logs for details", 500

# Legacy support
CORRECT_PASSCODE = os.getenv('PASSCODE', '0000')
ADMIN_PASSCODE = os.getenv('ADMIN_PASSCODE', '0000')

# Storage Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB

# Create uploads directory if it doesn't exist (use /tmp on Vercel)
try:
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
except Exception as e:
    print(f"Warning: Could not create upload folder: {e}")

# Photo metadata storage file
PHOTOS_DB_FILE = os.path.join(os.path.dirname(__file__), 'photos_db.json')

# ============================================
# CLOUDFLARE R2 CONFIGURATION (OPTIONAL)
# ============================================
# Enable R2 storage by setting USE_R2=true in your .env file
# and providing the required R2 credentials below

USE_R2 = os.getenv('USE_R2', 'false').lower() == 'true'

# R2 Configuration - Replace these with your Cloudflare R2 credentials
R2_ACCOUNT_ID = os.getenv('R2_ACCOUNT_ID', '')  # Your Cloudflare Account ID
R2_ACCESS_KEY_ID = os.getenv('R2_ACCESS_KEY_ID', '')  # R2 API Token Access Key
R2_SECRET_ACCESS_KEY = os.getenv('R2_SECRET_ACCESS_KEY', '')  # R2 API Token Secret
R2_BUCKET_NAME = os.getenv('R2_BUCKET_NAME', 'birthday-photos')  # Your R2 bucket name
R2_PUBLIC_URL = os.getenv('R2_PUBLIC_URL', '')  # Optional: Custom domain or R2.dev URL

# Initialize R2 client if enabled and credentials are provided
r2_client = None
if USE_R2 and R2_AVAILABLE:
    if R2_ACCOUNT_ID and R2_ACCESS_KEY_ID and R2_SECRET_ACCESS_KEY:
        try:
            r2_client = boto3.client(
                's3',
                endpoint_url=f'https://{R2_ACCOUNT_ID}.r2.cloudflarestorage.com',
                aws_access_key_id=R2_ACCESS_KEY_ID,
                aws_secret_access_key=R2_SECRET_ACCESS_KEY,
                config=Config(signature_version='s3v4'),
                region_name='auto'
            )
            print(f"✓ Cloudflare R2 storage initialized (Bucket: {R2_BUCKET_NAME})")
        except Exception as e:
            print(f"✗ Failed to initialize R2 client: {e}")
            USE_R2 = False
    else:
        print("✗ R2 credentials missing. Using local storage.")
        USE_R2 = False
elif USE_R2 and not R2_AVAILABLE:
    print("✗ boto3 not installed. Install with: pip install boto3")
    USE_R2 = False

if not USE_R2:
    print(f"✓ Using local storage: {UPLOAD_FOLDER}")

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def optimize_image(image_data, quality=100):
    """Process image: fix orientation and preserve original quality"""
    img = Image.open(io.BytesIO(image_data))

    # Store original format
    original_format = img.format or 'JPEG'

    # Fix orientation based on EXIF data (common issue with phone photos)
    # This automatically rotates the image to the correct orientation
    try:
        img = ImageOps.exif_transpose(img)
    except (AttributeError, KeyError, IndexError, TypeError):
        # If EXIF data is not available or image doesn't support it, just continue
        pass

    # Convert RGBA to RGB only for JPEG (JPEG doesn't support transparency)
    if original_format == 'JPEG' and img.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'P':
            img = img.convert('RGBA')
        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
        img = background

    # NO RESIZING - preserve original dimensions
    # NO COMPRESSION - use quality=100 (maximum quality)

    # Save image to bytes with original quality
    output = io.BytesIO()
    save_format = original_format if original_format in ['JPEG', 'PNG', 'WEBP', 'GIF'] else 'JPEG'

    if save_format == 'JPEG':
        img.save(output, format=save_format, quality=quality, optimize=False)
    elif save_format == 'PNG':
        img.save(output, format=save_format, compress_level=0)  # No compression
    else:
        img.save(output, format=save_format, quality=quality)

    output.seek(0)
    return output.getvalue()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'authenticated' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def page_access_required(page_id):
    """
    Decorator to enforce sequential page access.
    Users can only access pages they have unlocked.
    Prevents directory traversal and forced URL access.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # First check authentication
            if 'authenticated' not in session:
                return redirect(url_for('login'))

            # Initialize unlocked pages if not exists
            if 'unlocked_pages' not in session:
                session['unlocked_pages'] = ['birthday']

            # Check if user has unlocked this page
            if page_id not in session.get('unlocked_pages', []):
                # Redirect to the last unlocked page
                unlocked = session.get('unlocked_pages', ['birthday'])
                last_unlocked = unlocked[-1] if unlocked else 'birthday'
                return redirect(url_for(last_unlocked))

            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Define the strict sequential order of pages
PAGE_SEQUENCE = [
    'birthday',   # Starting page (always unlocked after login)
    'start',      # Unlocked from birthday page
    'makan',      # Unlocked via riddle from start page
    'icecream',   # Unlocked via riddle from makan page
    'picture',    # Unlocked via riddle from icecream page
    'shop',       # Unlocked via riddle from picture page
    'gallery',    # Final page, unlocked from shop
]

# Password configuration - each password unlocks pages up to a specific level
PASSWORD_CONFIG = {
    '0000': ['birthday'],  # Default password - only birthday page
    '1111': PAGE_SEQUENCE.copy(),  # Admin password - all pages unlocked
}

# Page configuration with metadata
PAGE_CONFIG = {
    'birthday': {'name': 'Home', 'emoji': '🎂', 'url': '/birthday', 'requires': None},
    'start': {'name': 'Start', 'emoji': '🚀', 'url': '/start', 'requires': 'birthday'},
    'makan': {'name': 'Activity 1', 'emoji': '🍽️', 'url': '/makan', 'requires': 'start'},
    'icecream': {'name': 'Activity 2', 'emoji': '🎯', 'url': '/icecream', 'requires': 'makan'},
    'picture': {'name': 'Activity 3', 'emoji': '🎯', 'url': '/picture', 'requires': 'icecream'},
    'shop': {'name': 'Activity 4', 'emoji': '🎯', 'url': '/shop', 'requires': 'picture'},
    'gallery': {'name': 'Gallery', 'emoji': '📸', 'url': '/gallery', 'requires': 'shop'},
}

def get_unlocked_pages(current_page=None):
    """Get list of unlocked pages for navigation"""
    if 'unlocked_pages' not in session:
        session['unlocked_pages'] = ['birthday']

    unlocked_list = []
    for page_id in session.get('unlocked_pages', []):
        if page_id in PAGE_CONFIG:
            page_info = PAGE_CONFIG[page_id].copy()
            page_info['active'] = (page_id == current_page)
            unlocked_list.append(page_info)

    return unlocked_list

def unlock_page(page_id):
    """
    Unlock a new page with strict validation.
    Only allows unlocking the NEXT page in sequence.
    Prevents skipping pages.
    """
    if 'unlocked_pages' not in session:
        session['unlocked_pages'] = ['birthday']

    # Already unlocked
    if page_id in session['unlocked_pages']:
        return True

    # Get the page requirements
    if page_id not in PAGE_CONFIG:
        return False

    required_page = PAGE_CONFIG[page_id]['requires']

    # Check if the required page is unlocked
    if required_page and required_page not in session['unlocked_pages']:
        # Cannot unlock this page yet
        return False

    # Verify sequential order - only allow next page in sequence
    unlocked = session['unlocked_pages']
    try:
        # Find the highest index in the sequence that's been unlocked
        max_unlocked_index = max([PAGE_SEQUENCE.index(p) for p in unlocked if p in PAGE_SEQUENCE])
        page_index = PAGE_SEQUENCE.index(page_id)

        # Only allow unlocking if it's the next page in sequence
        if page_index != max_unlocked_index + 1:
            return False
    except (ValueError, IndexError):
        return False

    # All checks passed, unlock the page
    session['unlocked_pages'].append(page_id)
    session.modified = True
    return True

def is_page_unlocked(page_id):
    """Check if a specific page is unlocked"""
    return page_id in session.get('unlocked_pages', ['birthday'])

def load_photos_db():
    """Load photos database from local JSON file"""
    try:
        if os.path.exists(PHOTOS_DB_FILE):
            with open(PHOTOS_DB_FILE, 'r') as f:
                return json.load(f)
        return []
    except Exception as e:
        print(f"Error loading photos database: {e}")
        traceback.print_exc()
        return []

def save_photos_db(photos):
    """Save photos database to local JSON file"""
    try:
        photos_json = json.dumps(photos, indent=2)
        with open(PHOTOS_DB_FILE, 'w') as f:
            f.write(photos_json)
        print(f"Saved {len(photos)} photos to local database")
    except Exception as e:
        print(f"Error saving photos database: {e}")
        traceback.print_exc()

def add_photo_to_db(photo_data):
    """Add a photo to the persistent database"""
    photos = load_photos_db()
    photos.append(photo_data)
    save_photos_db(photos)

def remove_photo_from_db(filename):
    """Remove a photo from the persistent database"""
    photos = load_photos_db()
    photos = [p for p in photos if p.get('filename') != filename]
    save_photos_db(photos)

def get_photos_by_page(page):
    """Get all photos for a specific page"""
    photos = load_photos_db()
    return [p for p in photos if p.get('page') == page]

@app.before_request
def check_session_validity():
    """
    Validate session before each request.
    This ensures that sessions are not shared across tabs/devices improperly.
    """
    # Allow access to login page and static files without authentication
    if request.endpoint in ['login', 'static']:
        return None

    # For all other routes, check if user is authenticated
    if request.endpoint and 'authenticated' not in session:
        # Clear any existing session data
        session.clear()
        return redirect(url_for('login'))

    return None

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None

    # If already authenticated, redirect to last visited page
    if 'authenticated' in session and request.method == 'GET':
        last_page = session.get('last_visited_page', 'birthday')
        # Verify the page is still unlocked
        if last_page in session.get('unlocked_pages', ['birthday']):
            return redirect(url_for(last_page))
        else:
            return redirect(url_for('birthday'))

    if request.method == 'POST':
        passcode = request.form.get('passcode', '')

        # Check if the passcode exists in PASSWORD_CONFIG
        if passcode in PASSWORD_CONFIG:
            # Store existing session data if available
            existing_unlocked = session.get('unlocked_pages', ['birthday'])
            last_visited = session.get('last_visited_page', 'birthday')

            # Clear any existing session data first
            session.clear()
            # Set authenticated flag
            session['authenticated'] = True
            session.permanent = True  # Make session persistent (respects PERMANENT_SESSION_LIFETIME)

            # Get the pages that this password unlocks
            unlocked_pages = PASSWORD_CONFIG[passcode].copy()

            # Merge with existing unlocked pages (user might have progressed further)
            # Keep the highest level of unlocked pages
            all_unlocked = set(existing_unlocked + unlocked_pages)

            # Sort by sequence to maintain order
            session['unlocked_pages'] = [page for page in PAGE_SEQUENCE if page in all_unlocked]

            # Determine redirect page - go to the highest unlocked page or last visited
            # Find the highest unlocked page in the sequence
            highest_unlocked_page = session['unlocked_pages'][-1] if session['unlocked_pages'] else 'birthday'

            # If last visited page is unlocked, go there, otherwise go to highest unlocked
            if last_visited and last_visited in session['unlocked_pages']:
                redirect_page = last_visited
            else:
                redirect_page = highest_unlocked_page

            return redirect(url_for(redirect_page))

        else:
            error = 'Incorrect passcode. Try again!'

    return render_template('login.html', error=error)

@app.route('/birthday')
@page_access_required('birthday')
def birthday():
    session['last_visited_page'] = 'birthday'
    session.modified = True
    unlocked_pages = get_unlocked_pages('birthday')
    return render_template('birthday.html', unlocked_pages=unlocked_pages)

@app.route('/start')
@page_access_required('start')
def start():
    session['last_visited_page'] = 'start'
    session.modified = True
    unlocked_pages = get_unlocked_pages('start')
    return render_template('start.html', unlocked_pages=unlocked_pages)

@app.route('/makan')
@page_access_required('makan')
def makan():
    session['last_visited_page'] = 'makan'
    session.modified = True
    # Get only makan page photos from persistent storage
    photos = get_photos_by_page('makan')
    unlocked_pages = get_unlocked_pages('makan')
    return render_template('makan.html', photos=photos, unlocked_pages=unlocked_pages)

@app.route('/icecream')
@page_access_required('icecream')
def icecream():
    session['last_visited_page'] = 'icecream'
    session.modified = True
    # Get only icecream page photos from persistent storage
    photos = get_photos_by_page('icecream')
    unlocked_pages = get_unlocked_pages('icecream')
    return render_template('icecream.html', photos=photos, unlocked_pages=unlocked_pages)

@app.route('/picture')
@page_access_required('picture')
def picture():
    session['last_visited_page'] = 'picture'
    session.modified = True
    # Get only picture page photos from persistent storage
    photos = get_photos_by_page('picture')
    unlocked_pages = get_unlocked_pages('picture')
    return render_template('picture.html', photos=photos, unlocked_pages=unlocked_pages)

@app.route('/shop')
@page_access_required('shop')
def shop():
    session['last_visited_page'] = 'shop'
    session.modified = True
    unlocked_pages = get_unlocked_pages('shop')
    return render_template('shop.html', unlocked_pages=unlocked_pages)

@app.route('/gallery')
@page_access_required('gallery')
def gallery():
    session['last_visited_page'] = 'gallery'
    session.modified = True
    # Get all photos from persistent storage
    all_photos = load_photos_db()

    # Organize photos by page type
    makan_photos = get_photos_by_page('makan')
    icecream_photos = get_photos_by_page('icecream')
    picture_photos = get_photos_by_page('picture')

    unlocked_pages = get_unlocked_pages('gallery')
    return render_template('gallery.html',
                         all_photos=all_photos,
                         makan_photos=makan_photos,
                         icecream_photos=icecream_photos,
                         picture_photos=picture_photos,
                         unlocked_pages=unlocked_pages)

# API endpoint to unlock next page (called from riddle/button)
@app.route('/api/unlock-page', methods=['POST'])
@login_required
def api_unlock_page():
    """
    API endpoint to unlock the next page in sequence.
    Requires answer verification for riddle-protected pages.
    """
    data = request.get_json()
    page_to_unlock = data.get('page')
    answer = data.get('answer', '').strip().lower()

    if not page_to_unlock:
        return jsonify({'success': False, 'error': 'Page not specified'}), 400

    # Define riddle answers for each page
    RIDDLE_ANSWERS = {
        'start': None,  # No riddle from birthday -> start
        'makan': 'restaurant',  # Unlocks from start page
        'icecream': 'museum',   # Unlocks from makan page
        'picture': 'photobooth',   # Unlocks from icecream page
        'shop': 'shopping',      # Unlocks from picture page (riddle answer)
        'gallery': 'final',   # Unlocks from shop page
    }

    # Check if page requires riddle answer
    if page_to_unlock in RIDDLE_ANSWERS and RIDDLE_ANSWERS[page_to_unlock] is not None:
        if answer != RIDDLE_ANSWERS[page_to_unlock]:
            return jsonify({'success': False, 'error': 'Incorrect answer'}), 400

    # Attempt to unlock the page
    success = unlock_page(page_to_unlock)

    if success:
        return jsonify({
            'success': True,
            'message': f'{PAGE_CONFIG[page_to_unlock]["name"]} unlocked!',
            'next_url': url_for(page_to_unlock)
        })
    else:
        return jsonify({
            'success': False,
            'error': 'Cannot unlock this page yet. Complete previous pages first.'
        }), 403

@app.route('/upload-photo', methods=['POST'])
@login_required
def upload_photo():
    if 'photo' not in request.files:
        return jsonify({'success': False, 'error': 'No photo provided'}), 400

    file = request.files['photo']
    page = request.form.get('page', 'makan')  # Get the page parameter, default to 'makan'

    if file.filename == '':
        return jsonify({'success': False, 'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'success': False, 'error': 'Invalid file type. Allowed: jpg, jpeg, png, gif, webp'}), 400

    try:
        # Read file data
        file_data = file.read()

        # Check file size
        if len(file_data) > MAX_FILE_SIZE:
            return jsonify({'success': False, 'error': 'File too large. Max size: 10MB'}), 400

        # Optimize image
        optimized_data = optimize_image(file_data)

        # Generate unique filename with page prefix
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        filename = f"{page}_{timestamp}_{unique_id}.jpg"

        # Save to storage (R2 or local)
        if USE_R2 and r2_client:
            # Upload to Cloudflare R2
            try:
                r2_client.put_object(
                    Bucket=R2_BUCKET_NAME,
                    Key=filename,
                    Body=optimized_data,
                    ContentType='image/jpeg'
                )
                # Generate public URL
                if R2_PUBLIC_URL:
                    photo_url = f"{R2_PUBLIC_URL.rstrip('/')}/{filename}"
                else:
                    photo_url = f"https://{R2_BUCKET_NAME}.{R2_ACCOUNT_ID}.r2.cloudflarestorage.com/{filename}"
            except Exception as e:
                print(f"R2 upload error: {e}")
                return jsonify({'success': False, 'error': f'Failed to upload to R2: {str(e)}'}), 500
        else:
            # Save to local file system
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            with open(file_path, 'wb') as f:
                f.write(optimized_data)
            photo_url = f"/photo/{filename}"

        # Store in persistent database
        photo_data = {
            'filename': filename,
            'url': photo_url,
            'timestamp': timestamp,
            'page': page,  # Store which page this photo belongs to
            'storage': 'r2' if USE_R2 else 'local'  # Track storage location
        }
        add_photo_to_db(photo_data)

        return jsonify({
            'success': True,
            'url': photo_url,
            'filename': filename,
            'message': 'Photo uploaded successfully!'
        })

    except Exception as e:
        print(f"Upload error: {e}")
        return jsonify({'success': False, 'error': 'Upload failed. Please try again.'}), 500

@app.route('/photo/<filename>')
@login_required
def serve_photo(filename):
    try:
        if USE_R2 and r2_client:
            # Serve from Cloudflare R2
            try:
                response = r2_client.get_object(Bucket=R2_BUCKET_NAME, Key=filename)
                return response['Body'].read(), 200, {'Content-Type': 'image/jpeg'}
            except Exception as e:
                print(f"R2 fetch error: {e}")
                return "Photo not found in R2", 404
        else:
            # Serve from local file system
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            if not os.path.exists(file_path):
                return "Photo not found", 404

            with open(file_path, 'rb') as f:
                return f.read(), 200, {'Content-Type': 'image/jpeg'}
    except Exception as e:
        print(f"Error serving photo: {e}")
        return "Photo not found", 404

@app.route('/delete-photo/<filename>', methods=['DELETE'])
@login_required
def delete_photo(filename):
    try:
        # Remove from persistent database
        remove_photo_from_db(filename)

        # Delete from storage (R2 or local)
        if USE_R2 and r2_client:
            # Delete from Cloudflare R2
            try:
                r2_client.delete_object(Bucket=R2_BUCKET_NAME, Key=filename)
            except Exception as e:
                print(f"R2 delete error: {e}")
                # Continue anyway, as the photo is removed from the database
        else:
            # Delete from local file system
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            if os.path.exists(file_path):
                os.remove(file_path)

        return jsonify({'success': True, 'message': 'Photo deleted successfully'})

    except Exception as e:
        print(f"Delete error: {e}")
        return jsonify({'success': False, 'error': 'Failed to delete photo'}), 500

@app.route('/clue/1')
@login_required
def clue_one():
    # Placeholder for first clue page
    return "First clue page coming soon!"

@app.route('/logout')
def logout():
    """
    Clear all session data and redirect to login.
    This ensures complete logout across all tabs.
    """
    session.clear()
    return redirect(url_for('login'))

# For Vercel serverless deployment
# The app object is automatically detected by Vercel

if __name__ == '__main__':
    app.run(debug=True)
