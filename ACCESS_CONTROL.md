# Access Control & Sequential Navigation

## Overview
This application implements **strict sequential page access control** to prevent directory traversal and ensure users can only access pages they have legitimately unlocked through completing riddles and challenges.

## Security Model

### 1. **Sequential Page Flow**

Pages must be unlocked in a strict sequence:

```
Login → Birthday → Start → Makan → Ice Cream → Picture → Shop → Gallery
```

**Rules:**
- ✅ Cannot skip pages
- ✅ Cannot access future pages directly via URL
- ✅ Cannot unlock pages out of order
- ✅ Must complete riddles to progress
- ✅ Navigation only shows unlocked pages

### 2. **Page Access Enforcement**

#### Decorator: `@page_access_required(page_id)`

Every protected route uses this decorator:

```python
@app.route('/makan')
@page_access_required('makan')
def makan():
    # Only accessible if 'makan' is unlocked
    ...
```

**How it works:**
1. Checks if user is authenticated
2. Verifies page is in user's unlocked pages list
3. If not unlocked → Redirects to last unlocked page
4. If unlocked → Allows access

#### Example Security Flow:

```
User tries: /icecream
Current unlocked: ['birthday', 'start']
Result: Redirected to /start (last unlocked page)
```

### 3. **Unlock Mechanism**

#### Sequential Validation

The `unlock_page()` function enforces:

```python
def unlock_page(page_id):
    # Checks:
    # 1. Is prerequisite page unlocked?
    # 2. Is this the NEXT page in sequence?
    # 3. Not trying to skip pages?
```

**Example:**
```python
Unlocked: ['birthday', 'start']
Trying to unlock: 'makan' → ✅ Allowed (next in sequence)
Trying to unlock: 'icecream' → ❌ Blocked (skipping 'makan')
Trying to unlock: 'start' → ✅ Already unlocked
```

### 4. **Riddle Protection**

Pages are unlocked via API with riddle answer validation:

```javascript
// From frontend
fetch('/api/unlock-page', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        page: 'makan',
        answer: 'restaurant'
    })
})
```

**Server-side validation:**
```python
RIDDLE_ANSWERS = {
    'start': None,           # No riddle required
    'makan': 'restaurant',   # Requires correct answer
    'icecream': 'museum',    # Requires correct answer
    ...
}
```

## Page Configuration

### Page Sequence Definition

```python
PAGE_SEQUENCE = [
    'birthday',   # Always unlocked after login
    'start',      # Unlocked from birthday
    'makan',      # Riddle: "restaurant"
    'icecream',   # Riddle: "museum"
    'picture',    # Riddle: TBD
    'shop',       # Riddle: TBD
    'gallery',    # Final page
]
```

### Page Dependencies

```python
PAGE_CONFIG = {
    'birthday': {
        'name': 'Home',
        'requires': None,  # Starting page
    },
    'start': {
        'name': 'Start',
        'requires': 'birthday',  # Must have birthday unlocked
    },
    'makan': {
        'name': 'Makan',
        'requires': 'start',     # Must have start unlocked
    },
    ...
}
```

## Attack Prevention

### 1. **Direct URL Access**

**Attack:** User types `/gallery` directly in browser

**Prevention:**
```python
@page_access_required('gallery')
def gallery():
    # Decorator checks if 'gallery' is unlocked
    # If not → Redirect to last unlocked page
```

**Result:** User redirected to their last unlocked page

### 2. **Session Manipulation**

**Attack:** User tries to modify session to add pages

**Prevention:**
- Session stored server-side
- Signed with `SECRET_KEY`
- Cannot be modified by client
- `unlock_page()` validates sequence

**Result:** Invalid unlock attempts are blocked

### 3. **API Exploitation**

**Attack:** User calls `/api/unlock-page` with future pages

**Prevention:**
```python
def unlock_page(page_id):
    # Verifies sequential order
    max_unlocked_index = ...
    if page_index != max_unlocked_index + 1:
        return False  # Cannot skip pages
```

**Result:** Only next page in sequence can be unlocked

### 4. **Riddle Bypassing**

**Attack:** User tries to unlock page without correct answer

**Prevention:**
```python
if answer != RIDDLE_ANSWERS[page_to_unlock]:
    return jsonify({'error': 'Incorrect answer'}), 400
```

**Result:** Page remains locked

### 5. **Multiple Tab Exploitation**

**Attack:** User opens multiple tabs to access different pages

**Prevention:**
- Session shared across tabs (same browser)
- Each request validated independently
- `@page_access_required` checks every request
- Locked pages redirect regardless of tab

**Result:** All tabs respect unlock status

## Security Behaviors

### Scenario 1: Forced URL Access

```
User state: ['birthday', 'start'] unlocked
User action: Types /shop in address bar
System check: 'shop' not in unlocked pages
System action: Redirect to /start (last unlocked)
Result: Access denied
```

### Scenario 2: Sequential Unlocking

```
User state: ['birthday', 'start'] unlocked
User action: Solves riddle on /start page
API call: unlock-page with answer='restaurant'
System check:
  - Answer correct? ✅
  - 'makan' is next in sequence? ✅
  - 'start' is unlocked? ✅
System action: Add 'makan' to unlocked pages
Result: User can now access /makan
```

### Scenario 3: Skipping Pages

```
User state: ['birthday', 'start'] unlocked
User action: API call to unlock 'icecream'
System check:
  - 'icecream' requires 'makan' ✅
  - 'makan' is unlocked? ❌
  - Is 'icecream' next in sequence? ❌ (should be 'makan')
System action: Reject unlock attempt
Result: 'icecream' remains locked
```

### Scenario 4: Backward Navigation

```
User state: ['birthday', 'start', 'makan'] unlocked
User action: Clicks /start in navigation
System check: 'start' in unlocked pages? ✅
System action: Show /start page
Result: User can revisit unlocked pages
```

## Implementation Details

### Session Structure

```python
session = {
    'authenticated': True,
    'unlocked_pages': ['birthday', 'start', 'makan'],
    # New pages added via unlock_page() function only
}
```

### Unlock API Response

**Success:**
```json
{
    "success": true,
    "message": "Makan unlocked!",
    "next_url": "/makan"
}
```

**Failure:**
```json
{
    "success": false,
    "error": "Incorrect answer"
}
```

## Frontend Integration

### Riddle Submission Example

```javascript
async function submitRiddle(answer) {
    const response = await fetch('/api/unlock-page', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            page: 'makan',
            answer: answer
        })
    });

    const result = await response.json();

    if (result.success) {
        // Redirect to newly unlocked page
        window.location.href = result.next_url;
    } else {
        // Show error message
        alert(result.error);
    }
}
```

### Button Unlock (No Riddle)

```javascript
async function unlockNextPage() {
    const response = await fetch('/api/unlock-page', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            page: 'start'  // No riddle required for this transition
        })
    });

    const result = await response.json();
    if (result.success) {
        window.location.href = result.next_url;
    }
}
```

## Testing Access Control

### Test 1: Direct URL Access Prevention

```bash
1. Login to application
2. Navigate to /birthday (should work)
3. Type /gallery in address bar
4. Expected: Redirected to /birthday (last unlocked)
```

### Test 2: Sequential Unlocking

```bash
1. Login and reach /birthday
2. Click "Next" to unlock /start
3. On /start, solve riddle correctly
4. Expected: Unlocks /makan and redirects there
5. Try to access /icecream directly
6. Expected: Redirected to /makan (last unlocked)
```

### Test 3: Wrong Riddle Answer

```bash
1. Reach /start page
2. Submit incorrect riddle answer
3. Expected: Error message, page remains locked
4. Try accessing /makan directly
5. Expected: Redirected to /start
```

### Test 4: API Manipulation

```bash
1. Open browser console
2. Try: fetch('/api/unlock-page', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({page: 'gallery'})
  })
3. Expected: 403 error, page not unlocked
```

### Test 5: Backward Navigation

```bash
1. Unlock pages: birthday → start → makan
2. Click /start in navigation
3. Expected: Can access /start
4. Click /birthday in navigation
5. Expected: Can access /birthday
6. Try /icecream (not unlocked)
7. Expected: Redirected to /makan
```

## Configuration

### Adding New Riddles

Edit `RIDDLE_ANSWERS` in [app.py](app.py):

```python
RIDDLE_ANSWERS = {
    'start': None,
    'makan': 'restaurant',
    'icecream': 'museum',
    'picture': 'your_answer_here',  # Add your riddle answer
    'shop': 'your_answer_here',
    'gallery': 'your_answer_here',
}
```

### Changing Page Sequence

Edit `PAGE_SEQUENCE` in [app.py](app.py):

```python
PAGE_SEQUENCE = [
    'birthday',
    'new_page',  # Insert new pages
    'start',
    'makan',
    ...
]
```

Then update `PAGE_CONFIG`:

```python
PAGE_CONFIG = {
    'new_page': {
        'name': 'New Page',
        'emoji': '🎯',
        'url': '/new-page',
        'requires': 'birthday'
    },
    ...
}
```

## Security Checklist

Before deployment:
- [ ] All routes use `@page_access_required` decorator
- [ ] `PAGE_SEQUENCE` defines correct order
- [ ] `PAGE_CONFIG` has all dependencies
- [ ] Riddle answers are secure (not in client code)
- [ ] Navigation only shows unlocked pages
- [ ] No automatic page unlocking on route access
- [ ] API endpoint validates answers server-side
- [ ] Session properly configured (see [SECURITY.md](SECURITY.md))

## Debugging

### Check Unlocked Pages

Add to template:
```html
<p>Debug: {{ session.get('unlocked_pages', []) }}</p>
```

### Log Unlock Attempts

In `unlock_page()`:
```python
print(f"Unlock attempt: {page_id}")
print(f"Current unlocked: {session.get('unlocked_pages')}")
print(f"Success: {success}")
```

### Verify Page Access

```python
@app.route('/debug/access')
@login_required
def debug_access():
    return jsonify({
        'authenticated': session.get('authenticated'),
        'unlocked_pages': session.get('unlocked_pages', []),
        'can_access_makan': is_page_unlocked('makan'),
        'can_access_gallery': is_page_unlocked('gallery'),
    })
```

## Related Documentation

- [SECURITY.md](SECURITY.md) - Session security configuration
- [README.md](README.md) - General setup
- [DEPLOYMENT.md](DEPLOYMENT.md) - Deployment options

## Questions?

This access control system ensures a secure, sequential user experience where pages are unlocked only through legitimate progression. Users cannot skip ahead, manipulate sessions, or bypass riddles.
