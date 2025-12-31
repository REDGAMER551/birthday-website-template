# Cloudflare R2 Object Storage Setup Guide

This guide shows you how to configure Cloudflare R2 object storage for your Birthday Scavenger Hunt application. R2 allows you to store uploaded photos in the cloud instead of on your local server.

## 🌟 Why Use Cloudflare R2?

- **Persistent Storage**: Photos won't disappear when your server restarts
- **Scalable**: Handle unlimited photos without worrying about disk space
- **Fast**: Global CDN delivery for quick photo loading
- **Cost-Effective**: No egress fees, only storage costs
- **Production-Ready**: Perfect for deploying on Vercel, Heroku, or any platform

## 📋 Prerequisites

- A Cloudflare account (free tier available)
- Access to Cloudflare R2 (available on all paid plans, including Workers paid plan at $5/month)

## 🚀 Step-by-Step Setup

### 1. Create a Cloudflare R2 Bucket

1. **Log in to Cloudflare Dashboard**
   - Go to https://dash.cloudflare.com

2. **Navigate to R2**
   - In the left sidebar, click on **R2**
   - If prompted, subscribe to the Workers paid plan ($5/month minimum)

3. **Create a new bucket**
   - Click **"Create bucket"**
   - Enter a bucket name (e.g., `birthday-photos`)
   - Choose a location (automatic is fine)
   - Click **"Create bucket"**

### 2. Generate R2 API Tokens

1. **In the R2 dashboard**, click on **"Manage R2 API Tokens"** (top right)

2. **Create a new API token**
   - Click **"Create API token"**
   - **Token name**: `birthday-app-token` (or any name you prefer)
   - **Permissions**: Select **"Object Read & Write"**
   - **Bucket**: Select your bucket (e.g., `birthday-photos`) or choose "All buckets"
   - Click **"Create API token"**

3. **Save your credentials**

   You'll see three important values:
   ```
   Access Key ID: <your-access-key-id>
   Secret Access Key: <your-secret-access-key>
   ```

   ⚠️ **IMPORTANT**: Save these immediately! The secret key is only shown once.

### 3. Get Your Account ID

1. **In the R2 dashboard**, look at the right sidebar
2. You'll see your **Account ID** - copy this value

### 4. Configure Your Application

#### Option A: Using `.env` file (Recommended for local development)

1. **Copy the example file**:
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` and add your R2 credentials**:
   ```env
   # Enable R2 storage
   USE_R2=true

   # Your Cloudflare credentials
   R2_ACCOUNT_ID=your-account-id-from-step-3
   R2_ACCESS_KEY_ID=your-access-key-from-step-2
   R2_SECRET_ACCESS_KEY=your-secret-key-from-step-2
   R2_BUCKET_NAME=birthday-photos

   # Optional: Custom domain (see Step 5)
   R2_PUBLIC_URL=
   ```

#### Option B: Using Environment Variables (For Vercel, Heroku, etc.)

Set these environment variables in your hosting platform:

| Variable | Description | Example |
|----------|-------------|---------|
| `USE_R2` | Enable R2 storage | `true` |
| `R2_ACCOUNT_ID` | Your Cloudflare Account ID | `a1b2c3d4e5f6...` |
| `R2_ACCESS_KEY_ID` | R2 API Token Access Key | `abc123def456...` |
| `R2_SECRET_ACCESS_KEY` | R2 API Token Secret | `xyz789secret...` |
| `R2_BUCKET_NAME` | Your R2 bucket name | `birthday-photos` |
| `R2_PUBLIC_URL` | (Optional) Custom domain | `https://photos.yourdomain.com` |

### 5. Install boto3 (Required for R2)

R2 uses the S3-compatible API via boto3.

1. **Uncomment boto3 in requirements.txt**:
   ```txt
   boto3>=1.34.0
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### 6. (Optional) Set Up Public Access

By default, R2 buckets are private. To make photos publicly accessible:

#### Option A: Use R2.dev Subdomain (Easiest)

1. **In your bucket settings**, click on **"Settings"**
2. Under **"Public access"**, click **"Allow Access"**
3. You'll get a public URL like: `https://pub-xxxxx.r2.dev`
4. Add this to your `.env`:
   ```env
   R2_PUBLIC_URL=https://pub-xxxxx.r2.dev
   ```

#### Option B: Use Custom Domain (Professional)

1. **In your bucket settings**, click on **"Settings"**
2. Under **"Custom domains"**, click **"Connect domain"**
3. Enter your domain (e.g., `photos.yourdomain.com`)
4. Add the CNAME record to your DNS settings
5. Wait for DNS to propagate
6. Add to your `.env`:
   ```env
   R2_PUBLIC_URL=https://photos.yourdomain.com
   ```

### 7. Test Your Configuration

1. **Start your application**:
   ```bash
   python app.py
   ```

2. **Check the console output**:
   - You should see: `✓ Cloudflare R2 storage initialized (Bucket: birthday-photos)`
   - If you see errors, check your credentials

3. **Upload a test photo**:
   - Log in to your app
   - Navigate to any activity page
   - Upload a photo
   - Check your R2 bucket in the Cloudflare dashboard - the photo should appear!

## 🔧 Configuration Reference

### app.py Configuration (Lines 63-103)

The R2 configuration is located at the top of `app.py`:

```python
# ============================================
# CLOUDFLARE R2 CONFIGURATION (OPTIONAL)
# ============================================
USE_R2 = os.getenv('USE_R2', 'false').lower() == 'true'

# R2 Configuration
R2_ACCOUNT_ID = os.getenv('R2_ACCOUNT_ID', '')
R2_ACCESS_KEY_ID = os.getenv('R2_ACCESS_KEY_ID', '')
R2_SECRET_ACCESS_KEY = os.getenv('R2_SECRET_ACCESS_KEY', '')
R2_BUCKET_NAME = os.getenv('R2_BUCKET_NAME', 'birthday-photos')
R2_PUBLIC_URL = os.getenv('R2_PUBLIC_URL', '')
```

### How It Works

When `USE_R2=true`:

1. **Upload** ([app.py](app.py:540-557)):
   - Photos are uploaded to R2 using `boto3.client.put_object()`
   - Public URLs are generated automatically
   - Metadata is stored in `photos_db.json`

2. **Serve** ([app.py](app.py:590-597)):
   - Photos are fetched from R2 using `boto3.client.get_object()`
   - Streamed directly to the browser

3. **Delete** ([app.py](app.py:618-623)):
   - Photos are deleted from R2 using `boto3.client.delete_object()`
   - Metadata is removed from database

## 🛠️ Troubleshooting

### Error: "boto3 not installed"

**Solution**: Uncomment boto3 in `requirements.txt` and run:
```bash
pip install boto3
```

### Error: "R2 credentials missing"

**Solution**: Double-check your `.env` file or environment variables. Make sure:
- All values are set (no empty strings)
- No extra spaces around values
- `USE_R2=true` (lowercase "true")

### Error: "Failed to initialize R2 client"

**Solution**:
- Verify your Account ID is correct
- Check that your API token has "Object Read & Write" permissions
- Ensure the bucket name matches exactly

### Photos not displaying

**Solution**:
- If using private bucket: Photos are served via `/photo/<filename>` route
- If using public bucket: Check that `R2_PUBLIC_URL` is set correctly
- Verify bucket permissions in Cloudflare dashboard

### Error: "NoSuchBucket" or "Access Denied"

**Solution**:
- Verify bucket name is correct in `R2_BUCKET_NAME`
- Check that your API token has access to this specific bucket
- Ensure the bucket exists in the same account

## 💰 Cost Estimate

Cloudflare R2 pricing (as of 2024):

- **Storage**: $0.015/GB per month
- **Class A Operations** (writes): $4.50 per million requests
- **Class B Operations** (reads): $0.36 per million requests
- **Egress**: FREE (no bandwidth charges!)

**Example**: 1000 photos (2GB total):
- Storage: $0.03/month
- Uploads: ~$0.005 (1000 writes)
- Views: ~$0.01 (10,000 reads)
- **Total**: ~$0.05/month

## 🔄 Switching Between Local and R2 Storage

### From Local to R2

1. Set `USE_R2=true` in `.env`
2. Add your R2 credentials
3. Install boto3
4. Restart your app

**Note**: Existing local photos won't be automatically migrated. New uploads will go to R2.

### From R2 to Local

1. Set `USE_R2=false` in `.env`
2. Restart your app

**Note**: Existing R2 photos won't be accessible unless you download them manually.

## 📚 Additional Resources

- [Cloudflare R2 Documentation](https://developers.cloudflare.com/r2/)
- [boto3 S3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/s3.html)
- [R2 Pricing](https://developers.cloudflare.com/r2/pricing/)

## ✅ Quick Checklist

Before deploying with R2, ensure:

- [ ] Created R2 bucket in Cloudflare dashboard
- [ ] Generated R2 API token with Read & Write permissions
- [ ] Copied Account ID, Access Key, and Secret Key
- [ ] Added credentials to `.env` or environment variables
- [ ] Set `USE_R2=true`
- [ ] Installed boto3 (`pip install boto3`)
- [ ] (Optional) Configured public access or custom domain
- [ ] Tested photo upload and display
- [ ] Added `.env` to `.gitignore` (already done)

## 🎉 You're All Set!

Your application is now configured to use Cloudflare R2 for photo storage. All uploaded photos will be stored in your R2 bucket, making your deployment production-ready and scalable!

For questions or issues, refer to the main [README.md](README.md) or the [Cloudflare R2 documentation](https://developers.cloudflare.com/r2/).
