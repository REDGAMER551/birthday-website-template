# Navigation Pattern for Sequential Page Unlocking

## Overview
This document explains the pattern for implementing riddle-based navigation between pages in the birthday adventure application.

## Current Status

### ✅ Completed Pages
1. **birthday.html → start.html** - Uses "Done Reading" button
2. **start.html → makan.html** - Uses "Begin Your Adventure" button
3. **makan.html → icecream.html** - Uses riddle + "Next location" button

### ⏳ Needs Implementation
4. **icecream.html → picture.html** - Need to add riddle/button
5. **picture.html → shop.html** - Need to add riddle/button
6. **shop.html → gallery.html** - Need to add button

## The Pattern

### For Pages WITHOUT Riddles (Simple Navigation)

**Example: birthday.html**

```html
<button onclick="unlockNextPage()" class="done-btn">Done Reading</button>

<script>
async function unlockNextPage() {
    const response = await fetch('/api/unlock-page', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            page: 'start'  // Next page to unlock
        })
    });
    const result = await response.json();
    if (result.success) {
        window.location.href = result.next_url;
    } else {
        alert('Error: ' + result.error);
    }
}
</script>
```

### For Pages WITH Riddles (After Answer Validation)

**Example: makan.html**

```html
<!-- After riddle is solved correctly -->
<div class="correct-message" id="correctMessage">
    <button onclick="goToNextLocation()" class="btn-next-location">
        Next location is... 🍦
    </button>
</div>

<script>
async function goToNextLocation() {
    const response = await fetch('/api/unlock-page', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            page: 'icecream',        // Next page
            answer: 'museum'          // Answer for that page
        })
    });
    const result = await response.json();
    if (result.success) {
        window.location.href = result.next_url;
    }
}
</script>
```

## Riddle Answers Configuration

In `app.py`, the riddle answers are defined:

```python
RIDDLE_ANSWERS = {
    'start': None,           # No riddle - just button
    'makan': 'restaurant',   # Unlocks from start
    'icecream': 'museum',    # Unlocks from makan
    'picture': 'answer3',    # 🔴 UPDATE THIS
    'shop': 'answer4',       # 🔴 UPDATE THIS
    'gallery': 'answer5',    # 🔴 UPDATE THIS
}
```

## Step-by-Step Implementation

### For icecream.html → picture.html

1. **Open icecream.html template**
2. **Find the "Next location" link/button**
3. **Change from `<a>` to `<button>`:**
   ```html
   <!-- BEFORE -->
   <a href="/picture" class="btn-next-location">Next...</a>

   <!-- AFTER -->
   <button onclick="goToNextLocation()" class="btn-next-location">Next...</button>
   ```

4. **Add JavaScript function before `</script>`:**
   ```javascript
   async function goToNextLocation() {
       const response = await fetch('/api/unlock-page', {
           method: 'POST',
           headers: {'Content-Type': 'application/json'},
           body: JSON.stringify({
               page: 'picture',
               answer: 'your-actual-riddle-answer'  // Update this!
           })
       });
       const result = await response.json();
       if (result.success) {
           window.location.href = result.next_url;
       } else {
           alert('Error: ' + result.error);
       }
   }
   ```

5. **Update the answer in `app.py`:**
   ```python
   RIDDLE_ANSWERS = {
       ...
       'picture': 'your-actual-riddle-answer',  # Update this!
       ...
   }
   ```

### For picture.html → shop.html

**Same process as above:**
1. Find navigation button
2. Change to `<button onclick="goToNextLocation()">`
3. Add JavaScript function with:
   - `page: 'shop'`
   - `answer: 'your-shop-riddle-answer'`
4. Update `RIDDLE_ANSWERS` in app.py

### For shop.html → gallery.html

**Same process:**
1. Find navigation button
2. Change to `<button onclick="goToNextLocation()">`
3. Add JavaScript function with:
   - `page: 'gallery'`
   - `answer: 'your-gallery-answer'`
4. Update `RIDDLE_ANSWERS` in app.py

## CSS Considerations

If changing from `<a>` to `<button>`, ensure the class works for buttons.

Add to CSS if needed:
```css
.btn-next-location {
    border: none;
    cursor: pointer;
}
```

## Testing Checklist

After implementing each page:

- [ ] Can you navigate from previous page?
- [ ] Does the riddle validation work?
- [ ] Does wrong answer show error?
- [ ] Does correct answer unlock next page?
- [ ] Does navigation redirect properly?
- [ ] Can you NOT access future pages via URL?

## Security Features

All navigation now:
✅ Validates riddle answers server-side
✅ Enforces sequential unlocking
✅ Prevents URL manipulation
✅ Updates session on server
✅ Redirects unauthorized access

## Example Complete Flow

```
User Journey:
1. Login → birthday (always unlocked)
2. Read letter → Click "Done Reading" → Unlocks start
3. Click "Begin Adventure" → Unlocks makan
4. Upload photo → Riddle unlocked
5. Solve riddle (answer: dessert) → Click button → Unlocks icecream
6. Solve riddle → Unlocks picture
7. Solve riddle → Unlocks shop
8. Final button → Unlocks gallery

Security checks at each step prevent skipping!
```

## Quick Reference

| Current Page | Next Page | Button Text | Riddle Answer | Status |
|--------------|-----------|-------------|---------------|--------|
| birthday | start | Done Reading | None | ✅ Done |
| start | makan | Begin Adventure | None | ✅ Done |
| makan | icecream | Next location... 🍦 | museum | ✅ Done |
| icecream | picture | ??? | ??? | ⏳ TODO |
| picture | shop | ??? | ??? | ⏳ TODO |
| shop | gallery | ??? | ??? | ⏳ TODO |

## Important Notes

1. **Always update both files:**
   - Template HTML (add JavaScript function)
   - app.py (update RIDDLE_ANSWERS)

2. **Test the flow:**
   - Try direct URL access (should redirect)
   - Try wrong riddle answer (should fail)
   - Try correct answer (should unlock)

3. **Button vs Link:**
   - Use `<button onclick="...">` not `<a href="...">`
   - This ensures API call happens before navigation

4. **Error Handling:**
   - Always include try/catch
   - Show user-friendly error messages
   - Prevent button spam with `disabled` state

## Need Help?

The pattern is consistent across all pages. Just follow the examples from:
- [templates/birthday.html](templates/birthday.html) - Simple button unlock
- [templates/start.html](templates/start.html) - Button with API call
- [templates/makan.html](templates/makan.html) - Riddle + button unlock

All changes committed and pushed to GitHub!
