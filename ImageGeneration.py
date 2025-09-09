import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from time import sleep
import base64
import json
from tqdm import tqdm  # Progress bar
from pathlib import Path

# -------------------------------
def open_images(prompt):
    folder_path = "Data"
    prompt_clean = prompt.replace(" ", "_")

    files = [f"{prompt_clean}{i}.jpg" for i in range(1, 5)]

    for jpg_file in files:
        image_path = os.path.join(folder_path, jpg_file)

        try:
            img = Image.open(image_path)
            print(f"Opening image: {image_path}")
            img.show()
            sleep(1)
        except IOError:
            print(f"Unable to open {image_path}")

# -------------------------------
API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"

try:
    token = get_key('.env', 'HuggingFaceAPIKey')
except Exception:
    print("❌ Could not find HuggingFaceAPIKey in .env file!")
    exit()

headers = {"Authorization": f"Bearer {token}"}

# -------------------------------
async def query(payload):
    response = await asyncio.to_thread(requests.post, API_URL, headers=headers, json=payload)
    print(f"Status code: {response.status_code}")

    if response.status_code != 200:
        print("Error from API:", response.text)
        return None

    content_type = response.headers.get("content-type", "")

    if "application/json" in content_type:
        try:
            result_json = json.loads(response.content)
        except json.JSONDecodeError as e:
            print("JSON decode error:", e)
            return None

        if isinstance(result_json, list):
            image_str = result_json[0].get("generated_image")
        else:
            image_str = result_json.get("generated_image")

        if not image_str:
            print("No image string found in JSON response.")
            return None

        base64_data = image_str.split(",")[1]
        image_bytes = base64.b64decode(base64_data)
        return image_bytes

    elif "image" in content_type:
        # Raw image bytes — return directly
        return response.content

    else:
        print("Unexpected content type:", content_type)
        return None

# -------------------------------
async def generate_images(prompt: str):
    tasks = []
    prompt_clean = prompt.replace(" ", "_")

    Path("Data").mkdir(parents=True, exist_ok=True)

    for i in range(4):
        payload = {
            "inputs": f"{prompt}, quality=4k, sharpness=maximum, ultra high details, high resolution, seed={randint(0, 1000000)}"
        }
        task = asyncio.create_task(query(payload))
        tasks.append(task)

    results = []
    for f in tqdm(asyncio.as_completed(tasks), total=4, desc="Generating images"):
        result = await f
        results.append(result)

    for i, image_bytes in enumerate(results):
        if image_bytes is not None:
            save_path = f"Data/{prompt_clean}{i+1}.jpg"
            with open(save_path, "wb") as f:
                f.write(image_bytes)
            print(f"✅ Saved: {save_path}")
        else:
            print(f"❌ Image {i+1} generation failed.")

# -------------------------------
def GenerateImages(prompt: str):
    asyncio.run(generate_images(prompt))
    open_images(prompt)

# -------------------------------
# Ensure folders exist
Path("Frontend/Files").mkdir(parents=True, exist_ok=True)
Path("Data").mkdir(parents=True, exist_ok=True)

file_path = "Frontend/Files/ImageGeneration.data"

while True:
    try:
        if not os.path.exists(file_path):
            with open(file_path, "w") as f:
                f.write("None,False")

        with open(file_path, "r") as f:
            data: str = f.readline()

        Prompt, Status = data.split(",")

        if Status.strip() == "True" and Prompt.strip().lower() != "none":
            print(f"🚀 Generating images for prompt: '{Prompt.strip()}' ...")
            GenerateImages(prompt=Prompt.strip())

            with open(file_path, "w") as f:
                f.write("None,False")

        else:
            sleep(1)

    except Exception as e:
        print("💥 Error:", e)
        sleep(1)
