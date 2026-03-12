#!/usr/bin/env python3
"""
Pixel Art Asset Generator - calls Volcengine Seedream API to generate pixel art images.
Usage: python generate.py --prompt "..." --output-dir "./assets" --filename "sprite.png"
"""

import argparse
import os
import sys
import urllib.request
from pathlib import Path


def generate_image(prompt: str, model: str, size: str, api_key: str) -> dict:
    """Call Volcengine Ark API (OpenAI-compatible) to generate an image."""
    try:
        from openai import OpenAI
    except ImportError:
        print("Installing openai package...", file=sys.stderr)
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "openai", "-q"])
        from openai import OpenAI

    client = OpenAI(
        api_key=api_key,
        base_url="https://ark.cn-beijing.volces.com/api/v3",
    )

    response = client.images.generate(
        model=model,
        prompt=prompt,
        size=size,
        n=1,
    )

    return {
        "url": response.data[0].url,
        "revised_prompt": getattr(response.data[0], "revised_prompt", None),
    }


def download_image(url: str, output_path: Path) -> None:
    """Download image from URL to local path."""
    import ssl
    output_path.parent.mkdir(parents=True, exist_ok=True)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    with urllib.request.urlopen(url, context=ctx) as resp:
        output_path.write_bytes(resp.read())


def main():
    parser = argparse.ArgumentParser(description="Generate pixel art game assets via Seedream API")
    parser.add_argument("--prompt", required=True, help="Optimized pixel art prompt")
    parser.add_argument("--output-dir", default="./assets", help="Directory to save the image")
    parser.add_argument("--filename", default="asset.png", help="Output filename")
    parser.add_argument("--model", default="doubao-seedream-4-0", help="Seedream model ID")
    parser.add_argument("--size", default="1024x1024", choices=["512x512", "1024x1024"], help="Image size")
    args = parser.parse_args()

    api_key = os.environ.get("ARK_API_KEY")
    if not api_key:
        print("ERROR: ARK_API_KEY environment variable is not set.", file=sys.stderr)
        print("Get your API key from https://www.volcengine.com and run:", file=sys.stderr)
        print("  export ARK_API_KEY=your_key_here", file=sys.stderr)
        sys.exit(1)

    output_path = Path(args.output_dir) / args.filename

    print(f"Generating: {args.filename}")
    print(f"Model: {args.model} | Size: {args.size}")
    print(f"Prompt: {args.prompt[:100]}{'...' if len(args.prompt) > 100 else ''}")
    print()

    try:
        result = generate_image(args.prompt, args.model, args.size, api_key)
    except Exception as e:
        print(f"ERROR: API call failed: {e}", file=sys.stderr)
        sys.exit(1)

    image_url = result["url"]

    try:
        download_image(image_url, output_path)
        print(f"Saved: {output_path.resolve()}")
    except Exception as e:
        print(f"WARNING: Could not save image locally: {e}", file=sys.stderr)

    print(f"URL: {image_url}")

    if result.get("revised_prompt"):
        print(f"Revised prompt: {result['revised_prompt']}")


if __name__ == "__main__":
    main()
