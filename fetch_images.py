import requests
import os
from urllib.parse import urlparse
import hashlib
import uuid

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    # Get URLs from user
    urls = input("Please enter one or more image URLs (separated by space):\n> ").split()

    # Create directory
    os.makedirs("Fetched_Images", exist_ok=True)

    downloaded_hashes = set()

    for url in urls:
        try:
            # Fetch the image
            response = requests.get(url, stream=True, timeout=10)
            response.raise_for_status()

            # Check headers
            content_type = response.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                print(f"⚠️ Skipped (not an image: {content_type})")
                continue

            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > 10 * 1024 * 1024:  # >10MB
                print("⚠️ Skipped (file too large)")
                continue

            # Extract or generate filename
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            if not filename or "." not in filename:
                filename = f"downloaded_{uuid.uuid4().hex}.jpg"

            filepath = os.path.join("Fetched_Images", filename)

            # Save image
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            # Check for duplicates
            file_hash = hashlib.md5(open(filepath, "rb").read()).hexdigest()
            if file_hash in downloaded_hashes:
                print("⚠️ Duplicate detected. File removed.")
                os.remove(filepath)
                continue
            downloaded_hashes.add(file_hash)

            print(f"✅ Successfully fetched: {filename}")
            print(f"   Image saved to {filepath}")

        except requests.exceptions.RequestException as e:
            print(f"⚠️ Connection error: {e}")
        except Exception as e:
            print(f"⚠️ An error occurred: {e}")

    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
