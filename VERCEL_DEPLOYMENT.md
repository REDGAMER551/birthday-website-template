# Vercel Deployment Guide

This guide explains how to deploy your Birthday Scavenger Hunt application to Vercel with Cloudflare R2 object storage for photo uploads.

## 🌟 Why Vercel + Cloudflare R2?

- **Vercel**: Free hosting with automatic HTTPS, global CDN, and instant deployments
- **Cloudflare R2**: Persistent photo storage (Vercel's filesystem is ephemeral)
- **Perfect Match**: R2 solves Vercel's serverless limitations for file uploads

## ⚠️ Important: Photo Storage on Vercel

**Vercel uses ephemeral file systems** - any photos uploaded to local storage will be **deleted when the serverless function restarts**. This is why **Cloudflare R2 is required** for production deployment on Vercel.

### Storage Options:

| Storage Type | Vercel Compatible | Photo Persistence | Setup Difficulty |
|--------------|-------------------|-------------------|------------------|
| **Local Files** | ❌ No | Photos will disappear | Easy |
| **Cloudflare R2** | ✅ Yes | ✅ Persistent | Medium |

## 🚀 Quick Deployment (5 Minutes)

### Prerequisites

1. **GitHub account** (to connect your repository)
2. **Vercel account** (free - sign up at [vercel.com](https://vercel.com))
3. **Cloudflare account** (free trial or Workers paid plan for R2)

### Step 1: Set Up Cloudflare R2

Before deploying to Vercel, you **must** set up R2 storage first.

Follow the complete guide: **[R2_SETUP.md](R2_SETUP.md)**

Quick summary:
1. Create R2 bucket in Cloudflare Dashboard
2. Generate API token (Access Key & Secret)
3. Save your credentials (you'll need them in Step 4)

### Step 2: Prepare Your Repository

1. **Push your code to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/yourusername/birthday-template.git
   git push -u origin main
   ```

2. **Verify `vercel.json` exists** (already included in template):
   ```json
   {
     "version": 2,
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
     ],
     "env": {
       "FLASK_ENV": "production"
     }
   }
   ```

### Step 3: Deploy to Vercel

1. **Go to [vercel.com](https://vercel.com)** and sign in

2. **Click "Add New Project"**

3. **Import your GitHub repository**
   - Click "Import" next to your repository
   - If not listed, click "Adjust GitHub App Permissions"

4. **Configure Project**
   - **Framework Preset**: Other
   - **Root Directory**: `./` (leave as default)
   - **Build Command**: Leave empty
   - **Output Directory**: Leave empty
   - Click "Deploy"

5. **Wait for deployment** (first deployment will fail - this is expected!)

### Step 4: Configure Environment Variables

After the first deployment, you need to add your R2 credentials:

1. **Go to your project dashboard** on Vercel

2. **Click "Settings" → "Environment Variables"**

3. **Add the following variables**:

   | Variable Name | Value | Description |
   |---------------|-------|-------------|
   | `SECRET_KEY` | `your-random-secret-key` | Generate with: `python -c "import secrets; print(secrets.token_hex(32))"` |
   | `PASSCODE` | `0000` | Your login password (change this!) |
   | `USE_R2` | `true` | Enable R2 storage |
   | `R2_ACCOUNT_ID` | `your-account-id` | From Cloudflare Dashboard |
   | `R2_ACCESS_KEY_ID` | `your-access-key` | From R2 API Token |
   | `R2_SECRET_ACCESS_KEY` | `your-secret-key` | From R2 API Token |
   | `R2_BUCKET_NAME` | `birthday-photos` | Your R2 bucket name |
   | `R2_PUBLIC_URL` | (optional) | Your R2 public URL or custom domain |

4. **Environment Scope**: Select all environments (Production, Preview, Development)

5. **Click "Save"**

### Step 5: Redeploy

1. **Go to "Deployments" tab**

2. **Click the "⋯" menu** on the latest deployment

3. **Click "Redeploy"**

4. **Check the deployment logs** for:
   ```
   ✓ Cloudflare R2 storage initialized (Bucket: birthday-photos)
   ```

### Step 6: Test Your Deployment

1. **Visit your Vercel URL**: `https://your-project.vercel.app`

2. **Test the flow**:
   - Log in with your passcode
   - Navigate to an activity page
   - Upload a test photo
   - Verify the photo appears and persists

3. **Check Cloudflare R2 Dashboard**:
   - Go to R2 → Your Bucket
   - You should see the uploaded photo file

## 🔧 Advanced Configuration

### Custom Domain

1. **In Vercel Dashboard**: Settings → Domains
2. **Add your domain**: `yourdomain.com`
3. **Follow DNS instructions** to add CNAME record
4. Automatic HTTPS enabled!

### R2 Public Access (Recommended)

To serve photos directly from R2 (faster, cheaper):

1. **Enable R2 public access** (see [R2_SETUP.md](R2_SETUP.md#6-optional-set-up-public-access))

2. **Add `R2_PUBLIC_URL` to Vercel environment variables**:
   ```
   R2_PUBLIC_URL=https://pub-xxxxx.r2.dev
   ```
   or
   ```
   R2_PUBLIC_URL=https://photos.yourdomain.com
   ```

3. **Redeploy on Vercel**

### Multiple Passwords

Configure different access levels in Vercel environment variables:

```bash
# Not supported via env vars - must edit app.py directly
# See PASSWORD_CONFIG in app.py lines 145-148
```

## 📊 Monitoring & Logs

### View Deployment Logs

1. **Vercel Dashboard** → **Deployments**
2. Click on a deployment
3. View **Build Logs** and **Function Logs**

### Common Log Messages

- ✅ `✓ Cloudflare R2 storage initialized` - R2 is working
- ❌ `✗ R2 credentials missing` - Check environment variables
- ❌ `✗ boto3 not installed` - Uncomment boto3 in requirements.txt

### Check R2 Usage

1. **Cloudflare Dashboard** → **R2**
2. Click on your bucket
3. View **Metrics** for storage usage and request counts

## 🛠️ Troubleshooting

### Issue: Photos not uploading

**Solution**:
1. Check Vercel Function Logs for errors
2. Verify R2 credentials are set correctly
3. Ensure `USE_R2=true` in environment variables
4. Verify boto3 is uncommented in requirements.txt

### Issue: "Module boto3 not found"

**Solution**:
1. Edit `requirements.txt`
2. Uncomment the line: `boto3>=1.34.0`
3. Commit and push changes
4. Vercel will auto-redeploy

### Issue: "R2 credentials missing"

**Solution**:
1. Go to Vercel → Settings → Environment Variables
2. Verify ALL R2 variables are set:
   - `USE_R2=true`
   - `R2_ACCOUNT_ID`
   - `R2_ACCESS_KEY_ID`
   - `R2_SECRET_ACCESS_KEY`
   - `R2_BUCKET_NAME`
3. Redeploy after adding variables

### Issue: 500 Internal Server Error

**Solution**:
1. Check Vercel Function Logs
2. Look for Python errors
3. Common causes:
   - Missing environment variables
   - Invalid R2 credentials
   - Missing dependencies in requirements.txt

### Issue: Photos appear but disappear later

**Cause**: Using local storage instead of R2

**Solution**:
1. Ensure `USE_R2=true` in Vercel environment variables
2. Check deployment logs for R2 initialization message
3. Redeploy if needed

### Issue: Slow photo loading

**Solution**:
1. Enable R2 public access (see R2_SETUP.md)
2. Set `R2_PUBLIC_URL` environment variable
3. Photos will be served directly from R2's CDN

## 💰 Cost Breakdown

### Vercel Costs
- **Hobby Plan**: FREE
  - 100 GB bandwidth/month
  - Unlimited deployments
  - Automatic HTTPS

### Cloudflare R2 Costs
- **Storage**: $0.015/GB per month
- **Writes**: $4.50 per million requests
- **Reads**: $0.36 per million requests
- **Egress**: FREE

**Example** (1000 photos, 2GB total, 10,000 views/month):
- Vercel: $0/month (free tier)
- R2 Storage: $0.03/month
- R2 Operations: ~$0.02/month
- **Total: ~$0.05/month** 🎉

## 🔄 Continuous Deployment

Vercel automatically redeploys when you push to GitHub:

1. **Make changes** to your code
2. **Commit and push** to GitHub:
   ```bash
   git add .
   git commit -m "Update activity pages"
   git push
   ```
3. **Vercel auto-deploys** (watch progress in Vercel dashboard)
4. **Live in ~30 seconds**

## 📝 Deployment Checklist

Before going live, ensure:

- [ ] Cloudflare R2 bucket created and configured
- [ ] R2 API token generated with Read & Write permissions
- [ ] `boto3>=1.34.0` uncommented in requirements.txt
- [ ] Code pushed to GitHub
- [ ] Project imported to Vercel
- [ ] All environment variables set in Vercel:
  - [ ] `SECRET_KEY`
  - [ ] `PASSCODE`
  - [ ] `USE_R2=true`
  - [ ] `R2_ACCOUNT_ID`
  - [ ] `R2_ACCESS_KEY_ID`
  - [ ] `R2_SECRET_ACCESS_KEY`
  - [ ] `R2_BUCKET_NAME`
  - [ ] `R2_PUBLIC_URL` (optional but recommended)
- [ ] Deployment successful (check logs)
- [ ] Photo upload tested and working
- [ ] Photos persist after redeployment
- [ ] Changed default password from `0000`
- [ ] Customized activity pages and riddles
- [ ] Tested full user flow

## 🎉 You're Live!

Your birthday scavenger hunt is now deployed and accessible worldwide!

**Your deployment URLs**:
- **Production**: `https://your-project.vercel.app`
- **Custom Domain**: `https://yourdomain.com` (if configured)

**Next steps**:
1. Customize your activity pages (see [README.md](README.md))
2. Test the complete user journey
3. Share the URL with your recipient!

## 📚 Additional Resources

- [Vercel Documentation](https://vercel.com/docs)
- [Vercel Python Runtime](https://vercel.com/docs/functions/runtimes/python)
- [Cloudflare R2 Documentation](https://developers.cloudflare.com/r2/)
- [Main README](README.md) - Template customization guide
- [R2 Setup Guide](R2_SETUP.md) - Detailed R2 configuration

## 🆘 Need Help?

- **Vercel Issues**: Check [Vercel Support](https://vercel.com/support)
- **R2 Issues**: Check [Cloudflare Community](https://community.cloudflare.com/)
- **Template Issues**: Review [README.md](README.md) and code comments

---

**Happy Deploying! 🚀** Your birthday scavenger hunt will bring joy to someone special!
