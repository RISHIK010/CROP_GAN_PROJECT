"""
Streamlit web application for generating and downloading synthetic crop leaf disease images.
"""

import streamlit as st
import numpy as np
import tensorflow as tf
from PIL import Image
import io
import zipfile
import os
from pathlib import Path

# Set page config
st.set_page_config(
    page_title="Crop Leaf DCGAN",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title and description
st.title("🌿 Synthetic Crop Leaf Disease Generator")
st.markdown("""
This application generates synthetic images of diseased crop leaves using a Deep Convolutional GAN (DCGAN).
These synthetic images can be used to augment training datasets for disease detection models.
""")

# Sidebar configuration
st.sidebar.header("Configuration")

# Model selection
st.sidebar.subheader("Model Selection")
model_choice = st.sidebar.selectbox(
    "Select Disease Class",
    options=["healthy", "early_blight", "late_blight", "bacterial_spot"],
    index=0
)

# Generation parameters
st.sidebar.subheader("Generation Parameters")
num_images = st.sidebar.slider(
    "Number of Images",
    min_value=1,
    max_value=100,
    value=16,
    step=1
)

random_seed = st.sidebar.number_input(
    "Random Seed (0 = random)",
    min_value=0,
    max_value=10000,
    value=0
)

temperature = st.sidebar.slider(
    "Latent Space Temperature",
    min_value=0.1,
    max_value=2.0,
    value=1.0,
    step=0.1,
    help="Lower values = more similar images, Higher values = more diverse"
)

# Load model function
@st.cache_resource
def load_generator(model_path: str):
    """Load generator model with caching."""
    try:
        model = tf.keras.models.load_model(model_path)
        return model
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None


# Main content area
col1, col2 = st.columns([3, 1])

with col1:
    st.subheader("Generated Images")
    
    # Button to generate
    if st.button("🔄 Generate Images", use_container_width=True, key="generate_btn"):
        # Load model (path would be configured based on disease class)
        model_path = f"checkpoints/G_model_best.keras"
        
        if os.path.exists(model_path):
            generator = load_generator(model_path)
            
            if generator is not None:
                with st.spinner("Generating images..."):
                    # Set random seed if provided
                    if random_seed > 0:
                        np.random.seed(random_seed)
                        tf.random.set_seed(random_seed)
                    
                    # Generate latent vectors with temperature
                    latent_vectors = np.random.normal(
                        0,
                        temperature,
                        (num_images, 100)
                    )
                    latent_vectors = tf.constant(latent_vectors, dtype=tf.float32)
                    
                    # Generate images
                    generated_images = generator(latent_vectors, training=False).numpy()
                    
                    # Denormalize to [0, 1]
                    generated_images = (generated_images + 1) / 2
                    generated_images = np.clip(generated_images, 0, 1)
                    
                    # Store in session state for download
                    st.session_state.generated_images = generated_images
                    st.session_state.generated_count = num_images
                    st.success(f"Generated {num_images} images successfully!")
        else:
            st.error(f"Model not found at {model_path}")

with col2:
    st.subheader("Options")
    
    # Download as ZIP
    if "generated_images" in st.session_state and len(st.session_state.generated_images) > 0:
        if st.button("📥 Download ZIP", use_container_width=True, key="download_btn"):
            # Create ZIP file in memory
            zip_buffer = io.BytesIO()
            
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                for idx, img_array in enumerate(st.session_state.generated_images):
                    # Convert to PIL Image
                    img_pil = Image.fromarray((img_array * 255).astype(np.uint8))
                    
                    # Save to bytes
                    img_bytes = io.BytesIO()
                    img_pil.save(img_bytes, format='PNG')
                    img_bytes.seek(0)
                    
                    # Add to ZIP
                    zip_file.writestr(f"{model_choice}_{idx:04d}.png", img_bytes.getvalue())
            
            zip_buffer.seek(0)
            
            # Download button
            st.download_button(
                label="📥 Download Images (ZIP)",
                data=zip_buffer.getvalue(),
                file_name=f"synthetic_{model_choice}_images.zip",
                mime="application/zip",
                use_container_width=True
            )

# Display generated images
if "generated_images" in st.session_state and len(st.session_state.generated_images) > 0:
    st.subheader("Preview")
    
    # Create image grid
    cols = st.columns(4)
    for idx, img_array in enumerate(st.session_state.generated_images):
        col_idx = idx % 4
        
        with cols[col_idx]:
            img_pil = Image.fromarray((img_array * 255).astype(np.uint8))
            st.image(img_pil, caption=f"Image {idx + 1}")
else:
    st.info("👈 Click 'Generate Images' to create synthetic crop leaf disease images")

# Information section
with st.expander("ℹ️ About this Application"):
    st.markdown("""
    ### How it Works
    
    This application uses a **Deep Convolutional GAN (DCGAN)** to generate synthetic images of crop leaves
    with various disease conditions. The model was trained on real images of:
    - Healthy leaves
    - Early blight
    - Late blight
    - Bacterial spot
    
    ### Use Cases
    
    - **Data Augmentation**: Augment small disease detection datasets
    - **Model Training**: Generate diverse training examples for disease classifiers
    - **Research**: Study GAN-generated plant disease patterns
    - **Education**: Teach about GANs and plant pathology
    
    ### Technical Details
    
    - **Architecture**: DCGAN with generator and discriminator networks
    - **Image Size**: 64×64 pixels in RGB color
    - **Latent Dimension**: 100-dimensional random vector input
    - **Training**: Trained on real crop disease images from publicly available datasets
    
    ### Disclaimer
    
    These are synthetic, AI-generated images and should not be used for actual crop disease diagnosis
    without validation by agricultural experts.
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>🌾 Crop DCGAN Project | Synthetic Disease Image Generation</p>
    <p style='font-size: 12px; color: gray;'>For research and educational purposes</p>
</div>
""", unsafe_allow_html=True)
