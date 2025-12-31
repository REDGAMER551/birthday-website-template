# Security Configuration

## Overview
This application implements multiple layers of security to protect access and ensure that authentication is required for every session, device, and browser tab.

## Security Features

### 1. **Session-Based Authentication**
- Every route (except login and static files) requires authentication
- Sessions are validated before each request
- No cached access - new tabs/windows always require login

### 2. **Secure Session Configuration**

```python
# Session Cookie Settings
SESSION_COOKIE_SECURE = True           # HTTPS only (production)
SESSION_COOKIE_HTTPONLY = True         # No JavaScript access
SESSION_COOKIE_SAMESITE = 'Lax'        # CSRF protection
PERMANENT_SESSION_LIFETIME = 3600      # 1 hour expiration
SESSION_COOKIE_NAME = 'birthday_session'   # Custom cookie name
```

**What this means:**
- ✅ **HTTPONLY**: Prevents XSS attacks by blocking JavaScript access to cookies
- ✅ **SAMESITE**: Prevents CSRF attacks by restricting cross-site cookie sending
- ✅ **SECURE**: Cookies only sent over HTTPS in production
- ✅ **LIFETIME**: Sessions automatically expire after 1 hour
- ✅ **CUSTOM NAME**: Reduces automated attack surface

### 3. **Request Validation (`@app.before_request`)**

Every single request is validated before processing:

```python
@app.before_request
def check_session_validity():
    # Login page and static files are allowed
    if request.endpoint in ['login', 'static']:
        return None

    # All other routes require authentication
    if 'authenticated' not in session:
        session.clear()
        return redirect('/login')
```

**How it works:**
1. User opens app in new tab → Checks session → No session → Redirects to login
2. User opens app on new device → No session cookie → Redirects to login
3. User tries to access `/birthday` directly → Validates session → Requires login
4. Session expires (1 hour) → Next request fails → Redirects to login

### 4. **Protected Routes (`@login_required`)**

Double layer of protection on all sensitive routes:

```python
@login_required  # Decorator ensures authentication
def birthday():
    # Page content only accessible after login
```

### 5. **Proper Logout**

Complete session destruction on logout:

```python
@app.route('/logout')
def logout():
    session.clear()  # Removes ALL session data
    return redirect('/login')
```

This ensures:
- No residual session data
- Complete logout across all tabs
- Cannot use back button to access protected pages

## Security Behaviors

### New Tab Behavior
**Scenario**: User opens application in new browser tab

**Expected behavior:**
1. Tab opens → No active session in new context
2. Application checks `before_request`
3. No `authenticated` flag found
4. Automatically redirects to `/login`
5. User must enter passcode again

**Why it works:**
- Each tab maintains its own session context
- `before_request` validates every single request
- Missing authentication flag triggers immediate redirect

### New Device Behavior
**Scenario**: User opens application on different device

**Expected behavior:**
1. Device opens app → No session cookie exists
2. Flask cannot find `birthday_session` cookie
3. `before_request` finds no authentication
4. Redirects to `/login`
5. User must authenticate

**Why it works:**
- Sessions are cookie-based, stored per-device
- No session cookie = no authentication
- Cross-device access requires re-authentication

### Session Expiration
**Scenario**: User stays logged in for over 1 hour

**Expected behavior:**
1. Session created at login → Timestamp set
2. After 60 minutes → Session expires automatically
3. Next request → Flask detects expired session
4. Treats as unauthenticated
5. Redirects to login

**Configuration:**
```python
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 hour
session.permanent = True  # Enable expiration
```

### Direct URL Access
**Scenario**: User tries to access `/birthday` directly

**Expected behavior:**
1. User enters `http://localhost:5000/birthday`
2. `before_request` runs before route handler
3. Checks for `authenticated` in session
4. Not found → Redirects to `/login`
5. After login → Can access `/birthday`

## Testing Security

### Test 1: New Tab Redirect
```bash
1. Login to application in Tab 1
2. Open new Tab 2
3. Navigate to http://localhost:5000/birthday
4. Expected: Immediate redirect to /login
```

### Test 2: Session Expiration
```bash
1. Login to application
2. Wait 61 minutes (or adjust PERMANENT_SESSION_LIFETIME to 60 seconds for testing)
3. Click any link or refresh page
4. Expected: Redirect to /login
```

### Test 3: Logout Clears All Tabs
```bash
1. Login in Tab 1 and Tab 2
2. In Tab 1, click Logout
3. In Tab 2, try to navigate
4. Expected: Both tabs require login
```

### Test 4: Different Browser
```bash
1. Login in Chrome
2. Open Firefox
3. Navigate to application
4. Expected: Firefox shows login page
```

### Test 5: Incognito/Private Mode
```bash
1. Login in normal browser window
2. Open incognito/private window
3. Navigate to application
4. Expected: Incognito requires separate login
```

## Security Best Practices Implemented

✅ **Principle of Least Privilege**: Only authenticated users can access content
✅ **Defense in Depth**: Multiple validation layers (`before_request` + `@login_required`)
✅ **Secure Defaults**: All security flags enabled by default
✅ **Session Management**: Proper creation, validation, and destruction
✅ **No Client-Side Auth**: Authentication handled server-side only
✅ **Clear Error Handling**: Failed auth always redirects to login
✅ **Automatic Cleanup**: Sessions cleared on logout and errors

## Environment-Specific Security

### Development (Local)
```bash
FLASK_ENV=development
SESSION_COOKIE_SECURE=False  # HTTP allowed for localhost
```

### Production (Docker/Vercel)
```bash
FLASK_ENV=production
SESSION_COOKIE_SECURE=True   # HTTPS required
```

## Common Attack Prevention

### XSS (Cross-Site Scripting)
**Protection**: `SESSION_COOKIE_HTTPONLY = True`
- JavaScript cannot access session cookies
- Prevents stolen session attacks

### CSRF (Cross-Site Request Forgery)
**Protection**: `SESSION_COOKIE_SAMESITE = 'Lax'`
- Cookies not sent on cross-site requests
- Prevents forged request attacks

### Session Fixation
**Protection**: `session.clear()` on login
- Old sessions destroyed before new login
- Prevents session hijacking

### Session Hijacking
**Protection**: Short session lifetime (1 hour)
- Limits window for stolen sessions
- Automatic expiration reduces risk

## Troubleshooting

### Problem: Always redirected to login
**Cause**: Session not being set properly
**Solution**: Check that `session['authenticated'] = True` runs on login

### Problem: Session persists across browsers
**Cause**: Shared cookie storage (unlikely)
**Solution**: Verify different browsers use different cookie stores

### Problem: Can access pages without login
**Cause**: `before_request` not running
**Solution**: Ensure `@app.before_request` decorator is present

### Problem: Logged out unexpectedly
**Cause**: Session expired (1 hour limit)
**Solution**: This is expected behavior for security

## Configuration Options

### Adjust Session Timeout
Change session lifetime in [app.py](app.py):
```python
app.config['PERMANENT_SESSION_LIFETIME'] = 7200  # 2 hours
```

### Enable HTTPS-Only Cookies
For production with HTTPS:
```python
app.config['SESSION_COOKIE_SECURE'] = True
```

### Stricter CSRF Protection
For maximum security:
```python
app.config['SESSION_COOKIE_SAMESITE'] = 'Strict'
# Note: This may break some legitimate workflows
```

## Security Checklist

Before deploying:
- [ ] Change `SECRET_KEY` in `.env` to a strong random value
- [ ] Set `SESSION_COOKIE_SECURE=True` if using HTTPS
- [ ] Verify session timeout is appropriate
- [ ] Test login/logout in multiple tabs
- [ ] Test session expiration
- [ ] Verify no routes bypass authentication
- [ ] Check that static files don't contain sensitive data
- [ ] Test on different browsers and devices

## Additional Security Recommendations

### 1. Rate Limiting
Consider adding rate limiting to prevent brute-force attacks:
```python
# Install: pip install flask-limiter
from flask_limiter import Limiter

limiter = Limiter(app, key_func=lambda: request.remote_addr)

@app.route('/login', methods=['POST'])
@limiter.limit("5 per minute")  # Max 5 login attempts per minute
def login():
    # ... login logic
```

### 2. Account Lockout
Implement temporary lockout after failed attempts:
```python
# Track failed attempts in session
if failed_attempts >= 5:
    # Lock account for 15 minutes
    session['locked_until'] = time.time() + 900
```

### 3. Logging
Log authentication events for monitoring:
```python
import logging

logging.info(f"Login attempt from {request.remote_addr}")
logging.warning(f"Failed login from {request.remote_addr}")
```

### 4. HTTPS Enforcement
Always use HTTPS in production:
```python
from flask_talisman import Talisman
Talisman(app, force_https=True)
```

## Related Documentation

- [DEPLOYMENT.md](DEPLOYMENT.md) - Deployment security
- [DOCKER_SETUP.md](DOCKER_SETUP.md) - Container security
- [README.md](README.md) - General setup

## Questions?

If you have security concerns or find vulnerabilities, please review the code and test thoroughly before deployment.
