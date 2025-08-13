# app.py (Corrected)
import streamlit as st
from PIL import Image
import io
import os
from google.cloud import storage

# Import the rembg library for background removal
from rembg import remove

# Import configuration
from config import GCS_BUCKET_NAME

# --- Backend Functions ---

def change_background(image_bytes, new_bg_color_hex):
    """
    ## CORRECTED FUNCTION ##
    Removes the background and correctly converts the output bytes from rembg
    into a PIL Image object before compositing.
    """
    # remove() returns bytes, not a PIL Image object
    foreground_bytes = remove(image_bytes)
    
    # --- THIS IS THE FIX ---
    # We must convert these bytes into a PIL Image object before processing
    foreground_image = Image.open(io.BytesIO(foreground_bytes))

    # Create a new solid color background
    original_image = Image.open(io.BytesIO(image_bytes))
    
    # Create the background and convert it to RGBA so it can be composited
    bg_image = Image.new("RGB", original_image.size, new_bg_color_hex)
    bg_image = bg_image.convert("RGBA")
    
    # Now, alpha_composite will work because both inputs are PIL Image objects
    final_image = Image.alpha_composite(bg_image, foreground_image)
    
    # Convert back to RGB to ensure compatibility with formats like JPEG
    return final_image.convert("RGB")


def upload_to_gcs(image_bytes, filename, bucket_name):
    """Uploads a bytes object to a GCS bucket."""
    try:
        storage_client = storage.Client()
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(f"processed_images/{filename}")
        
        blob.upload_from_string(image_bytes, content_type='image/png')
        
        print(f"Successfully uploaded {filename} to gs://{bucket_name}/processed_images/")
        return blob.public_url
    except Exception as e:
        st.error(f"Failed to upload to GCS: {e}")
        return None

# --- Streamlit UI ---

st.set_page_config(layout="wide", page_title="Monochrome Background Changer")
st.title("🎨 Monochrome Background Changer")
st.markdown("Upload one or more images, pick a color, and replace the background!")

with st.sidebar:
    st.header("Controls")
    
    uploaded_files = st.file_uploader(
        "1. Upload Your Images",
        accept_multiple_files=True,
        type=['png', 'jpg', 'jpeg']
    )
    
    bg_color = st.color_picker("2. Choose a Monochrome Background Color", "#E0E0E0")
    
    process_button = st.button("Process Images", type="primary")

if process_button and uploaded_files:
    if not GCS_BUCKET_NAME or GCS_BUCKET_NAME == "your-gcs-bucket-name-here":
        st.error("Please configure your GCS_BUCKET_NAME in the config.py file.")
    else:
        st.info("Processing images... Please wait.")
        
        col1, col2 = st.columns(2)
        col1.header("Original")
        col2.header("Processed")
        
        for uploaded_file in uploaded_files:
            image_bytes = uploaded_file.getvalue()
            
            with st.spinner(f"Processing {uploaded_file.name}..."):
                processed_image = change_background(image_bytes, bg_color)
                
                final_image_bytes = io.BytesIO()
                processed_image.save(final_image_bytes, format="PNG")
                final_image_bytes = final_image_bytes.getvalue()
                
                gcs_url = upload_to_gcs(
                    final_image_bytes, 
                    f"processed_{os.path.splitext(uploaded_file.name)[0]}.png", 
                    GCS_BUCKET_NAME
                )
                
                col1.image(image_bytes, caption=f"Original: {uploaded_file.name}", use_container_width=True)
                col2.image(final_image_bytes, caption=f"Processed: {uploaded_file.name}", use_container_width=True)
                
                if gcs_url:
                    col2.success(f"Uploaded to GCS!")
                    col2.markdown(f"[View Image]({gcs_url})")
                col2.divider()
                

elif process_button:
    st.warning("Please upload at least one image.")