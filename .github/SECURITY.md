# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in this template, please report it responsibly:

### How to Report:
1. **DO NOT** open a public GitHub issue for security vulnerabilities
2. Use GitHub's private [Security Advisories](../../security/advisories/new) feature
3. Or email the repository maintainer directly (check repository for contact)

### What to Include:
- Description of the vulnerability
- Steps to reproduce the issue
- Potential impact assessment
- Suggested fix (if available)

We aim to respond to security reports within **48 hours**.

---

## Supported Versions

This template is actively maintained. Security updates will be released as needed.

| Version | Supported          |
| ------- | ------------------ |
| Latest  | :white_check_mark: |
| Older   | :x:                |

---

## Security Best Practices for Users

This is a **template for educational and personal use**. Before deploying to production:

### 🔴 Critical (MUST DO):
1. **Change all default credentials**
   - Generate strong `SECRET_KEY`: `python -c "import secrets; print(secrets.token_hex(32))"`
   - Replace `PASSCODE=0000` with strong password
   - Replace `ADMIN_PASSCODE=1111` with different strong password

2. **Review [SECURITY.md](../SECURITY.md)** in the root directory for complete security guide

3. **Set `FLASK_ENV=production`** when deploying

### 🟡 Highly Recommended (SHOULD DO):
1. **Add rate limiting** - Prevents brute force attacks
   - See [SECURITY.md](../SECURITY.md) for Flask-Limiter implementation

2. **Add CAPTCHA protection** - Stops bot spam
   - See [SECURITY.md](../SECURITY.md) for reCAPTCHA setup

3. **Enable HTTPS** - Use SSL/TLS certificates
   - Automatic on Vercel
   - Use Let's Encrypt for custom deployments

4. **Keep dependencies updated**
   - Enable Dependabot (see `dependabot.yml`)
   - Run `pip install --upgrade -r requirements.txt` monthly

### 🟢 Optional (NICE TO HAVE):
- Set up error logging (Sentry, LogDNA, etc.)
- Implement account lockout after failed login attempts
- Add security headers (Flask-Talisman)
- Regular security audits

---

## Known Limitations

This template **intentionally lacks** certain security features to keep it simple and educational:

### Not Included (You Must Add):
- ❌ Rate limiting
- ❌ CAPTCHA protection
- ❌ Advanced authentication (OAuth, 2FA, etc.)
- ❌ Database encryption
- ❌ Audit logging

### Why These Are Missing:
- Template focuses on **core functionality**
- Allows developers to **choose their own security stack**
- Reduces complexity for learning purposes
- Users deploying to production should add these based on their needs

**See [SECURITY.md](../SECURITY.md) in the root directory for implementation guides.**

---

## Security Features Included

### ✅ Built-in Security:
- Session-based authentication with secure cookies
- HTTPOnly and SameSite cookie protection
- HTTPS-only cookies in production mode
- File upload validation (type, size, content)
- Sequential access control (prevents page skipping)
- Input sanitization for riddle answers
- Environment variable configuration (no hardcoded secrets)
- Proper .gitignore (excludes .env, uploads, database)

---

## Responsible Disclosure

We believe in coordinated disclosure and will:

1. **Acknowledge** your report within 48 hours
2. **Assess** the vulnerability and determine severity
3. **Fix** the issue in a timely manner
4. **Credit** you in the security advisory (if desired)
5. **Notify** users once a fix is available

Thank you for helping keep this project secure! 🔒

---

## Additional Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/) - Web security risks
- [Flask Security Guide](https://flask.palletsprojects.com/en/latest/security/)
- [Cloudflare R2 Security](https://developers.cloudflare.com/r2/security/)
- [Vercel Security](https://vercel.com/docs/security)

---

## License Note

This template is provided "AS IS" without warranty of any kind. The maintainers are not responsible for security breaches resulting from improper configuration, deployment, or usage.

**Always perform your own security audit before deploying to production.**
