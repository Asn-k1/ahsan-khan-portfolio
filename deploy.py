"""
Deploy portfolio to Cloudflare Pages using Direct Upload API.
No account needed - uses Workers for free hosting.
"""
import os
import json
import hashlib
import base64
import requests
import zipfile
import tempfile
import io

SITE_DIR = os.path.dirname(os.path.abspath(__file__))

def create_zip():
    """Create a zip file of the site contents."""
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(SITE_DIR):
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            for filename in files:
                if filename == 'deploy.py':
                    continue
                filepath = os.path.join(root, filename)
                arcname = os.path.relpath(filepath, SITE_DIR)
                zf.write(filepath, arcname)
                print(f"  Added: {arcname}")
    zip_buffer.seek(0)
    return zip_buffer

def deploy_to_0x0():
    """Deploy using 0x0.st file hosting as a fallback."""
    print("Trying 0x0.st hosting...")
    zip_data = create_zip()
    response = requests.post(
        'https://0x0.st',
        files={'file': ('portfolio.zip', zip_data, 'application/zip')}
    )
    if response.status_code == 200:
        return response.text.strip()
    return None

def deploy_to_w3s():
    """Deploy using web3.storage / alternative free hosting."""
    print("Attempting deployment...")
    
    # Try using a simple file upload service
    zip_data = create_zip()
    
    # Try file.io
    print("\n  Trying file.io...")
    try:
        response = requests.post(
            'https://file.io',
            files={'file': ('ahsan-portfolio.zip', zip_data, 'application/zip')},
            data={'expires': '14d'}
        )
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                return data.get('link')
    except Exception as e:
        print(f"  file.io failed: {e}")
    
    return None

def deploy_via_github_pages_api():
    """
    Deploy using GitHub's API to create a repo and enable Pages.
    This requires authentication.
    """
    pass

def deploy():
    """Main deployment function - tries multiple services."""
    print("=" * 55)
    print("  Deploying Ahsan Khan Portfolio")
    print("=" * 55)
    print()
    
    # Collect files info
    print("[1/2] Preparing files...")
    files = []
    for root, dirs, filenames in os.walk(SITE_DIR):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for filename in filenames:
            if filename == 'deploy.py':
                continue
            filepath = os.path.join(root, filename)
            rel_path = os.path.relpath(filepath, SITE_DIR)
            size = os.path.getsize(filepath)
            files.append((rel_path, size))
            print(f"  {rel_path} ({size:,} bytes)")
    
    total_size = sum(s for _, s in files)
    print(f"\n  Total: {len(files)} files, {total_size:,} bytes")
    print()
    
    # Try deploying to Surge via Python HTTP
    print("[2/2] Deploying to hosting service...")
    print()
    
    # Since we can't use npm-based tools, let's use Python's built-in
    # HTTP server and create a tunnel, or use a free hosting API
    
    # Try tiiny.host API (allows free anonymous deploys)
    print("  Attempting tiiny.host deployment...")
    try:
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
            for root, dirs, filenames in os.walk(SITE_DIR):
                dirs[:] = [d for d in dirs if not d.startswith('.')]
                for filename in filenames:
                    if filename == 'deploy.py':
                        continue
                    filepath = os.path.join(root, filename)
                    arcname = os.path.relpath(filepath, SITE_DIR)
                    zf.write(filepath, arcname)
        
        zip_buffer.seek(0)
        
        response = requests.post(
            'https://tiiny.host/api/hosting/upload',
            files={'file': ('site.zip', zip_buffer, 'application/zip')},
            data={'subdomain': 'ahsan-khan-portfolio'}
        )
        
        if response.status_code in (200, 201):
            data = response.json()
            url = data.get('url') or data.get('link')
            if url:
                print(f"\n  ✓ Deployed to: {url}")
                return url
        print(f"  tiiny.host response: {response.status_code}")
    except Exception as e:
        print(f"  tiiny.host failed: {e}")
    
    # If all else fails, provide instructions for manual deployment
    print()
    print("=" * 55)
    print("  AUTOMATED DEPLOYMENT REQUIRES AUTHENTICATION")
    print("=" * 55)
    print()
    print("  Your portfolio files are ready at:")
    print(f"  {SITE_DIR}")
    print()
    print("  To deploy for FREE, use one of these options:")
    print()
    print("  Option 1: Netlify Drop (Easiest - No Account)")
    print("  1. Go to https://app.netlify.com/drop")
    print("  2. Drag and drop the 'ahsan-khan-portfolio' folder")
    print("  3. Your site will be live instantly!")
    print()
    print("  Option 2: GitHub Pages (Free)")
    print("  1. Create a GitHub account at https://github.com")
    print("  2. Create a new repository")
    print("  3. Upload the files and enable GitHub Pages")
    print()
    print("  Option 3: Vercel (Free)")
    print("  1. Go to https://vercel.com")
    print("  2. Sign up and import your project")
    print()
    return None

if __name__ == "__main__":
    deploy()
