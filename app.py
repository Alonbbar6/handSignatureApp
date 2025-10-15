import streamlit as st
import cv2
import numpy as np
from PIL import Image

def main():
    st.set_page_config(page_title="E-Signature Creator", page_icon="✍️")
    
    st.title("✍️ E-Signature Creator")
    st.write("Upload an image of your handwritten signature to create a transparent digital signature.")

    # Sidebar for adjustments
    st.sidebar.header("Adjustment Settings")
    threshold = st.sidebar.slider("Threshold", 0, 255, 150, 10, 
                                help="Adjust to fine-tune the transparency")
    
    # Add a color picker for signature color
    color = st.sidebar.color_picker("Signature Color", "#0000FF")
    # Convert hex to BGR for OpenCV
    bgr_color = tuple(int(color.lstrip('#')[i:i+2], 16) for i in (4, 2, 0))
    
    uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "jpeg", "png"])

    if uploaded_file is not None:
        try:
            # Read the image
            file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
            sig_org = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            
            # Display original image
            st.subheader("Original Signature")
            st.image(sig_org[:, :, ::-1], use_column_width=True)
            
            # Add interactive cropping
            st.subheader("Crop Signature")
            st.write("Adjust the crop area if needed")
            
            # Default crop values (can be adjusted with sliders)
            height, width = sig_org.shape[:2]
            crop_top = st.slider("Top", 0, height, 0, 10)
            crop_bottom = st.slider("Bottom", 0, height, height, 10)
            crop_left = st.slider("Left", 0, width, 0, 10)
            crop_right = st.slider("Right", 0, width, width, 10)
            
            # Apply crop
            sig = sig_org[crop_top:crop_bottom, crop_left:crop_right]
            
            if sig.size == 0:
                st.error("Invalid crop dimensions. Please adjust the crop values.")
                return
                
            st.image(sig[:, :, ::-1], caption=f"Cropped to {sig.shape[1]}x{sig.shape[0]}px", 
                    use_column_width=True)
            
            # Convert to grayscale
            sig_gray = cv2.cvtColor(sig, cv2.COLOR_BGR2GRAY)
            
            # Create alpha mask
            _, alpha_mask = cv2.threshold(sig_gray, threshold, 255, cv2.THRESH_BINARY_INV)
            
            # Apply color to signature
            colored_sig = np.zeros_like(sig)
            colored_sig[:] = bgr_color
            sig_color = cv2.bitwise_and(colored_sig, colored_sig, mask=alpha_mask)
            
            # Add alpha channel
            b, g, r = cv2.split(sig_color)
            png_image = cv2.merge((b, g, r, alpha_mask))
            
            # Display result
            st.subheader("Preview")
            st.image(png_image, channels="BGRA", use_column_width=True)
            
            # Prepare download
            is_success, buffer = cv2.imencode(".png", png_image)
            if is_success:
                st.download_button(
                    label="⬇️ Download Transparent Signature",
                    data=buffer.tobytes(),
                    file_name="signature.png",
                    mime="image/png",
                    use_container_width=True
                )
                
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            st.error("Please try with a different image or adjust the settings.")

if __name__ == "__main__":
    main()
