import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image
import numpy as np
import cv2
import os
from pathlib import Path

# Set the appearance mode and color theme for CustomTkinter
ctk.set_appearance_mode("dark")  # Sets the app to dark mode (options: "dark", "light", "system")
ctk.set_default_color_theme("blue")  # Sets the accent color theme (options: "blue", "green", "dark-blue")

class ImageCompressorApp(ctk.CTk):
    def __init__(self):
        super().__init__()  # Initialize the parent CTk class
        
        # Configure the main window
        self.title("Image Compressor")  # Sets the window title
        self.geometry("700x750")  # Sets window dimensions (width x height)
        self.resizable(False, False)  # Prevents window resizing
        
        # Initialize variables to store image data
        self.original_image = None  # Will store the original image as numpy array
        self.compressed_image = None  # Will store the compressed image
        self.image_path = None  # Will store the file path of selected image
        
        # Create the user interface
        self.create_widgets()
    
    def create_widgets(self):
        """Creates all UI elements"""
        
        # Main container frame with padding
        main_frame = ctk.CTkFrame(self, corner_radius=15)  # Creates a rounded corner frame
        main_frame.pack(pady=20, padx=20, fill="both", expand=True)  # Packs frame with padding
        
        # Title label
        title_label = ctk.CTkLabel(
            main_frame,  # Parent widget
            text="🖼️ Image Compressor",  # Text to display
            font=ctk.CTkFont(size=28, weight="bold")  # Custom font with size and weight
        )
        title_label.pack(pady=(20, 10))  # Pack with top padding of 20, bottom of 10
        
        # Subtitle label
        subtitle_label = ctk.CTkLabel(
            main_frame,
            text="Compress your images using custom algorithms",
            font=ctk.CTkFont(size=14),
            text_color="gray"  # Sets text color to gray
        )
        subtitle_label.pack(pady=(0, 20))
        
        # File selection section
        file_frame = ctk.CTkFrame(main_frame, fg_color="transparent")  # Transparent background
        file_frame.pack(pady=10, padx=30, fill="x")  # fill="x" makes it expand horizontally
        
        # Button to select image file
        self.select_btn = ctk.CTkButton(
            file_frame,
            text="Select Image",  # Button text
            command=self.select_image,  # Function to call when clicked
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40,  # Button height in pixels
            corner_radius=8  # Rounded corners
        )
        self.select_btn.pack(pady=5)
        
        # Label to display selected file name
        self.file_label = ctk.CTkLabel(
            file_frame,
            text="No file selected",
            font=ctk.CTkFont(size=12),
            text_color="gray70"
        )
        self.file_label.pack(pady=5)
        
        # Compression settings section
        settings_frame = ctk.CTkFrame(main_frame, corner_radius=10)
        settings_frame.pack(pady=20, padx=30, fill="x")
        
        # Compression level label
        compression_label = ctk.CTkLabel(
            settings_frame,
            text="Compression Level",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        compression_label.pack(pady=(15, 5))
        
        # Slider for compression level
        self.compression_slider = ctk.CTkSlider(
            settings_frame,
            from_=10,  # Minimum value (10% compression)
            to=90,  # Maximum value (90% compression)
            number_of_steps=80,  # Number of discrete steps
            command=self.update_compression_label,  # Function called when slider moves
            width=300,  # Slider width
            height=20  # Slider height
        )
        self.compression_slider.set(50)  # Set initial value to 50%
        self.compression_slider.pack(pady=10)
        
        # Label to show current compression percentage
        self.compression_value_label = ctk.CTkLabel(
            settings_frame,
            text="50%",  # Initial text
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#3b8ed0"  # Blue color
        )
        self.compression_value_label.pack(pady=(0, 15))
        
        # Information display section
        info_frame = ctk.CTkFrame(main_frame, corner_radius=10)
        info_frame.pack(pady=15, padx=30, fill="x")
        
        # Original size label
        self.original_size_label = ctk.CTkLabel(
            info_frame,
            text="Original Size: --",
            font=ctk.CTkFont(size=13)
        )
        self.original_size_label.pack(pady=8)
        
        # Compressed size label
        self.compressed_size_label = ctk.CTkLabel(
            info_frame,
            text="Compressed Size: --",
            font=ctk.CTkFont(size=13)
        )
        self.compressed_size_label.pack(pady=8)
        
        # Savings percentage label
        self.savings_label = ctk.CTkLabel(
            info_frame,
            text="Space Saved: --",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#00d26a"  # Green color
        )
        self.savings_label.pack(pady=8)
        
        # Action buttons section
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(pady=25, padx=30)
        
        # Compress button
        self.compress_btn = ctk.CTkButton(
            button_frame,
            text="Compress Image",
            command=self.compress_image,  # Function to compress image
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40,
            width=150,
            state="disabled"  # Initially disabled until image is selected
        )
        self.compress_btn.pack(side="left", padx=5)  # Pack on left side
        
        # Save button
        self.save_btn = ctk.CTkButton(
            button_frame,
            text="Save Compressed",
            command=self.save_image,  # Function to save compressed image
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40,
            width=150,
            state="disabled",  # Initially disabled
            fg_color="#00a65a",  # Green background
            hover_color="#008d4c"  # Darker green on hover
        )
        self.save_btn.pack(side="left", padx=5)
    
    def update_compression_label(self, value):
        """Updates the compression percentage label when slider moves"""
        # Round the float value to integer and update label
        self.compression_value_label.configure(text=f"{int(value)}%")
    
    def select_image(self):
        """Opens file dialog to select an image"""
        # Open file dialog with specific file types
        file_path = filedialog.askopenfilename(
            title="Select an Image",  # Dialog title
            filetypes=[  # Allowed file types
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff"),
                ("All files", "*.*")
            ]
        )
        
        # If user selected a file (didn't cancel)
        if file_path:
            try:
                # Open image using PIL and convert to RGB
                img = Image.open(file_path).convert('RGB')
                # Convert PIL image to numpy array
                self.original_image = np.array(img)
                # Store the file path
                self.image_path = file_path
                
                # Get just the filename from full path
                filename = os.path.basename(file_path)
                # Update label to show selected filename
                self.file_label.configure(text=f"Selected: {filename}")
                
                # Calculate and display original file size
                original_size = os.path.getsize(file_path)  # Get size in bytes
                self.original_size_label.configure(
                    text=f"Original Size: {self.format_size(original_size)}"
                )
                
                # Enable compress button now that image is loaded
                self.compress_btn.configure(state="normal")
                
                # Reset compressed image data
                self.compressed_image = None
                self.compressed_size_label.configure(text="Compressed Size: --")
                self.savings_label.configure(text="Space Saved: --")
                self.save_btn.configure(state="disabled")
                
            except Exception as e:
                # Show error message if image loading fails
                messagebox.showerror("Error", f"Failed to load image: {str(e)}")
    
    def format_size(self, size_bytes):
        """Converts bytes to human-readable format"""
        # Convert bytes to appropriate unit (KB, MB, etc.)
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:  # If less than 1024, use current unit
                return f"{size_bytes:.2f} {unit}"  # Format to 2 decimal places
            size_bytes /= 1024.0  # Divide by 1024 to go to next unit
        return f"{size_bytes:.2f} TB"  # If larger than GB, use TB
    
    def compress_image(self):
        """Compresses the selected image using cv2.resize"""
        # Check if an image has been selected
        if self.original_image is None:
            messagebox.showwarning("Warning", "Please select an image first!")
            return
        
        try:
            # Get the compression level from the slider (value between 10 and 90)
            compression_level = int(self.compression_slider.get())
            
            # Update button text to show processing status
            self.compress_btn.configure(text="Compressing...")
            self.update()  # Force the GUI to update and show the new button text
            
            # Call the compression function using cv2
            self.compressed_image = self.compress_with_cv2(
                self.original_image,
                compression_level
            )
            
            # Create a temporary file to measure the compressed file size
            temp_path = "temp_compressed.jpg"
            
            # Convert the numpy array back to a PIL Image object
            compressed_pil = Image.fromarray(self.compressed_image.astype('uint8'))
            
            # Calculate JPEG quality based on compression level
            # Higher compression level = lower JPEG quality
            # compression_level 10 → quality 95
            # compression_level 90 → quality 20
            jpeg_quality = int(100 - compression_level)
            
            # Save the compressed image with calculated quality
            compressed_pil.save(temp_path, 'JPEG', quality=jpeg_quality, optimize=True)
            
            # Get the file size of the compressed image in bytes
            compressed_size = os.path.getsize(temp_path)
            
            # Delete the temporary file (we only needed it to check size)
            os.remove(temp_path)
            
            # Update the label to display compressed file size in human-readable format
            self.compressed_size_label.configure(
                text=f"Compressed Size: {self.format_size(compressed_size)}"
            )
            
            # Calculate how much space was saved
            original_size = os.path.getsize(self.image_path)  # Original file size
            
            # Calculate percentage of space saved
            # Formula: ((original - compressed) / original) * 100
            savings_percent = ((original_size - compressed_size) / original_size) * 100
            
            # Update the savings label with the percentage
            self.savings_label.configure(
                text=f"Space Saved: {savings_percent:.1f}%"
            )
            
            # Reset the compress button text back to original
            self.compress_btn.configure(text="Compress Image")
            
            # Enable the save button now that compression is complete
            self.save_btn.configure(state="normal")
            
            # Show success message to user
            messagebox.showinfo("Success", "Image compressed successfully!")
            
        except Exception as e:
            # If any error occurs, reset button and show error message
            self.compress_btn.configure(text="Compress Image")
            messagebox.showerror("Error", f"Compression failed: {str(e)}")
    
    def compress_with_cv2(self, image, compression_level):
        """
        Compress image using cv2.resize and color quantization
        
        Parameters:
        - image: numpy array (height, width, 3) with RGB values 0-255
        - compression_level: integer 10-90 representing compression strength
        
        Returns:
        - compressed_image: numpy array with same shape as input
        """
        
        # Convert RGB to BGR for OpenCV (cv2 uses BGR format)
        image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        # Get original dimensions
        original_height, original_width = image.shape[:2]
        
        # STEP 1: DOWNSAMPLING using cv2.resize
        # Calculate scale factor based on compression level
        # compression_level 10 → scale_factor ~0.95 (minimal downsample)
        # compression_level 90 → scale_factor ~0.25 (heavy downsample)
        scale_factor = 1.0 - (compression_level / 120.0)
        scale_factor = max(0.2, scale_factor)  # Minimum scale factor of 0.2
        
        # Calculate new dimensions
        new_width = int(original_width * scale_factor)
        new_height = int(original_height * scale_factor)
        
        # Ensure dimensions are at least 1 pixel
        new_width = max(1, new_width)
        new_height = max(1, new_height)
        
        # Downsample using cv2.resize with INTER_AREA (best for downsampling)
        # INTER_AREA uses pixel area relation, which is best for shrinking images
        downsampled = cv2.resize(
            image_bgr,
            (new_width, new_height),
            interpolation=cv2.INTER_AREA
        )
        
        # STEP 2: COLOR QUANTIZATION using K-means clustering
        # Reduce the number of unique colors in the image
        # compression_level 10 → 128 colors
        # compression_level 90 → 16 colors
        num_colors = int(128 - (compression_level * 1.4))
        num_colors = max(16, min(256, num_colors))  # Clamp between 16 and 256
        
        # Apply color quantization
        quantized = self.quantize_colors_cv2(downsampled, num_colors)
        
        # STEP 3: CHROMA SUBSAMPLING for higher compression levels
        # Reduce color information more than brightness information
        if compression_level > 40:
            quantized = self.chroma_subsample_cv2(quantized, compression_level)
        
        # STEP 4: UPSAMPLE back to original size using cv2.resize
        # Use INTER_CUBIC for upsampling (produces smoother results)
        upsampled = cv2.resize(
            quantized,
            (original_width, original_height),
            interpolation=cv2.INTER_CUBIC
        )
        
        # Convert BGR back to RGB for display
        final_image = cv2.cvtColor(upsampled, cv2.COLOR_BGR2RGB)
        
        return final_image
    
    def quantize_colors_cv2(self, image, num_colors):
        """
        Reduce number of colors using K-means clustering via cv2
        
        Parameters:
        - image: numpy array in BGR format
        - num_colors: number of colors to reduce to
        
        Returns:
        - quantized image with reduced color palette
        """
        
        # Reshape image to be a list of pixels (2D array)
        # From (height, width, 3) to (height*width, 3)
        pixels = image.reshape(-1, 3).astype(np.float32)
        
        # Define criteria for k-means algorithm
        # (type, max_iter, epsilon)
        # cv2.TERM_CRITERIA_EPS: stop when desired accuracy is reached
        # cv2.TERM_CRITERIA_MAX_ITER: stop after max iterations
        # 10: maximum number of iterations
        # 1.0: epsilon (minimum change in cluster centers)
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
        
        # Apply k-means clustering
        # K-means groups similar colors together
        # Parameters:
        # - pixels: input data
        # - num_colors: number of clusters (K)
        # - None: best labels (output parameter, we don't need initial labels)
        # - criteria: stopping criteria
        # - 3: number of attempts with different initial labelings
        # - cv2.KMEANS_PP_CENTERS: use K-means++ for initial center selection
        _, labels, centers = cv2.kmeans(
            pixels,
            num_colors,
            None,
            criteria,
            3,
            cv2.KMEANS_PP_CENTERS
        )
        
        # Convert centers back to 8-bit values (0-255)
        centers = np.uint8(centers)
        
        # Map each pixel to its cluster center color
        # labels contains the cluster index for each pixel
        # centers[labels.flatten()] gets the color for each pixel
        quantized = centers[labels.flatten()]
        
        # Reshape back to original image shape
        quantized = quantized.reshape(image.shape)
        
        return quantized
    
    def chroma_subsample_cv2(self, image, compression_level):
        """
        Apply chroma subsampling using cv2 YCrCb color space
        
        Reduces color information while preserving brightness
        Human eyes are more sensitive to brightness than color
        
        Parameters:
        - image: BGR numpy array
        - compression_level: determines how much to subsample
        
        Returns:
        - image with reduced chroma information
        """
        
        # Convert BGR to YCrCb color space
        # Y = brightness (luma), Cr = red chroma, Cb = blue chroma
        ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)
        
        # Split into separate channels
        y, cr, cb = cv2.split(ycrcb)
        
        # Determine subsampling factor based on compression level
        # Higher compression = more aggressive subsampling
        if compression_level > 70:
            subsample_factor = 4  # 4:1 subsampling (very aggressive)
        elif compression_level > 55:
            subsample_factor = 3  # 3:1 subsampling
        else:
            subsample_factor = 2  # 2:1 subsampling (standard 4:2:0)
        
        # Get dimensions
        h, w = cr.shape
        new_h = h // subsample_factor
        new_w = w // subsample_factor
        
        # Downsample chroma channels using cv2.resize
        # INTER_AREA is best for downsampling
        cr_small = cv2.resize(cr, (new_w, new_h), interpolation=cv2.INTER_AREA)
        cb_small = cv2.resize(cb, (new_w, new_h), interpolation=cv2.INTER_AREA)
        
        # Upsample chroma channels back to original size
        # INTER_NEAREST is fast and creates the blocky effect typical of chroma subsampling
        cr_up = cv2.resize(cr_small, (w, h), interpolation=cv2.INTER_NEAREST)
        cb_up = cv2.resize(cb_small, (w, h), interpolation=cv2.INTER_NEAREST)
        
        # Merge channels back together
        # Y channel stays at full resolution, Cr and Cb are subsampled
        ycrcb_subsampled = cv2.merge([y, cr_up, cb_up])
        
        # Convert back to BGR color space
        result = cv2.cvtColor(ycrcb_subsampled, cv2.COLOR_YCrCb2BGR)
        
        return result
    
    def save_image(self):
        """Saves the compressed image to disk"""
        if self.compressed_image is None:
            messagebox.showwarning("Warning", "Please compress an image first!")
            return
        
        # Get original filename and create default save name
        original_name = Path(self.image_path).stem  # Filename without extension
        default_name = f"{original_name}_compressed.jpg"
        
        # Open save file dialog
        save_path = filedialog.asksaveasfilename(
            title="Save Compressed Image",
            defaultextension=".jpg",  # Default extension
            initialfile=default_name,  # Default filename
            filetypes=[
                ("JPEG files", "*.jpg"),
                ("PNG files", "*.png"),
                ("All files", "*.*")
            ]
        )
        
        # If user didn't cancel
        if save_path:
            try:
                # Convert numpy array to PIL Image
                img = Image.fromarray(self.compressed_image.astype('uint8'))
                
                # Get compression level for JPEG quality
                compression_level = int(self.compression_slider.get())
                jpeg_quality = int(100 - compression_level)
                
                # Save the image with same quality settings as preview
                img.save(save_path, quality=jpeg_quality, optimize=True)
                messagebox.showinfo("Success", f"Image saved successfully!\n{save_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image: {str(e)}")

# Entry point of the program
if __name__ == "__main__":
    app = ImageCompressorApp()  # Create instance of the app
    app.mainloop()  # Start the GUI event loop