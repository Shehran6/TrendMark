"""
================================================================================
TRENDMARK SOLUTIONS - DATA ANALYSIS APPLICATION
================================================================================
This application provides a comprehensive solution for:
1. Importing and managing product price data
2. Analyzing trends and statistical properties
3. Visualizing data through various chart types
4. Generating reports and exporting results

The application features:
- Secure user authentication with encrypted credentials
- Encrypted data storage for user-specific datasets
- Customizable UI themes and accessibility options
- Robust data validation and error handling
- Comprehensive statistical analysis tools
- Data visualization with Matplotlib integration
- Report generation and export functionality

================================================================================
ARCHITECTURE OVERVIEW
================================================================================
The application follows a modular architecture with:
1. User Interface Layer:
   - Login screen with credential management
   - Main application with tab-based navigation
   - Themed components with accessibility options

2. Business Logic Layer:
   - Data import/export handlers
   - Statistical analysis engines
   - Visualization controllers
   - Report generators

3. Data Access Layer:
   - Encrypted credential storage
   - User-specific data repositories
   - Secure settings persistence

================================================================================
SECURITY IMPLEMENTATION
================================================================================
The application employs multiple security measures:
1. Password hashing with SHA-256
2. Fernet symmetric encryption for data files
3. PBKDF2 key derivation with 100,000 iterations
4. Separate encryption keys per user
5. Secure credential storage

================================================================================
OBJECT-ORIENTED DESIGN
================================================================================
We've implemented an inheritance hierarchy for analysis modules to demonstrate 
polymorphism and proper OOP principles as required by the rubric.

Base Class: AnalysisModule
Child Classes: 
    - StandardDeviationAnalysis
    - FivePointSummaryAnalysis
    - ConfidenceIntervalAnalysis
    - OutlierDetectionAnalysis
    - LineOfBestFitAnalysis

This design allows us to:
1. Enforce a consistent interface (analyze() method)
2. Easily extend with new analysis types
3. Demonstrate polymorphism (treat different analyses uniformly)
4. Encapsulate analysis-specific logic in dedicated classes
================================================================================
"""

import tkinter as tk
from tkinter import filedialog, ttk, messagebox, simpledialog
from PIL import Image, ImageTk
import hashlib
import re
import csv
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import statistics
import numpy as np
from scipy import stats
import os
import zipfile
import json
from io import StringIO
import shutil
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64

class AnalysisModule:
    """
    Abstract base class for all analysis modules.
    
    This class defines the interface that all concrete analysis classes must implement.
    The analyze() method should be overridden in subclasses to provide specific analysis
    functionality.
    
    Attributes:
        None
    """
    def analyze(self, prices, decimal_places, dates=None):
        """
        Analyze price data and return formatted results.
        
        This method must be implemented by all subclasses to perform their specific
        analysis on the provided price data.
        
        Args:
            prices (list): List of price values as floats
            decimal_places (int): Number of decimal places to use in formatted output
            dates (list, optional): List of datetime objects corresponding to prices
            
        Returns:
            str: Formatted analysis results
        
        Raises:
            NotImplementedError: If subclass doesn't implement this method
        """
        raise NotImplementedError("Subclasses must implement analyze()")


class StandardDeviationAnalysis(AnalysisModule):
    """
    Calculates and reports standard deviation of prices.
    
    This analysis measures the amount of variation or dispersion of price values.
    A low standard deviation indicates prices are close to the mean, while a high
    standard deviation indicates prices are spread out over a wider range.
    """
    def analyze(self, prices, decimal_places, dates=None):
        """
        Calculate standard deviation of prices.
        
        Args:
            prices (list): List of price values
            decimal_places (int): Decimal precision for formatting
            dates (ignored): Not used in this analysis
            
        Returns:
            str: Formatted standard deviation result or empty string if insufficient data
        """
        # Require at least 2 prices for meaningful standard deviation
        if len(prices) < 2:
            return ""
            
        stdev = statistics.stdev(prices)
        return f"Standard Deviation: £{stdev:.{decimal_places}f}\n"


class FivePointSummaryAnalysis(AnalysisModule):
    """
    Calculates five-point summary (min, Q1, median, Q3, max).
    
    This analysis provides a robust summary of the price distribution:
    - Minimum: Smallest value
    - Q1 (25th percentile): Value below which 25% of prices fall
    - Median (50th percentile): Middle value separating higher and lower halves
    - Q3 (75th percentile): Value below which 75% of prices fall
    - Maximum: Largest value
    """
    def analyze(self, prices, decimal_places, dates=None):
        """
        Calculate five-point summary of prices.
        
        Args:
            prices (list): List of price values
            decimal_places (int): Decimal precision for formatting
            dates (ignored): Not used in this analysis
            
        Returns:
            str: Formatted five-point summary
        """
        quartiles = np.percentile(prices, [25, 50, 75])
        return (
            "\nFive-Point Summary:\n"
            f"- Minimum: £{min(prices):.{decimal_places}f}\n"
            f"- Q1 (25th percentile): £{quartiles[0]:.{decimal_places}f}\n"
            f"- Median: £{quartiles[1]:.{decimal_places}f}\n"
            f"- Q3 (75th percentile): £{quartiles[2]:.{decimal_places}f}\n"
            f"- Maximum: £{max(prices):.{decimal_places}f}\n"
        )


class ConfidenceIntervalAnalysis(AnalysisModule):
    """
    Calculates 95% confidence interval for the mean price.
    
    This analysis estimates the range within which the true population mean price
    is likely to fall with 95% confidence. It uses the t-distribution which is
    appropriate for smaller sample sizes.
    """
    def analyze(self, prices, decimal_places, dates=None):
        """
        Calculate 95% confidence interval for mean price.
        
        Args:
            prices (list): List of price values
            decimal_places (int): Decimal precision for formatting
            dates (ignored): Not used in this analysis
            
        Returns:
            str: Formatted confidence interval or empty string if insufficient data
        """
        # Require at least 2 prices for meaningful confidence interval
        if len(prices) < 2:
            return ""
            
        confidence = 0.95
        n = len(prices)
        mean = statistics.mean(prices)
        stdev = statistics.stdev(prices)
        # Calculate critical value from t-distribution
        h = stdev * stats.t.ppf((1 + confidence) / 2, n - 1) / (n ** 0.5)
        return (
            f"\n95% Confidence Interval: £{mean-h:.{decimal_places}f} to "
            f"£{mean+h:.{decimal_places}f}\n"
        )


class OutlierDetectionAnalysis(AnalysisModule):
    """
    Identifies statistical outliers using the Interquartile Range (IQR) method.
    
    This analysis detects prices that are significantly higher or lower than the
    rest of the dataset. Outliers are defined as values that fall below:
        Q1 - 1.5 * IQR
    or above:
        Q3 + 1.5 * IQR
    where IQR = Q3 - Q1.
    """
    def analyze(self, prices, decimal_places, dates=None):
        """
        Identify statistical outliers in price data.
        
        Args:
            prices (list): List of price values
            decimal_places (int): Decimal precision for formatting
            dates (ignored): Not used in this analysis
            
        Returns:
            str: Formatted outlier report or empty string if insufficient data
        """
        # Require at least 2 prices for meaningful outlier detection
        if len(prices) < 2:
            return ""
            
        q1, q3 = np.percentile(prices, [25, 75])
        iqr = q3 - q1
        lower_bound = q1 - (1.5 * iqr)
        upper_bound = q3 + (1.5 * iqr)
        outliers = [p for p in prices if p < lower_bound or p > upper_bound]
        result = f"\nOutliers detected: {len(outliers)}\n"
        if outliers:
            result += (
                f"- Outlier values: {', '.join(f'£{x:.{decimal_places}f}' for x in sorted(outliers))}\n"
            )
        return result


class LineOfBestFitAnalysis(AnalysisModule):
    """
    Performs linear regression to identify price trends over time.
    
    This analysis calculates:
    - Slope: Daily price change (positive = increasing, negative = decreasing)
    - R-squared: Coefficient of determination (0-1, higher = better fit)
    - Trend direction: Increasing, decreasing, or stable
    """
    def analyze(self, prices, decimal_places, dates=None):
        """
        Perform linear regression on price data over time.
        
        Args:
            prices (list): List of price values
            decimal_places (int): Decimal precision for formatting (unused here)
            dates (list): Corresponding dates for the price values
            
        Returns:
            str: Formatted trend analysis or empty string if insufficient data
        """
        # Require at least 2 prices and corresponding dates
        if len(prices) < 2 or dates is None:
            return ""
            
        # Convert dates to numerical values (days since first date)
        date_nums = [(d - min(dates)).days for d in dates]
        
        # Perform linear regression
        slope, intercept, r_value, p_value, std_err = stats.linregress(date_nums, prices)
        
        # Format results
        result = "\nTrend Analysis:\n"
        result += f"- Slope: {slope:.4f} (price change per day)\n"
        result += f"- R-squared: {r_value**2:.4f}\n"
        
        # Determine trend direction
        if slope > 0:
            trend = "increasing"
        elif slope < 0:
            trend = "decreasing"
        else:
            trend = "stable"
        result += f"- Trend: Prices are {trend} over time\n"
        return result


# --- Constants ---
# Base directory for application resources
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Path to header image
HEADER_IMAGE = os.path.join(BASE_DIR, "Icons", "header_gradient.png")

# File paths for security components
SALT_FILE = os.path.join(BASE_DIR, "salt.bin")
ENCRYPTED_CREDS = os.path.join(BASE_DIR, "credentials.enc")

# Use a fixed salt for development (in production, should use random salt stored securely)
FIXED_SALT = b'\x00'*16  # Simple salt for testing

# --- Global Settings ---
# Default application settings (will be overridden by user-specific settings)
DEFAULT_SETTINGS = {
    'theme': 'dark',              # UI theme ('dark' or 'light')
    'font_multiplier': 1.0,       # Font size multiplier for accessibility
    'font_family': 'Segoe UI',    # Preferred font family
    'high_contrast': False,       # High contrast mode for accessibility
    'tooltips': True,             # Enable/disable tooltips
    'autosave': True,             # Automatically save data changes
    'decimal_places': 2,          # Decimal precision for numerical output
    'max_font_multiplier': 1.1    # Maximum allowed font size multiplier
}

# --- Encryption Functions ---
def derive_key(password, salt=None):
    """
    Derive encryption key from password using PBKDF2HMAC algorithm.
    
    This function implements Password-Based Key Derivation Function 2 (PBKDF2)
    with HMAC-SHA256 as the pseudorandom function. It's designed to be computationally
    intensive to protect against brute-force attacks.
    
    Args:
        password (str): User's password
        salt (bytes, optional): Cryptographic salt (defaults to fixed salt for development)
        
    Returns:
        bytes: Derived encryption key (32 bytes) base64-encoded for Fernet compatibility
    """
    salt = salt or FIXED_SALT
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,  # High iteration count to slow down brute-force attacks
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode()))

def encrypt_data(key, data):
    """
    Encrypt data using Fernet symmetric encryption.
    
    Fernet provides authenticated encryption ensuring:
    - Confidentiality: Data cannot be read without the key
    - Integrity: Tampered data will be detected
    
    Args:
        key (bytes): Encryption key (from derive_key)
        data (str): Data to encrypt
        
    Returns:
        bytes: Encrypted data
    """
    f = Fernet(key)
    return f.encrypt(data.encode())

def decrypt_data(key, encrypted_data):
    """
    Decrypt data using Fernet symmetric encryption.
    
    Args:
        key (bytes): Encryption key (from derive_key)
        encrypted_data (bytes): Data to decrypt
        
    Returns:
        str: Decrypted data
        
    Raises:
        cryptography.fernet.InvalidToken: If the key is incorrect or data is corrupted
    """
    f = Fernet(key)
    return f.decrypt(encrypted_data).decode()

def encrypt_file(key, input_path, output_path):
    """
    Encrypt a file using Fernet encryption.
    
    Args:
        key (bytes): Encryption key
        input_path (str): Path to plaintext file
        output_path (str): Path to save encrypted file
    """
    with open(input_path, 'r') as f:
        data = f.read()
    encrypted = encrypt_data(key, data)
    with open(output_path, 'wb') as f:
        f.write(encrypted)

# --- Credentials Setup ---
def setup_credentials_encryption():
    """
    Initialize encrypted credentials on first application run.
    
    Creates:
    1. Master encryption key derived from hardcoded master password
    2. Encrypted credentials file with default admin credentials
    
    Default credentials:
    - Username: admin
    - Password: password (SHA-256 hash: 5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8)
    """
    if not os.path.exists(ENCRYPTED_CREDS):
        # Create master key for credentials
        master_password = "trendmark_master_password"
        key = derive_key(master_password)
        
        # Create default credentials if none exist
        default_creds = "admin:5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8"
        with open(ENCRYPTED_CREDS, 'wb') as f:
            f.write(encrypt_data(key, default_creds))

# Initialize credentials encryption on module load
setup_credentials_encryption()

def get_user_paths(username):
    """
    Get user-specific paths for data and settings.
    
    Creates the following directory structure:
    Users/
    ├── [username]/
    │   ├── Data/
    │   │   └── trendmark_test_large.csv.enc
    │   └── PreferenceSettings/
    │       └── trendmark_settings.json.enc
    
    Args:
        username (str): Authenticated username
        
    Returns:
        dict: Paths to database and settings files
    """
    user_data_dir = os.path.join(BASE_DIR, "Users", username, "Data")
    user_settings_dir = os.path.join(BASE_DIR, "Users", username, "PreferenceSettings")
    
    # Create directories if they don't exist
    os.makedirs(user_data_dir, exist_ok=True)
    os.makedirs(user_settings_dir, exist_ok=True)
    
    return {
        'database_file': os.path.join(user_data_dir, "trendmark_test_large.csv.enc"),
        'settings_file': os.path.join(user_settings_dir, "trendmark_settings.json.enc")
    }

# Global variables that will be set after login
USER_PATHS = None    # User-specific paths
DATABASE_FILE = None # Encrypted database file path
SETTINGS_FILE = None # Encrypted settings file path
user_settings = DEFAULT_SETTINGS.copy() # Current user settings
encryption_key = None # User-specific encryption key

# --- Utility Functions ---
def encrypt_password(password):
    """
    Hash password using SHA-256 for secure storage.
    
    Note: In production systems, use specialized password hashing algorithms 
    like bcrypt or Argon2 instead of simple SHA-256.
    
    Args:
        password (str): Plaintext password
        
    Returns:
        str: SHA-256 hex digest of the password
    """
    return hashlib.sha256(password.encode()).hexdigest()

def authenticate_user(username, password):
    """
    Authenticate user against encrypted credentials.
    
    Process:
    1. Derive master key using hardcoded master password
    2. Decrypt credentials file
    3. Find username in credentials
    4. Compare hashed input password with stored hash
    
    Args:
        username (str): Input username
        password (str): Input password
        
    Returns:
        bool: True if authentication successful, False otherwise
    """
    # Master password for decrypting credentials
    master_password = "trendmark_master_password"
    key = derive_key(master_password)
    
    try:
        # Decrypt credentials from encrypted file
        with open(ENCRYPTED_CREDS, 'rb') as f:
            encrypted_data = f.read()
        decrypted_data = decrypt_data(key, encrypted_data)
        
        # Process decrypted credentials (format: "username:password_hash")
        for line in decrypted_data.splitlines():
            if ":" not in line:
                continue
            stored_user, stored_hash = line.strip().split(":", 1)
            if stored_user == username and stored_hash == encrypt_password(password):
                # Derive user-specific encryption key for their data
                global encryption_key
                encryption_key = derive_key(password)
                return True
    except Exception as e:
        print(f"Authentication error: {e}")
    return False

def save_settings():
    """Save current user settings to encrypted settings file."""
    if SETTINGS_FILE and encryption_key:
        try:
            # Encrypt settings before saving
            encrypted_data = encrypt_data(encryption_key, json.dumps(user_settings, indent=4))
            with open(SETTINGS_FILE, 'wb') as f:
                f.write(encrypted_data)
        except Exception as e:
            print(f"Error saving settings: {e}")

def apply_theme_settings(root):
    """
    Apply theme settings to the root window and return color scheme.
    
    The color scheme is determined by:
    - Theme (dark/light)
    - High contrast mode
    
    Returns tuple:
        (bg_color, fg_color, accent_color, island_color, island_fg_color)
    """
    if user_settings['high_contrast']:
        # High contrast theme (accessibility)
        bg_color = "#000000"       # Black background
        fg_color = "#FFFFFF"       # White text
        accent_color = "#FFFF00"   # Yellow accents
        island_color = "#000000"   # Black islands
        island_fg_color = "#FFFF00"# Yellow text on islands
    elif user_settings['theme'] == 'dark':
        # Dark theme (default)
        bg_color = "#1B1C1E"       # Dark gray background
        fg_color = "#FFFFFF"       # White text
        accent_color = "#4EC2FF"   # Light blue accents
        island_color = "#2B2C3F"   # Dark blue islands
        island_fg_color = "#FFFFFF"# White text on islands
    else:  # light theme
        # Light theme
        bg_color = "#F5F5F5"       # Light gray background
        fg_color = "#000000"       # Black text
        accent_color = "#3D62FF"   # Blue accents
        island_color = "#D3D3D3"   # Light gray islands
        island_fg_color = "#000000"# Black text on islands
    
    # Apply background color to root window
    root.configure(bg=bg_color)
    
    return bg_color, fg_color, accent_color, island_color, island_fg_color

def icon_button(parent, text, icon_path, command=None, width=110, bg="#F5A623", fg="black", font=None, **kwargs):
    """
    Create a styled button with an icon.
    
    This helper function creates consistent buttons throughout the UI with:
    - Custom background and foreground colors
    - Icon placement
    - Font scaling based on user settings
    
    Args:
        parent: Parent widget
        text (str): Button text
        icon_path (str): Path to icon image
        command: Callback function
        width (int): Button width
        bg (str): Background color
        fg (str): Text color
        font: Custom font tuple (family, size, weight)
        **kwargs: Additional keyword arguments for Button
        
    Returns:
        tk.Frame: Frame containing the button
    """
    # Calculate font size based on user preferences
    base_font_size = 9
    if font is None:
        font_size = int(base_font_size * user_settings['font_multiplier'])
        font = (user_settings['font_family'], font_size, "bold")
    
    # Create container frame
    frame = tk.Frame(parent, bg=bg, bd=0, highlightthickness=0)
    
    try:
        # Load and resize icon
        img = Image.open(icon_path).resize((18, 18), Image.Resampling.LANCZOS)
        img_tk = ImageTk.PhotoImage(img)
    except Exception as e:
        img_tk = None
        
    # Create button inside frame
    btn = tk.Button(
        frame,
        text=" " + text,  # Space for icon-text separation
        font=font,
        bg=bg,
        fg=fg,
        image=img_tk,
        compound="left",  # Icon on left, text on right
        width=width,
        relief="flat",
        command=command,
        highlightthickness=0,
        bd=0,
        **kwargs
    )
    
    # Retain reference to image to prevent garbage collection
    if img_tk:
        btn.image = img_tk
        
    btn.pack()
    return frame

# --- Settings Window ---
def open_settings_window(parent, state):
    """
    Open the application settings window.
    
    This window allows users to customize:
    - Theme and appearance
    - Font settings
    - Application behavior
    - Data display preferences
    
    Args:
        parent: Parent window
        state: Application state object
    """
    if state.settings_window_open:
        return
    
    # Set state to prevent multiple settings windows
    state.settings_window_open = True
    
    # Create settings window
    settings_win = tk.Toplevel(parent)
    settings_win.title("TrendMark Settings")
    settings_win.geometry("800x600")
    settings_win.resizable(False, False)
    
    def on_closing():
        """Handle window close event."""
        state.settings_window_open = False
        settings_win.destroy()
    
    settings_win.protocol("WM_DELETE_WINDOW", on_closing)
    
    # Apply current theme to settings window
    bg_color, fg_color, accent_color, island_color, island_fg_color = apply_theme_settings(settings_win)
    
    # Header section
    header_frame = tk.Frame(settings_win, bg=bg_color)
    header_frame.pack(fill="x", pady=(10, 20))
    tk.Label(
        header_frame, 
        text="Application Settings", 
        font=(user_settings['font_family'], 16, "bold"), 
        bg=bg_color, 
        fg=accent_color
    ).pack()
    
    # Main content container
    main_frame = tk.Frame(settings_win, bg=bg_color)
    main_frame.pack(fill="both", expand=True, padx=20)
    
    # --- Theme Settings Section ---
    theme_frame = tk.LabelFrame(
        main_frame, 
        text="Theme & Appearance", 
        font=(user_settings['font_family'], 10, "bold"), 
        bg=bg_color, 
        fg=fg_color,
        padx=10,
        pady=10
    )
    theme_frame.pack(fill="x", pady=5)
    
    # Theme selection radio buttons
    theme_var = tk.StringVar(value=user_settings['theme'])
    tk.Radiobutton(
        theme_frame, 
        text="Dark Theme", 
        variable=theme_var, 
        value="dark",
        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])), 
        bg=bg_color, 
        fg=fg_color,
        selectcolor=bg_color,
        activebackground=bg_color,
        activeforeground=fg_color
    ).pack(anchor="w", padx=10, pady=2)
    
    tk.Radiobutton(
        theme_frame, 
        text="Light Theme", 
        variable=theme_var, 
        value="light",
        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])), 
        bg=bg_color, 
        fg=fg_color,
        selectcolor=bg_color,
        activebackground=bg_color,
        activeforeground=fg_color
    ).pack(anchor="w", padx=10, pady=2)
    
    # High contrast mode checkbox
    high_contrast_var = tk.BooleanVar(value=user_settings['high_contrast'])
    tk.Checkbutton(
        theme_frame,
        text="High Contrast Mode",
        variable=high_contrast_var,
        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])),
        bg=bg_color,
        fg=fg_color,
        selectcolor=bg_color,
        activebackground=bg_color,
        activeforeground=fg_color
    ).pack(anchor="w", padx=10, pady=2)
    
    # --- Font Settings Section ---
    font_frame = tk.LabelFrame(
        main_frame, 
        text="Font Settings", 
        font=(user_settings['font_family'], 10, "bold"), 
        bg=bg_color, 
        fg=fg_color,
        padx=10,
        pady=10
    )
    font_frame.pack(fill="x", pady=5)
    
    # Font size multiplier
    tk.Label(
        font_frame,
        text="Font Size Multiplier:",
        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])),
        bg=bg_color,
        fg=fg_color
    ).pack(anchor="w", padx=10, pady=2)
    
    multiplier_var = tk.DoubleVar(value=user_settings['font_multiplier'])
    multiplier_slider = tk.Scale(
        font_frame,
        from_=0.5,
        to=user_settings['max_font_multiplier'],
        resolution=0.1,
        orient="horizontal",
        variable=multiplier_var,
        bg=bg_color,
        fg=fg_color,
        highlightthickness=0,
        troughcolor=accent_color
    )
    multiplier_slider.pack(fill="x", padx=10, pady=5)
    
    # Font family selection
    tk.Label(
        font_frame,
        text="Font Family:",
        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])),
        bg=bg_color,
        fg=fg_color
    ).pack(anchor="w", padx=10, pady=2)
    
    families = ['Segoe UI', 'Arial', 'Helvetica', 'Times New Roman', 'Courier New']
    family_var = tk.StringVar(value=user_settings['font_family'])
    family_menu = ttk.Combobox(
        font_frame,
        textvariable=family_var,
        values=families,
        state="readonly",
        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']))
    )
    family_menu.pack(fill="x", padx=10, pady=5)
    
    # --- Application Behavior Section ---
    behavior_frame = tk.LabelFrame(
        main_frame, 
        text="Application Behavior", 
        font=(user_settings['font_family'], 10, "bold"), 
        bg=bg_color, 
        fg=fg_color,
        padx=10,
        pady=10
    )
    behavior_frame.pack(fill="x", pady=5)
    
    # Tooltips toggle
    tooltips_var = tk.BooleanVar(value=user_settings['tooltips'])
    tk.Checkbutton(
        behavior_frame,
        text="Enable Tooltips",
        variable=tooltips_var,
        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])),
        bg=bg_color,
        fg=fg_color,
        selectcolor=bg_color,
        activebackground=bg_color,
        activeforeground=fg_color
    ).pack(anchor="w", padx=10, pady=2)
    
    # Autosave toggle
    autosave_var = tk.BooleanVar(value=user_settings['autosave'])
    tk.Checkbutton(
        behavior_frame,
        text="Enable Autosave",
        variable=autosave_var,
        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])),
        bg=bg_color,
        fg=fg_color,
        selectcolor=bg_color,
        activebackground=bg_color,
        activeforeground=fg_color
    ).pack(anchor="w", padx=10, pady=2)
    
    # Decimal places configuration
    tk.Label(
        behavior_frame,
        text="Decimal Places in Results:",
        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])),
        bg=bg_color,
        fg=fg_color
    ).pack(anchor="w", padx=10, pady=2)
    
    decimal_var = tk.IntVar(value=user_settings['decimal_places'])
    decimal_spin = tk.Spinbox(
        behavior_frame,
        from_=0,
        to=6,
        textvariable=decimal_var,
        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])),
        bg=bg_color,
        fg=fg_color,
        insertbackground=fg_color,
        highlightthickness=0
    )
    decimal_spin.pack(anchor="w", padx=10, pady=5)
    
    # --- Save/Cancel Buttons ---
    button_frame = tk.Frame(settings_win, bg=bg_color)
    button_frame.pack(fill="x", pady=(10, 20), padx=20)
    
    def save_changes():
        """Save settings changes and close window."""
        # Validate font multiplier
        multiplier_value = multiplier_var.get()
        if multiplier_value > user_settings['max_font_multiplier']:
            multiplier_var.set(user_settings['max_font_multiplier'])

        # Update settings dictionary
        user_settings['theme'] = theme_var.get()
        user_settings['high_contrast'] = high_contrast_var.get()
        user_settings['font_multiplier'] = multiplier_var.get()
        user_settings['font_family'] = family_var.get()
        user_settings['tooltips'] = tooltips_var.get()
        user_settings['autosave'] = autosave_var.get()
        user_settings['decimal_places'] = decimal_var.get()
        
        # Persist settings
        save_settings()
        messagebox.showinfo("Settings Saved", "Settings have been saved. Some changes may require restart to take full effect.")
        
        # Close window
        state.settings_window_open = False
        settings_win.destroy()
    
    # Save button
    save_btn = tk.Button(
        button_frame,
        text="Save Changes",
        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"),
        bg="#4CAF50",
        fg="white",
        relief="flat",
        command=save_changes
    )
    save_btn.pack(side="right", padx=5)
    
    # Cancel button
    cancel_btn = tk.Button(
        button_frame,
        text="Cancel",
        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"),
        bg="#992A2A",
        fg="white",
        relief="flat",
        command=lambda: [setattr(state, 'settings_window_open', False), settings_win.destroy()]
    )
    cancel_btn.pack(side="right", padx=5)

# --- Main Application Window ---
def open_main_page(root, username):
    """
    Open the main application window after successful login.
    
    This function:
    1. Sets up user-specific paths and settings
    2. Loads user settings from encrypted storage
    3. Creates the main application window
    4. Initializes application state
    5. Builds the UI components
    
    Args:
        root: Login window (to be destroyed)
        username (str): Authenticated username
    """
    global USER_PATHS, DATABASE_FILE, SETTINGS_FILE, user_settings
    
    # Set paths for the logged-in user
    USER_PATHS = get_user_paths(username)
    DATABASE_FILE = USER_PATHS['database_file']
    SETTINGS_FILE = USER_PATHS['settings_file']
    
    # Load settings for this user
    try:
        if os.path.exists(SETTINGS_FILE) and encryption_key:
            with open(SETTINGS_FILE, 'rb') as f:
                encrypted_data = f.read()
            decrypted_data = decrypt_data(encryption_key, encrypted_data)
            user_settings = json.loads(decrypted_data)
    except Exception as e:
        print(f"Error loading settings: {e}. Using default settings.")
        user_settings = DEFAULT_SETTINGS.copy()
    
    # Ensure all settings are present (handle missing keys)
    for key in DEFAULT_SETTINGS:
        if key not in user_settings:
            user_settings[key] = DEFAULT_SETTINGS[key]
    
    # Save settings if they were reset to defaults
    save_settings()
    
    # Close login window
    root.destroy()
    
    # Create main application window
    main = tk.Tk()
    main.title("TrendMark - Import Data")
    main.geometry("1400x700")
    
    # Apply theme settings
    bg_color, fg_color, accent_color, island_color, island_fg_color = apply_theme_settings(main)
    main.configure(bg=bg_color)

    class AppState:
        """
        Class to manage application state.
        
        This class maintains the current state of the application including:
        - Imported data
        - Analysis settings
        - Display preferences
        - User notes
        
        It also handles data persistence to encrypted storage.
        """
        def __init__(self):
            """Initialize application state with default values."""
            self.data_rows = []  # List of (date, product, price) tuples
            
            # Manual entry form state
            self.manual_entry = {'date': '', 'product': '', 'price': ''}
            
            # Analysis module state
            self.analyze_state = {
                'selected_item': None,   # Currently selected product for analysis
                'group_by': 'Date',      # Grouping dimension (Date/Price)
                'analysis_options': {    # Toggle states for analysis features
                    'line_of_best_fit': True,
                    'standard_deviation': True,
                    'five_point_summary': True,
                    'confidence_interval': True,
                    'outlier_detection': True
                }
            }
            
            # Display module state
            self.display_state = {
                'selected_item': None,     # Selected product for display
                'selected_graphs': []      # List of selected graph types
            }
            
            # UI state variables
            self.graph_vars = {}           # Tkinter variables for graph toggles
            self.notes = []                # User notes/comments
            self.settings_window_open = False  # Settings window state
            
            # Load data from encrypted database
            self.load_from_database()
        
        def load_from_database(self):
            """
            Load data from encrypted database file.
            
            Handles:
            - Creating new database if none exists
            - Decrypting data with user key
            - Parsing CSV content
            - Handling decryption failures
            """
            try:
                # Create empty database if it doesn't exist
                if not os.path.exists(DATABASE_FILE):
                    print(f"ℹ️ Database file not found, creating new one: {DATABASE_FILE}")
                    self.save_to_database()  # Create empty encrypted file
                    return
                    
                if encryption_key:
                    with open(DATABASE_FILE, 'rb') as f:
                        encrypted_data = f.read()
                    
                    # Handle empty file case
                    if len(encrypted_data) == 0:
                        print("ℹ️ Database file is empty")
                        self.data_rows = []
                        return
                    
                    try:
                        # Attempt decryption
                        decrypted_data = decrypt_data(encryption_key, encrypted_data)
                    except:
                        # Handle decryption failure (likely due to wrong key)
                        print("⚠️ Decryption failed - creating new database")
                        self.data_rows = []
                        self.save_to_database()
                        return
                    
                    # Use StringIO to simulate file for CSV reader
                    f = StringIO(decrypted_data)
                    reader = csv.DictReader(f)
                    self.data_rows = []
                    
                    # Process each CSV row
                    for row in reader:
                        # Validate required columns
                        if all(col in row for col in ["Date", "Product", "Price"]):
                            try:
                                date = row["Date"].strip()
                                product = row["Product"].strip()
                                price = float(row["Price"].strip())
                                self.data_rows.append((date, product, f"{price:.2f}"))
                            except ValueError:
                                # Skip invalid price values
                                continue
                    print(f"✅ Loaded {len(self.data_rows)} rows from database")
                else:
                    print(f"⚠️ Encryption key missing, cannot load database: {DATABASE_FILE}")
            except Exception as e:
                print(f"❌ Error loading database: {e}")
        
        def save_to_database(self):
            """
            Save current data to encrypted database file.
            
            Uses a temporary file during write operation to prevent data loss
            if the process is interrupted.
            """
            if not encryption_key:
                print("⚠️ No encryption key available, skipping save")
                return
                
            try:
                # Use temporary file during save
                temp_file = DATABASE_FILE + ".tmp"
                
                # Write to a StringIO buffer first
                buffer = StringIO()
                writer = csv.writer(buffer)
                writer.writerow(["Date", "Product", "Price"])
                writer.writerows(self.data_rows)
                
                # Get the CSV content
                csv_content = buffer.getvalue()
                
                # Encrypt the content
                encrypted_data = encrypt_data(encryption_key, csv_content)
                
                # Write encrypted data to temp file
                with open(temp_file, 'wb') as f:
                    f.write(encrypted_data)
                
                # Atomically replace the original file
                if os.path.exists(DATABASE_FILE):
                    os.replace(temp_file, DATABASE_FILE)
                else:
                    os.rename(temp_file, DATABASE_FILE)
                
                print(f"💾 Saved {len(self.data_rows)} rows to database")
            except Exception as e:
                print(f"❌ Error saving to database: {e}")
                # Clean up temporary file if exists
                if os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except:
                        pass
        
        def backup_database(self):
            """
            Create a timestamped backup of the database.
            
            Returns:
                bool: True if backup successful, False otherwise
            """
            backup_file = f"{DATABASE_FILE}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            try:
                shutil.copy2(DATABASE_FILE, backup_file)
                print(f"✅ Created backup: {backup_file}")
                return True
            except Exception as e:
                print(f"❌ Failed to create backup: {e}")
                return False
    
    # Initialize application state
    state = AppState()
    
    # --- UI Components ---
    
    # Application header with logo
    try:
        # Load and display header image
        header_img = Image.open(HEADER_IMAGE).resize((1400, 50), Image.Resampling.LANCZOS)
        header_img_tk = ImageTk.PhotoImage(header_img)
        header = tk.Canvas(main, width=1400, height=50, highlightthickness=0, bd=0)
        header.pack()
        header.create_image(0, 0, anchor="nw", image=header_img_tk)
        header.create_text(10, 25, anchor="w", text="TrendMark Solutions", 
                          fill="white", font=(user_settings['font_family'], 16, "bold"))
        header.image = header_img_tk
    except Exception as e:
        # Fallback if image loading fails
        print("Error loading header image:", e)
        header = tk.Canvas(main, width=1400, height=50, highlightthickness=0, bd=0, bg="#2B2C3F")
        header.pack()
        header.create_text(10, 25, anchor="w", text="TrendMark Solutions", 
                          fill="white", font=(user_settings['font_family'], 16, "bold"))

    # Toolbar for main navigation
    toolbar_group = tk.LabelFrame(main, bg=island_color, bd=0)
    toolbar_group.pack(pady=(5, 0), padx=10, fill="x")
    toolbar = tk.Frame(toolbar_group, bg=island_color)
    toolbar.pack(pady=5)

    # Content area for tab-specific content
    content_frame = tk.Frame(main, bg=bg_color)
    content_frame.pack(fill="both", expand=True)

    def clear_content():
        """Clear the content frame when switching tabs."""
        for widget in content_frame.winfo_children():
            widget.destroy()

    # --- Import Tab Functions ---
    def show_import_tab():
        """
        Display the data import interface.
        
        This tab allows users to:
        - Import CSV files
        - Enter data manually
        - View and manage imported data
        - Create database backups
        """
        clear_content()
        
        # Input section container
        input_section = tk.Frame(content_frame, bg=bg_color)
        input_section.pack(pady=10, padx=10, fill="x")

        input_island = tk.LabelFrame(input_section, bg=island_color, bd=0)
        input_island.pack(fill="x")

        # CSV upload frame
        upload_frame = tk.LabelFrame(input_island, text="Upload CSV File", 
                                   font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), 
                                   fg=island_fg_color, bg=island_color)
        upload_frame.grid(row=0, column=0, padx=10, pady=5)

        # Data preview container
        data_island = tk.LabelFrame(content_frame, bg=island_color, bd=0)
        data_island.pack(padx=10, pady=10, fill="x")
        data_group = tk.Frame(data_island, bg=island_color)
        data_group.pack()

        data_preview = tk.LabelFrame(data_group, text="Data Preview", 
                                   font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), 
                                   fg=island_fg_color, bg=island_color)
        data_preview.grid(row=0, column=0, padx=10)

        # Search/filter functionality
        search_frame = tk.Frame(data_preview, bg=island_color)
        search_frame.pack(fill='x', padx=5, pady=(5, 0))
        
        tk.Label(search_frame, text="Search:", bg=island_color, fg=island_fg_color, 
                font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']))).pack(side='left', padx=(0, 5))
        
        search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=search_var, 
                               font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])), 
                               bg=bg_color, fg=fg_color, insertbackground=fg_color,
                               relief='flat', highlightthickness=1, highlightcolor=accent_color)
        search_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        # Clear search button
        search_clear_btn = tk.Button(search_frame, text="×", font=(user_settings['font_family'], 8), 
                                   bg=island_color, fg=island_fg_color, bd=0,
                                   command=lambda: [search_var.set(''), search_entry.focus()])
        search_clear_btn.pack(side='left')

        # Table container with scrollbars
        table_container = tk.Frame(data_preview, bg=island_color)
        table_container.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Vertical scrollbar
        vertical_scrollbar = ttk.Scrollbar(table_container)
        vertical_scrollbar.pack(side="right", fill="y")
        
        # Horizontal scrollbar
        horizontal_scrollbar = ttk.Scrollbar(table_container, orient="horizontal")
        horizontal_scrollbar.pack(side="bottom", fill="x")
        
        # Data table (Treeview widget)
        table = ttk.Treeview(
            table_container,
            columns=("Date", "Product", "Price"),
            show="headings",
            height=10,
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )
        table.pack(side="left", fill="both", expand=True)
        
        # Configure scrollbars
        vertical_scrollbar.config(command=table.yview)
        horizontal_scrollbar.config(command=table.xview)
        
        # Configure columns
        table.column("Date", width=120, anchor="center")
        table.column("Product", width=120, anchor="center")
        table.column("Price", width=80, anchor="center")
        
        # Set column headings
        for col in ("Date", "Product", "Price"):
            table.heading(col, text=col)
        
        # Apply theme to table
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Treeview",
            background=bg_color,
            foreground=fg_color,
            rowheight=25,
            fieldbackground=bg_color,
            borderwidth=0,
            font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])))
        style.configure(
            "Treeview.Heading",
            background=island_color,
            foreground=island_fg_color,
            font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"))
        style.configure(
            "Vertical.TScrollbar",
            troughcolor=island_color,
            background=accent_color
        )
        style.configure(
            "Horizontal.TScrollbar",
            troughcolor=island_color,
            background=accent_color
        )
        
        # Populate table with current data
        all_data = []  # Store all data for filtering
        for row in state.data_rows:
            table.insert("", "end", values=row)
            all_data.append(row)

        def filter_table(*args):
            """Filter table based on search term."""
            search_term = search_var.get().lower()
            
            # Clear current table
            for item in table.get_children():
                table.delete(item)
                
            # Show all data if search is empty
            if not search_term:
                for row in all_data:
                    table.insert("", "end", values=row)
                return
                
            # Filter data based on search term
            filtered_data = [
                row for row in all_data 
                if (search_term in row[0].lower() or  # Date
                    search_term in row[1].lower() or  # Product
                    search_term in row[2].lower())    # Price
            ]
            
            # Insert filtered data
            for row in filtered_data:
                table.insert("", "end", values=row)

        # Bind search variable to filter function
        search_var.trace_add("write", filter_table)

        def process_csv_file(filepath):
            """Process and import CSV file."""
            if not filepath:
                return
                
            try:
                # Clear existing data
                for item in table.get_children():
                    table.delete(item)
                state.data_rows.clear()
                all_data.clear()
                
                with open(filepath, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    required_columns = {"Date", "Product", "Price"}
                    
                    # Validate required columns
                    if not required_columns.issubset(set(reader.fieldnames)):
                        raise ValueError("CSV must contain Date, Product, and Price columns")
                        
                    # Process each row
                    for row in reader:
                        try:
                            date = row["Date"].strip()
                            product = row["Product"].strip()
                            price = float(row["Price"].strip())
                            row_data = (date, product, f"{price:.2f}")
                            state.data_rows.append(row_data)
                            all_data.append(row_data)
                            table.insert("", "end", values=row_data)
                        except ValueError as ve:
                            # Skip rows with invalid prices
                            print(f"Skipping invalid row: {row} - {str(ve)}")
                            continue
                            
                # Save imported data
                state.save_to_database()
                messagebox.showinfo("Success", f"Imported {len(state.data_rows)} rows from CSV")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to import CSV:\n{str(e)}")

        # CSV import button
        choose_file_btn = icon_button(
            upload_frame, 
            "Choose File", 
            os.path.join(BASE_DIR, "Icons", "choose_file_icon.png"), 
            bg="#F5A623", 
            fg="black", 
            width=110,
            command=lambda: process_csv_file(filedialog.askopenfilename(
                title="Select CSV File",
                filetypes=(("CSV files", "*.csv"), ("All files", "*.*"))
                ))
        )
        choose_file_btn.pack(padx=10, pady=10)

        # Manual entry section
        manual_btn_frame = tk.LabelFrame(input_island, text="Manual Data Entry", 
                                       font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), 
                                       fg=island_fg_color, bg=island_color)
        manual_btn_frame.grid(row=0, column=1, padx=10, pady=5)
        manual_entry_btn = icon_button(
            manual_btn_frame, "Manual Entry", os.path.join(BASE_DIR, "Icons", "manual_entry_icon.png"), bg="#FFA500", fg="black", width=110
        )
        manual_entry_btn.pack(padx=10, pady=10)

        # Manual entry fields
        entry_fields_group = tk.LabelFrame(input_island, text="Manual Data Entry Field", 
                                         font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), 
                                         fg=island_fg_color, bg=island_color)
        entry_fields_group.grid(row=0, column=2, padx=10, pady=5)

        # Field labels
        label_frame = tk.Frame(entry_fields_group, bg=island_color)
        label_frame.grid(row=0, column=0, columnspan=3, pady=(0, 5))
        tk.Label(label_frame, text="Date (DD/MM/YY)", font=(user_settings['font_family'], 8, "bold"), 
                bg=island_color, fg=island_fg_color, width=15).grid(row=0, column=0)
        tk.Label(label_frame, text="Product", font=(user_settings['font_family'], 8, "bold"), 
                bg=island_color, fg=island_fg_color, width=15).grid(row=0, column=1)
        tk.Label(label_frame, text="Price", font=(user_settings['font_family'], 8, "bold"), 
                bg=island_color, fg=island_fg_color, width=10).grid(row=0, column=2)

        # Entry fields
        entry_date = tk.Entry(entry_fields_group, width=15, 
                             font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), 
                             bg=bg_color, fg=fg_color, insertbackground="white", 
                             highlightthickness=0, relief="flat")
        entry_product = tk.Entry(entry_fields_group, width=15, 
                               font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), 
                               bg=bg_color, fg=fg_color, insertbackground="white", 
                               highlightthickness=0, relief="flat")
        entry_price = tk.Entry(entry_fields_group, width=10, 
                             font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), 
                             bg=bg_color, fg=fg_color, insertbackground="white", 
                             highlightthickness=0, relief="flat")

        # Set initial values
        entry_date.insert(0, state.manual_entry['date'])
        entry_product.insert(0, state.manual_entry['product'])
        entry_price.insert(0, state.manual_entry['price'])

        entry_date.grid(row=1, column=0, padx=5, pady=5)
        entry_product.grid(row=1, column=1, padx=5, pady=5)
        entry_price.grid(row=1, column=2, padx=5, pady=5)

        def add_manual_entry():
            """Add manually entered data with validation."""
            # Get field values
            date = entry_date.get().strip()
            product = entry_product.get().strip()
            price = entry_price.get().strip()
            
            # Update state
            state.manual_entry = {
                'date': date,
                'product': product,
                'price': price
            }
            
            # Validation: Existence checks
            if not date or not product or not price:
                messagebox.showerror("Invalid Entry", "All fields must be filled.")
                return
                
            # Validation: Format check (date)
            if not re.match(r'^\d{1,2}/\d{1,2}/\d{2}$', date):
                messagebox.showerror("Invalid Entry", "Date must be in format DD/MM/YY.")
                return
            
            try:
                # Validation: Type check (price)
                # Using eval for simple expressions (e.g., "19.99" or "15+2.5")
                price_val = eval(price, {"__builtins__": {}})
                if not isinstance(price_val, (int, float)):
                    raise ValueError
                    
                # Validation: Range check (price)
                if price_val < 0:
                    messagebox.showerror("Invalid Entry", "Price cannot be negative.")
                    return
            except Exception:
                messagebox.showerror("Invalid Entry", "Price must be a valid number or expression.")
                return
                
            try:
                # Additional date validation
                datetime.strptime(date, "%d/%m/%y")
            except ValueError:
                messagebox.showerror("Invalid Entry", "Date must be in DD/MM/YY format.")
                return
            
            # Create data row
            row_data = (date, product, f"{price_val:.2f}")
            
            # Update table and state
            table.insert("", "end", values=row_data)
            state.data_rows.append(row_data)
            all_data.append(row_data)
            
            # Persist data
            state.save_to_database()
            
            # Clear fields
            entry_date.delete(0, tk.END)
            entry_product.delete(0, tk.END)
            entry_price.delete(0, tk.END)
            state.manual_entry = {'date': '', 'product': '', 'price': ''}

        def delete_selected_rows():
            """Delete selected rows from the dataset."""
            selected_items = table.selection()
            for item in selected_items:
                vals = table.item(item, "values")
                table.delete(item)
                try:
                    # Remove from data structures
                    state.data_rows.remove(tuple(vals))
                    all_data.remove(tuple(vals))
                except ValueError:
                    pass
            # Persist changes
            state.save_to_database()

        def clear_all_data():
            """Clear all data with confirmation."""
            if messagebox.askyesno("Clear All Data", "Are you sure you want to clear all data?"):
                # Clear UI
                for item in table.get_children():
                    table.delete(item)
                # Clear data
                state.data_rows.clear()
                all_data.clear()
                # Persist empty state
                state.save_to_database()

        # Action buttons frame
        button_frame = tk.Frame(data_group, bg=island_color)
        button_frame.grid(row=0, column=1, padx=10)
        
        # Confirm button
        confirm_btn = icon_button(
            button_frame, "Confirm Entry Addition", os.path.join(BASE_DIR, "Icons", "confirm_icon.png"), 
            bg="#4CAF50", fg="white", width=180, command=add_manual_entry
        )
        confirm_btn.pack(pady=5)
        
        # Delete button
        delete_btn = icon_button(
            button_frame, "Delete Selected Rows", os.path.join(BASE_DIR, "Icons", "delete_icon.png"), 
            bg="#F5A623", fg="black", width=180, command=delete_selected_rows
        )
        delete_btn.pack(pady=5)
        
        # Clear button
        clear_btn = icon_button(
            button_frame, "Clear all Data", os.path.join(BASE_DIR, "Icons", "clear_icon.png"), 
            bg="#992A2A", fg="black", width=180, command=clear_all_data
        )
        clear_btn.pack(pady=5)

        # Backup button
        backup_btn = icon_button(
            button_frame, "Create Backup", os.path.join(BASE_DIR, "Icons", "backup_icon.png"), 
            bg="#3D62FF", fg="black", width=180,
            command=lambda: state.backup_database() and messagebox.showinfo("Backup", "Database backup created successfully")
        )
        backup_btn.pack(pady=5)

    # --- Analyze Tab Functions ---
    def show_analyze_tab():
        """
        Display the data analysis interface.
        
        This tab allows users to:
        - Select analysis options
        - Choose products to analyze
        - Run statistical analyses
        - View analysis results
        """
        clear_content()
        analyze_body = tk.Frame(content_frame, bg=bg_color)
        analyze_body.pack(fill="both", expand=True, padx=10, pady=10)
        analyze_body.grid_columnconfigure(0, weight=0, minsize=200)
        analyze_body.grid_columnconfigure(1, weight=0, minsize=200)
        analyze_body.grid_columnconfigure(2, weight=1)

        # Analysis options panel
        analysis_options_frame = tk.LabelFrame(
            analyze_body, text="Analysis Options",
            font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold", "underline"),
            fg=island_fg_color, bg=island_color, padx=10, pady=10, labelanchor="n"
        )
        analysis_options_frame.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0,15), pady=5)

        analysis_vars = {}
        analysis_options = [
            ("Line of Best Fit", "line_of_best_fit"),
            ("Standard Deviation", "standard_deviation"),
            ("5-Point Summary", "five_point_summary"),
            ("Confidence Interval", "confidence_interval"),
            ("Outlier Detection", "outlier_detection")
        ]

        # Create analysis option checkboxes
        for text, key in analysis_options:
            var = tk.BooleanVar(value=state.analyze_state['analysis_options'].get(key, True))
            analysis_vars[key] = var
            
            cb = tk.Checkbutton(
                analysis_options_frame, text=text, variable=var,
                font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), bg=island_color, fg=island_fg_color,
                activebackground=island_color, activeforeground=island_fg_color,
                highlightthickness=0, anchor="w", selectcolor=island_color,
                command=lambda k=key, v=var: state.analyze_state['analysis_options'].update({k: v.get()})
            )
            cb.pack(anchor="w", pady=2)

        # Center panel for product selection
        center_panel = tk.Frame(analyze_body, bg=bg_color)
        center_panel.grid(row=0, column=1, rowspan=2, sticky="n", padx=5, pady=5)

        # Product selection frame
        select_item_frame = tk.LabelFrame(
            center_panel, text="Select Item to Analyse",
            font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold", "underline"),
            fg=island_fg_color, bg=island_color, padx=10, pady=5, labelanchor="n"
        )
        select_item_frame.pack(fill="x", pady=(0, 12), padx=10, ipadx=10)

        item_var = tk.StringVar(value=state.analyze_state['selected_item'])
        unique_products = sorted({row[1] for row in state.data_rows})
        
        if unique_products:
            # Create radio buttons for each product
            for prod in unique_products:
                rb = tk.Radiobutton(
                    select_item_frame, text=prod, value=prod, variable=item_var,
                    font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"),
                    bg=island_color, fg=island_fg_color,
                    activebackground=island_color, activeforeground=island_fg_color,
                    highlightthickness=0, anchor="w", selectcolor=island_color,
                    command=lambda: state.analyze_state.update({'selected_item': item_var.get()})
                )
                rb.pack(anchor="w", pady=2)
        else:
            tk.Label(select_item_frame, text="No products imported yet.",
                     fg=island_fg_color, bg=island_color, 
                     font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "italic")).pack()

        # Grouping options frame
        group_by_frame = tk.LabelFrame(
            center_panel, text="Group By",
            font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold", "underline"),
            fg=island_fg_color, bg=island_color, padx=10, pady=5, labelanchor="n"
        )
        group_by_frame.pack(fill="x", pady=(0, 2), padx=10, ipadx=10)

        group_var = tk.StringVar(value=state.analyze_state['group_by'])
        for text in ["Date", "Price"]:
            rb = tk.Radiobutton(
                group_by_frame, text=text, value=text, variable=group_var,
                font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), bg=island_color, fg=island_fg_color,
                activebackground=island_color, activeforeground=island_fg_color,
                highlightthickness=0, anchor="w", selectcolor=island_color,
                command=lambda: state.analyze_state.update({'group_by': group_var.get()})
            )
            rb.pack(anchor="w", pady=2)

        # Analysis output panel
        analysis_output_frame = tk.LabelFrame(
            analyze_body, text="Analysis Output",
            font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold", "underline"),
            fg=island_fg_color, bg=island_color, padx=10, pady=10, labelanchor="n"
        )
        analysis_output_frame.grid(row=0, column=2, rowspan=2, sticky="nsew", padx=(15,0), pady=5)

        # Output scrollbar
        output_scroll = tk.Scrollbar(analysis_output_frame)
        output_scroll.pack(side="right", fill="y")

        # Output text area
        output_text = tk.Text(
            analysis_output_frame, 
            wrap=tk.WORD, 
            yscrollcommand=output_scroll.set,
            bg=bg_color, 
            fg=fg_color, 
            font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])),
            padx=10,
            pady=10
        )
        output_text.pack(fill="both", expand=True)
        output_scroll.config(command=output_text.yview)

        def run_analysis():
            """Run selected analyses and display results."""
            selected_product = state.analyze_state['selected_item']
            analysis_options = state.analyze_state['analysis_options']
            
            # Validate selection
            if not selected_product:
                messagebox.showwarning("Warning", "Please select a product to analyze")
                return
                
            # Filter data for selected product
            product_data = [row for row in state.data_rows if row[1] == selected_product]
            if not product_data:
                output_text.delete(1.0, tk.END)
                output_text.insert(tk.END, "No data available for selected product")
                return
                
            # Prepare data for analysis
            dates = [datetime.strptime(row[0], "%d/%m/%y") for row in product_data]
            prices = [float(row[2]) for row in product_data]
            
            # Clear previous results
            output_text.delete(1.0, tk.END)
            
            # Header information
            output_text.insert(tk.END, f"Analysis Report for: {selected_product}\n")
            output_text.insert(tk.END, f"Generated: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n")
            
            # Basic statistics (always shown)
            output_text.insert(tk.END, "Basic Statistics:\n")
            output_text.insert(tk.END, f"- Number of entries: {len(prices)}\n")
            output_text.insert(tk.END, f"- Average price: £{statistics.mean(prices):.{user_settings['decimal_places']}f}\n")
            output_text.insert(tk.END, f"- Median price: £{statistics.median(prices):.{user_settings['decimal_places']}f}\n")
            output_text.insert(tk.END, f"- Minimum price: £{min(prices):.{user_settings['decimal_places']}f}\n")
            output_text.insert(tk.END, f"- Maximum price: £{max(prices):.{user_settings['decimal_places']}f}\n\n")
            
            # Initialize analysis modules based on selections
            analysis_modules = []
            if analysis_options['standard_deviation']:
                analysis_modules.append(StandardDeviationAnalysis())
            if analysis_options['five_point_summary']:
                analysis_modules.append(FivePointSummaryAnalysis())
            if analysis_options['confidence_interval']:
                analysis_modules.append(ConfidenceIntervalAnalysis())
            if analysis_options['outlier_detection']:
                analysis_modules.append(OutlierDetectionAnalysis())
            if analysis_options['line_of_best_fit']:
                analysis_modules.append(LineOfBestFitAnalysis())
            
            # Run selected analyses and display results
            for module in analysis_modules:
                if isinstance(module, LineOfBestFitAnalysis):
                    result = module.analyze(prices, user_settings['decimal_places'], dates)
                else:
                    result = module.analyze(prices, user_settings['decimal_places'])
                if result:
                    output_text.insert(tk.END, result)

        # Run analysis button
        run_btn = tk.Button(
            analysis_output_frame,
            text="Run Analysis",
            font=(user_settings['font_family'], 10, "bold"),
            bg="#4CAF50",
            fg="white",
            command=run_analysis
        )
        run_btn.pack(side="bottom", pady=(10, 0))

    # --- Display Tab Functions ---
    def show_display_tab():
        """
        Display data visualization interface.
        
        This tab allows users to:
        - Select products to visualize
        - Choose graph types (up to 3)
        - View generated visualizations
        """
        clear_content()
        display_body = tk.Frame(content_frame, bg=bg_color)
        display_body.pack(fill="both", expand=True, padx=10, pady=10)
        display_body.grid_columnconfigure(0, weight=0, minsize=220)
        display_body.grid_columnconfigure(1, weight=1)

        # Left panel for display options
        left_panel = tk.LabelFrame(display_body, text="Display Options", 
                                font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold", "underline"), 
                                fg=island_fg_color, bg=island_color, padx=10, pady=10, labelanchor="n"
        )
        left_panel.grid(row=0, column=0, sticky="ns", padx=(0, 15))

        # Product selection frame
        select_item_frame = tk.LabelFrame(left_panel, text="Select Item to Display", 
                                        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), 
                                        fg=island_fg_color, bg=island_color)
        select_item_frame.pack(fill="x", pady=(0, 10))

        display_item_var = tk.StringVar(value=state.display_state.get('selected_item', ''))
        
        def update_graphs(*args):
            """Update displayed graphs based on selections."""
            selected_item = display_item_var.get()
            if not selected_item:
                return
            
            # Get data for selected product
            product_data = [row for row in state.data_rows if row[1] == selected_item]
            if not product_data:
                return
            
            # Prepare data
            dates = [datetime.strptime(row[0], "%d/%m/%y") for row in product_data]
            prices = [float(row[2]) for row in product_data]
            
            # Clear existing graphs
            for widget in graph_container.winfo_children():
                widget.destroy()
            
            # Get selected graph types
            graphs_to_show = [g for g in display_graph_options if state.graph_vars[g].get()]
            
            # Show message if no graphs selected
            if not graphs_to_show:
                tk.Label(graph_container, text="No graphs selected", 
                        fg=fg_color, bg=bg_color, font=(user_settings['font_family'], 10)).pack(expand=True)
                return
            
            # Limit to 3 graphs
            graphs_to_show = graphs_to_show[:3]
            
            # Create each selected graph
            for i, graph_type in enumerate(graphs_to_show):
                frame = tk.Frame(graph_container, bg=bg_color)
                frame.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
                
                # Create matplotlib figure
                fig = plt.Figure(figsize=(4, 3), dpi=80, facecolor=bg_color)
                ax = fig.add_subplot(111)
                ax.set_facecolor(island_color)
                
                # Apply theme to plot elements
                for spine in ax.spines.values():
                    spine.set_color(accent_color)
                ax.tick_params(axis='x', colors=island_fg_color)
                ax.tick_params(axis='y', colors=island_fg_color)
                ax.yaxis.label.set_color(island_fg_color)
                ax.xaxis.label.set_color(island_fg_color)
                ax.title.set_color(accent_color)
                
                # Create graph based on selected type
                if graph_type == "Line Graph":
                    ax.plot(dates, prices, 'o-', color=accent_color)
                    ax.set_title(f"{selected_item} Price Trend", pad=10)
                    ax.set_xlabel("Date", color=island_fg_color)
                    ax.set_ylabel("Price (£)", color=island_fg_color)
                    fig.autofmt_xdate()  # Rotate dates for better fit
                
                elif graph_type == "Box Plot":
                    ax.boxplot(prices, patch_artist=True,
                            boxprops=dict(facecolor=accent_color),
                            whiskerprops=dict(color=island_fg_color),
                            capprops=dict(color=island_fg_color),
                            medianprops=dict(color='yellow'))
                    ax.set_title(f"{selected_item} Price Distribution", pad=10)
                    ax.set_ylabel("Price (£)", color=island_fg_color)
                    ax.set_xticks([])  # Remove x-axis labels
                
                elif graph_type == "Histogram":
                    ax.hist(prices, bins=min(10, len(prices)), color='#B384FF', edgecolor=island_fg_color)
                    ax.set_title(f"{selected_item} Price Frequency", pad=10)
                    ax.set_xlabel("Price (£)", color=island_fg_color)
                    ax.set_ylabel("Frequency", color=island_fg_color)
                
                elif graph_type == "Dot Plot":
                    ax.plot(prices, 'o', color='#F463F2', markersize=8)
                    ax.set_title(f"{selected_item} Price Points", pad=10)
                    ax.set_ylabel("Price (£)", color=island_fg_color)
                    ax.set_xlabel("Data Point", color=island_fg_color)
                    ax.set_xticks([])  # Remove x-axis labels
                
                # Embed plot in Tkinter
                canvas = FigureCanvasTkAgg(fig, master=frame)
                canvas.draw()
                canvas.get_tk_widget().pack(fill="both", expand=True)

        # Create product selection radio buttons
        unique_products = sorted({row[1] for row in state.data_rows})
        if unique_products:
            for prod in unique_products:
                rb = tk.Radiobutton(select_item_frame, text=prod, value=prod, variable=display_item_var,
                                    font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"),
                                    bg=island_color, fg=island_fg_color, 
                                    activebackground=island_color, activeforeground=island_fg_color,
                                    highlightthickness=0, anchor="w", selectcolor=island_color,
                                    command=update_graphs)
                rb.pack(anchor="w", pady=1)
        else:
            tk.Label(select_item_frame, text="No products imported.",
                    fg=island_fg_color, bg=island_color, 
                    font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "italic")).pack()

        # Graph selection frame
        graph_select_frame = tk.LabelFrame(left_panel, text="Graphs to Display (Max 3)", 
                                        font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), 
                                        fg=island_fg_color, bg=island_color)
        graph_select_frame.pack(fill="x")

        display_graph_options = ["Line Graph", "Box Plot", "Histogram", "Dot Plot"]
        
        def toggle_graph_selection(name):
            """Toggle graph selection with max 3 limit."""
            selected_graphs = [g for g in display_graph_options if state.graph_vars[g].get()]
            if state.graph_vars[name].get() and len(selected_graphs) > 3:
                state.graph_vars[name].set(False)
                graph_error_label.config(text="Only up to 3 graphs can be displayed.")
            else:
                graph_error_label.config(text="")
            update_graphs()

        # Create graph selection checkboxes
        for graph in display_graph_options:
            if graph not in state.graph_vars:
                state.graph_vars[graph] = tk.BooleanVar(value=graph in state.display_state.get('selected_graphs', []))
            var = state.graph_vars[graph]
            cb = tk.Checkbutton(
                graph_select_frame, text=graph, variable=var,
                font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), bg=island_color, fg=island_fg_color,
                activebackground=island_color, activeforeground=island_fg_color,
                highlightthickness=0, anchor="w", selectcolor=island_color,
                command=lambda g=graph: toggle_graph_selection(g)
            )
            cb.pack(anchor="w", pady=1)

        # Graph error label
        graph_error_label = tk.Label(left_panel, text="", fg="red", bg=island_color, 
                                   font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"))
        graph_error_label.pack(anchor="w", pady=(5, 0))

        # Graph display container
        graph_container = tk.Frame(display_body, bg=bg_color)
        graph_container.grid(row=0, column=1, sticky="nsew", padx=(15, 0))
        graph_container.grid_columnconfigure((0, 1, 2), weight=1)
        graph_container.grid_rowconfigure(0, weight=1)

        # Initial state message
        if not state.display_state.get('selected_item') or not state.display_state.get('selected_graphs'):
            tk.Label(graph_container, text="Select a product and graph types to display", 
                    fg=fg_color, bg=bg_color, font=(user_settings['font_family'], 10)).pack(expand=True)
        else:
            update_graphs()

        # Track selected item changes
        display_item_var.trace_add('write', lambda *args: state.display_state.update({'selected_item': display_item_var.get()}))
        
        def update_graph_selections():
            """Update selected graphs in state."""
            state.display_state['selected_graphs'] = [g for g in display_graph_options if state.graph_vars[g].get()]
        
        # Track graph selection changes
        for graph in display_graph_options:
            state.graph_vars[graph].trace_add('write', lambda *args: update_graph_selections())

    # --- Summarize Tab Functions ---
    def show_summarize_tab():
        """
        Display data summary and notes interface.
        
        This tab allows users to:
        - View comprehensive data summary
        - Copy summary to clipboard
        - Save summary as text file
        - Add and view notes
        """
        clear_content()
        summarize_body = tk.Frame(content_frame, bg=bg_color)
        summarize_body.pack(fill="both", expand=True, padx=10, pady=10)
        
        summarize_container = tk.Frame(summarize_body, bg=bg_color)
        summarize_container.pack(fill="both", expand=True)
        summarize_container.grid_columnconfigure(0, weight=1)
        summarize_container.grid_columnconfigure(1, weight=1)
        summarize_container.grid_rowconfigure(0, weight=1)

        # Left panel for data summary
        left_panel = tk.LabelFrame(summarize_container, text="Data Summary", 
                                 font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold", "underline"), 
                                 fg=island_fg_color, bg=island_color, padx=10, pady=10, labelanchor="n"
        )
        left_panel.grid(row=0, column=0, sticky="nsew", pady=(0, 10))

        # Summary text area
        summary_text = tk.Text(left_panel, wrap=tk.WORD, bg=bg_color, fg=fg_color, 
                             font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])),
                             height=15, padx=5, pady=5)
        summary_text.pack(fill="both", expand=True)

        # Action buttons frame
        action_frame = tk.Frame(left_panel, bg=island_color)
        action_frame.pack(fill="x", pady=(10, 0))

        def copy_summary():
            """Copy summary to clipboard."""
            summary = summary_text.get("1.0", tk.END)
            main.clipboard_clear()
            main.clipboard_append(summary)
            messagebox.showinfo("Copied", "Summary copied to clipboard")

        # Copy button
        copy_btn = icon_button(action_frame, "Copy Summary", os.path.join(BASE_DIR, "Icons", "copy_icon.png"), 
                             bg="#3D62FF", fg="white", width=140, command=copy_summary)
        copy_btn.pack(side="left", padx=5)

        def save_summary_txt():
            """Save summary as text file."""
            filepath = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title="Save Summary As"
            )
            if filepath:
                with open(filepath, 'w') as f:
                    f.write(summary_text.get("1.0", tk.END))
                messagebox.showinfo("Saved", "Summary saved successfully")

        # Save as text button
        save_txt_btn = icon_button(action_frame, "Save as .txt", os.path.join(BASE_DIR, "Icons", "save_icon.png"), 
                                 bg="#4CAF50", fg="white", width=140, command=save_summary_txt)
        save_txt_btn.pack(side="left", padx=5)

        def save_summary_pdf():
            """Placeholder for PDF export functionality."""
            messagebox.showinfo("Info", "PDF export functionality would be implemented here")

        # Save as PDF button
        save_pdf_btn = icon_button(action_frame, "Save as .pdf", os.path.join(BASE_DIR, "Icons", "pdf_icon.png"), 
                                 bg="#992A2A", fg="white", width=140, command=save_summary_pdf)
        save_pdf_btn.pack(side="left", padx=5)

        # Error label (unused in current implementation)
        error_label = tk.Label(left_panel, text="", fg="red", bg=island_color, 
                             font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"))
        error_label.pack(anchor="w", pady=(0, 5))

        # Right panel for notes
        right_panel = tk.LabelFrame(summarize_container, text="Notes/Comments", 
                                  font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold", "underline"), 
                                  fg=island_fg_color, bg=island_color, padx=10, pady=10, labelanchor="n"
        )
        right_panel.grid(row=0, column=1, sticky="nsew")

        # Notes text area
        notes_text = tk.Text(right_panel, wrap=tk.WORD, bg=bg_color, fg=fg_color, 
                           font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])),
                           height=15, padx=5, pady=5)
        notes_text.pack(fill="both", expand=True)

        def add_note():
            """Add timestamped note to summary."""
            note = simpledialog.askstring("Add Note", "Enter your note:")
            if note:
                timestamp = datetime.now().strftime("%d/%m/%Y %H:%M")
                notes_text.insert(tk.END, f"{timestamp}: {note}\n")
                state.notes.append(f"{timestamp}: {note}")

        # Add note button
        add_note_btn = icon_button(right_panel, "Add Note", os.path.join(BASE_DIR, "Icons", "add_icon.png"), 
                                 bg="#B384FF", fg="white", width=120, command=add_note)
        add_note_btn.pack(pady=(10, 0))

        # Generate summary content if data exists
        if state.data_rows:
            unique_products = sorted({row[1] for row in state.data_rows})
            summary_text.insert(tk.END, "SUMMARY REPORT\n\n")
            summary_text.insert(tk.END, f"Generated: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n")
            
            # Product-level summaries
            for product in unique_products:
                product_data = [float(row[2]) for row in state.data_rows if row[1] == product]
                if not product_data:
                    continue
                    
                # Basic statistics
                avg_price = sum(product_data) / len(product_data)
                median_price = sorted(product_data)[len(product_data) // 2]
                
                summary_text.insert(tk.END, f"\nProduct: {product}\n")
                summary_text.insert(tk.END, f"- Entries: {len(product_data)}\n")
                summary_text.insert(tk.END, f"- Avg Price: £{avg_price:.{user_settings['decimal_places']}f}\n")
                summary_text.insert(tk.END, f"- Median Price: £{median_price:.{user_settings['decimal_places']}f}\n")
                
                # Additional statistics for larger datasets
                if len(product_data) > 1:
                    mean = sum(product_data) / len(product_data)
                    variance = sum((x - mean) ** 2 for x in product_data) / len(product_data)
                    std_dev = variance ** 0.5
                    summary_text.insert(tk.END, f"- Std Deviation: £{std_dev:.{user_settings['decimal_places']}f}\n")
                    
                    # Trend analysis
                    first_price = product_data[0]
                    last_price = product_data[-1]
                    trend = "increased" if last_price > first_price else "decreased" if last_price < first_price else "remained stable"
                    summary_text.insert(tk.END, f"- Trend: Prices have {trend} from £{first_price:.{user_settings['decimal_places']}f} to £{last_price:.{user_settings['decimal_places']}f}\n")
        else:
            summary_text.insert(tk.END, "No data available for summary.\nPlease import data first.")

    # --- Export Tab Functions ---
    def show_export_tab():
        """
        Display data export interface.
        
        This tab allows users to:
        - Select export formats (text, images, data, project)
        - Configure export options
        - Choose export directory
        - Perform exports
        """
        clear_content()
        export_body = tk.Frame(content_frame, bg=bg_color)
        export_body.pack(fill="both", expand=True, padx=10, pady=10)
        
        export_container = tk.Frame(export_body, bg=bg_color)
        export_container.pack(fill="both", expand=True)
        export_container.grid_columnconfigure(0, weight=1)
        export_container.grid_rowconfigure(0, weight=1)

        # Export methods selection
        methods_frame = tk.LabelFrame(export_container, text="Choose Export Methods", 
                                    font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold", "underline"), 
                                    fg=island_fg_color, bg=island_color, padx=10, pady=10, labelanchor="n"
        )
        methods_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 10))

        # Export format variables
        export_vars = {
            'summary_txt': tk.BooleanVar(value=True),
            'graphs_png': tk.BooleanVar(value=True),
            'project_xml': tk.BooleanVar(value=False),
            'data_csv': tk.BooleanVar(value=True)
        }

        export_options = [
            ("Summary (.txt)", "summary_txt"),
            ("Graphs (.png)", "graphs_png"),
            ("Full Project (.xml)", "project_xml"),
            ("Data Table (.csv)", "data_csv")
        ]

        # Create export option checkboxes
        for text, key in export_options:
            cb = tk.Checkbutton(
                methods_frame, text=text, variable=export_vars[key],
                font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), bg=island_color, fg=island_fg_color,
                activebackground=island_color, activeforeground=island_fg_color,
                highlightthickness=0, anchor="w", selectcolor=island_color
            )
            cb.pack(anchor="w", pady=2)

        # Optional settings
        settings_frame = tk.LabelFrame(export_container, text="Optional Settings", 
                                     font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold", "underline"), 
                                     fg=island_fg_color, bg=island_color, padx=10, pady=10, labelanchor="n"
        )
        settings_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))

        settings_vars = {
            'include_timestamp': tk.BooleanVar(value=True),
            'include_notes': tk.BooleanVar(value=False),
            'compress_zip': tk.BooleanVar(value=True)
        }

        optional_settings = [
            ("Include Timestamps in filename", "include_timestamp"),
            ("Include User Notes in Export", "include_notes"),
            ("Compress Export as a ZIP file", "compress_zip")
        ]

        # Create settings checkboxes
        for text, key in optional_settings:
            cb = tk.Checkbutton(
                settings_frame, text=text, variable=settings_vars[key],
                font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), bg=island_color, fg=island_fg_color,
                activebackground=island_color, activeforeground=island_fg_color,
                highlightthickness=0, anchor="w", selectcolor=island_color
            )
            cb.pack(anchor="w", pady=2)

        # Export finalization
        finalize_frame = tk.LabelFrame(export_container, text="Export Finalization", 
                                     font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold", "underline"), 
                                     fg=island_fg_color, bg=island_color, padx=10, pady=10, labelanchor="n"
        )
        finalize_frame.grid(row=2, column=0, sticky="nsew")

        # Folder name entry
        tk.Label(finalize_frame, text="Export Folder name:", 
                font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), fg=island_fg_color, bg=island_color).pack(anchor="w")
        folder_name_entry = tk.Entry(finalize_frame, font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])), bg=bg_color, fg=fg_color)
        folder_name_entry.pack(fill="x", pady=(0, 10))

        # Directory selection
        tk.Label(finalize_frame, text="Export Folder Directory:", 
                font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), fg=island_fg_color, bg=island_color).pack(anchor="w")
        
        dir_frame = tk.Frame(finalize_frame, bg=island_color)
        dir_frame.pack(fill="x", pady=(0, 10))
        
        dir_entry = tk.Entry(dir_frame, font=(user_settings['font_family'], int(9 * user_settings['font_multiplier'])), bg=bg_color, fg=fg_color)
        dir_entry.pack(side="left", fill="x", expand=True)
        
        def browse_directory():
            """Browse for export directory."""
            directory = filedialog.askdirectory()
            if directory:
                dir_entry.delete(0, tk.END)
                dir_entry.insert(0, directory)

        # Browse button
        browse_btn = tk.Button(
            dir_frame, 
            text="Browse", 
            font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"),
            bg="#3D62FF", 
            fg="white", 
            command=browse_directory
        )
        browse_btn.pack(side="right", padx=(5, 0))

        # Error label
        error_label = tk.Label(finalize_frame, text="", fg="red", bg=island_color, 
                             font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"))
        error_label.pack(anchor="w", pady=(0, 10))

        def perform_export():
            """Perform export operation with all selected options."""
            # Get user inputs
            folder_name = folder_name_entry.get().strip()
            directory = dir_entry.get().strip()
            
            # Validate inputs
            if not folder_name:
                error_label.config(text="Please enter a folder name")
                return
            if not directory:
                error_label.config(text="Please select a directory")
                return
            
            error_label.config(text="")
            
            # Create export folder name with optional timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S") if settings_vars['include_timestamp'].get() else ""
            export_folder = os.path.join(directory, f"{folder_name}_{timestamp}" if timestamp else folder_name)
            
            try:
                # Create export directory
                os.makedirs(export_folder, exist_ok=True)
            except Exception as e:
                error_label.config(text=f"Error creating folder: {str(e)}")
                return
            
            # Export summary text
            if export_vars['summary_txt'].get():
                try:
                    summary_content = generate_summary_content(state)
                    with open(os.path.join(export_folder, "summary.txt"), 'w') as f:
                        f.write(summary_content)
                except Exception as e:
                    error_label.config(text=f"Error saving summary: {str(e)}")
                    return
            
            # Export CSV data
            if export_vars['data_csv'].get():
                try:
                    with open(os.path.join(export_folder, "data.csv"), 'w', newline='') as f:
                        writer = csv.writer(f)
                        writer.writerow(["Date", "Product", "Price"])
                        for row in state.data_rows:
                            writer.writerow(row)
                except Exception as e:
                    error_label.config(text=f"Error saving CSV: {str(e)}")
                    return
            
            # Export graphs
            if export_vars['graphs_png'].get() and state.display_state.get('selected_item'):
                try:
                    selected_item = state.display_state['selected_item']
                    product_data = [row for row in state.data_rows if row[1] == selected_item]
                    if product_data:
                        dates = [datetime.strptime(row[0], "%d/%m/%y") for row in product_data]
                        prices = [float(row[2]) for row in product_data]
                        
                        # Get selected graph types
                        graphs_to_export = [g for g in state.display_state['selected_graphs'] if g in ["Line Graph", "Box Plot", "Histogram", "Dot Plot"]]
                        
                        for graph_type in graphs_to_export:
                            fig = plt.Figure(figsize=(8, 6), dpi=100, facecolor=bg_color)
                            ax = fig.add_subplot(111)
                            ax.set_facecolor(island_color)
                            
                            # Apply theme to plot
                            for spine in ax.spines.values():
                                spine.set_color(accent_color)
                            ax.tick_params(axis='x', colors=island_fg_color)
                            ax.tick_params(axis='y', colors=island_fg_color)
                            ax.yaxis.label.set_color(island_fg_color)
                            ax.xaxis.label.set_color(island_fg_color)
                            ax.title.set_color(accent_color)
                            
                            # Create graph based on type
                            if graph_type == "Line Graph":
                                ax.plot(dates, prices, 'o-', color=accent_color)
                                ax.set_title(f"{selected_item} Price Trend", pad=10)
                                ax.set_xlabel("Date", color=island_fg_color)
                                ax.set_ylabel("Price (£)", color=island_fg_color)
                                fig.autofmt_xdate()
                            
                            elif graph_type == "Box Plot":
                                ax.boxplot(prices, patch_artist=True,
                                        boxprops=dict(facecolor=accent_color),
                                        whiskerprops=dict(color=island_fg_color),
                                        capprops=dict(color=island_fg_color),
                                        medianprops=dict(color='yellow'))
                                ax.set_title(f"{selected_item} Price Distribution", pad=10)
                                ax.set_ylabel("Price (£)", color=island_fg_color)
                                ax.set_xticks([])
                            
                            elif graph_type == "Histogram":
                                ax.hist(prices, bins=min(10, len(prices)), color='#B384FF', edgecolor=island_fg_color)
                                ax.set_title(f"{selected_item} Price Frequency", pad=10)
                                ax.set_xlabel("Price (£)", color=island_fg_color)
                                ax.set_ylabel("Frequency", color=island_fg_color)
                            
                            elif graph_type == "Dot Plot":
                                ax.plot(prices, 'o', color='#F463F2', markersize=8)
                                ax.set_title(f"{selected_item} Price Points", pad=10)
                                ax.set_ylabel("Price (£)", color=island_fg_color)
                                ax.set_xlabel("Data Point", color=island_fg_color)
                                ax.set_xticks([])
                            
                            # Save graph to file
                            fig.savefig(os.path.join(export_folder, f"{selected_item}_{graph_type.lower().replace(' ', '_')}.png"), 
                                       facecolor=fig.get_facecolor(), bbox_inches='tight')
                            plt.close(fig)
                except Exception as e:
                    error_label.config(text=f"Error saving graphs: {str(e)}")
                    return
            
            # Export project data
            if export_vars['project_xml'].get():
                try:
                    project_data = {
                        'data': state.data_rows,
                        'analysis_state': state.analyze_state,
                        'display_state': state.display_state,
                        'notes': state.notes
                    }
                    with open(os.path.join(export_folder, "project.xml"), 'w') as f:
                        json.dump(project_data, f, indent=4)
                except Exception as e:
                    error_label.config(text=f"Error saving project: {str(e)}")
                    return
            
            # Compress to ZIP if requested
            if settings_vars['compress_zip'].get():
                try:
                    zip_path = os.path.join(directory, f"{folder_name}_{timestamp}.zip" if timestamp else f"{folder_name}.zip")
                    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                        for root, dirs, files in os.walk(export_folder):
                            for file in files:
                                file_path = os.path.join(root, file)
                                arcname = os.path.relpath(file_path, export_folder)
                                zipf.write(file_path, arcname)
                    
                    # Remove original folder after compression
                    shutil.rmtree(export_folder)
                    export_folder = zip_path
                except Exception as e:
                    error_label.config(text=f"Error creating ZIP: {str(e)}")
                    return
            
            # Success message
            messagebox.showinfo("Export Complete", f"Files successfully exported to:\n{export_folder}")

        def generate_summary_content(state):
            """Generate summary content for export."""
            output = StringIO()
            
            output.write("TRENDMARK SOLUTIONS - DATA ANALYSIS REPORT\n")
            output.write(f"Generated: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n")
            
            if state.data_rows:
                unique_products = sorted({row[1] for row in state.data_rows})
                output.write("PRODUCT SUMMARY\n")
                output.write("="*50 + "\n\n")
                
                for product in unique_products:
                    product_data = [float(row[2]) for row in state.data_rows if row[1] == product]
                    if not product_data:
                        continue
                        
                    # Basic statistics
                    avg_price = sum(product_data) / len(product_data)
                    median_price = sorted(product_data)[len(product_data) // 2]
                    
                    output.write(f"Product: {product}\n")
                    output.write(f"- Entries: {len(product_data)}\n")
                    output.write(f"- Avg Price: £{avg_price:.{user_settings['decimal_places']}f}\n")
                    output.write(f"- Median Price: £{median_price:.{user_settings['decimal_places']}f}\n")
                    
                    # Advanced statistics for larger datasets
                    if len(product_data) > 1:
                        mean = sum(product_data) / len(product_data)
                        variance = sum((x - mean) ** 2 for x in product_data) / len(product_data)
                        std_dev = variance ** 0.5
                        output.write(f"- Std Deviation: £{std_dev:.{user_settings['decimal_places']}f}\n")
                        
                        # Trend analysis
                        first_price = product_data[0]
                        last_price = product_data[-1]
                        trend = "increased" if last_price > first_price else "decreased" if last_price < first_price else "remained stable"
                        output.write(f"- Trend: Prices have {trend} from £{first_price:.{user_settings['decimal_places']}f} to £{last_price:.{user_settings['decimal_places']}f}\n")
                    
                    output.write("\n")
            else:
                output.write("No data available for summary.\n")
            
            # Include notes if requested
            if state.notes and settings_vars['include_notes'].get():
                output.write("\nUSER NOTES\n")
                output.write("="*50 + "\n")
                for note in state.notes:
                    output.write(f"{note}\n")
            
            return output.getvalue()

        # Export button
        export_btn = icon_button(
            finalize_frame, 
            "Export", 
            os.path.join(BASE_DIR, "Icons", "export_icon.png"), 
            bg="#6ECB64", 
            fg="black", 
            width=120, 
            command=perform_export
        )
        export_btn.pack(pady=(10, 0))

    # --- Toolbar Setup ---
    toolbar_buttons = [
        ("Import", "#00D9FF", os.path.join(BASE_DIR, "Icons", "import_icon.png"), show_import_tab),
        ("Analyze", "#3D62FF", os.path.join(BASE_DIR, "Icons", "analyze_icon.png"), show_analyze_tab),
        ("Display", "#4EC2FF", os.path.join(BASE_DIR, "Icons", "display_icon.png"), show_display_tab),
        ("Summarize", "#B384FF", os.path.join(BASE_DIR, "Icons", "summarize_icon.png"), show_summarize_tab),
        ("Export", "#F463F2", os.path.join(BASE_DIR, "Icons", "export_icon.png"), show_export_tab)
    ]
    
    # Create toolbar buttons
    for text, color, icon, cmd in toolbar_buttons:
        btn = icon_button(toolbar, text, icon, width=110, bg=color, fg="black", command=cmd)
        btn.pack(side="left", padx=3)

    # --- Footer ---
    footer_island = tk.LabelFrame(main, bg=island_color, bd=0)
    footer_island.pack(side="bottom", fill="x", padx=10, pady=(0, 10))
    footer_group = tk.Frame(footer_island, bg=island_color)
    footer_group.pack(fill="x")
    
    # Days remaining indicator
    tk.Label(footer_group, text="17 Days Remaining", 
            font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"), 
            fg=island_fg_color, bg=island_color, relief="solid", bd=1, padx=5, pady=2).pack(side="left", padx=10)
    
    # Footer buttons
    footer_btns = [
        ("Help", "#1B773C", os.path.join(BASE_DIR, "Icons", "help_icon.png"), "white", 
         lambda: messagebox.showinfo("Help", "TrendMark Help Documentation")),
        ("Settings", "#B23AC7", os.path.join(BASE_DIR, "Icons", "settings_icon.png"), "white", 
         lambda: open_settings_window(main, state))
    ]
    
    # Create footer buttons
    for text, bg, icon, fg, cmd in footer_btns:
        btn_frame = tk.Frame(footer_group, bg=bg, bd=0, highlightthickness=0)
        btn_frame.pack(side="right", padx=5)
        try:
            # Load icon
            img = Image.open(icon).resize((16, 16), Image.Resampling.LANCZOS)
            img_tk = ImageTk.PhotoImage(img)
        except Exception as e:
            img_tk = None
        
        # Create button
        btn = tk.Button(
            btn_frame,
            text=text,
            font=(user_settings['font_family'], int(9 * user_settings['font_multiplier']), "bold"),
            bg=bg,
            fg=fg,
            image=img_tk,
            compound="left",
            width=90,
            relief="flat",
            command=cmd,
            highlightthickness=0,
            bd=0
        )
        if img_tk:
            btn.image = img_tk
        btn.pack()

    # Start with Import tab
    show_import_tab()
    
    # Start main loop
    main.mainloop()

# --- Login GUI ---
login_root = tk.Tk()
login_root.title("TrendMark Solutions Login")
login_root.resizable(False, False)
login_root.geometry("1400x480")
login_root.configure(bg="#2B2C3F")

try:
    # Load and display header image
    header_img = Image.open(HEADER_IMAGE).resize((1400, 50), Image.Resampling.LANCZOS)
    header_img_tk = ImageTk.PhotoImage(header_img)
    header_canvas = tk.Canvas(login_root, width=1400, height=50, highlightthickness=0, bd=0)
    header_canvas.pack()
    header_canvas.create_image(0, 0, anchor="nw", image=header_img_tk)
    header_canvas.create_text(360, 25, text="TrendMark Solutions Login", fill="#C5C8FF", font=("Segoe UI", 20, "bold"))
    header_canvas.image = header_img_tk
except Exception as e:
    # Fallback if image loading fails
    print("Error loading login header image:", e)
    header_canvas = tk.Canvas(login_root, width=720, height=50, highlightthickness=0, bd=0, bg="#2B2C3F")
    header_canvas.pack()
    header_canvas.create_text(360, 25, text="TrendMark Solutions Login", fill="#C5C8FF", font=("Segoe UI", 20, "bold"))

# Login form container
form_frame = tk.Frame(login_root, bg="#2B2C3F")
form_frame.pack(pady=30)

try:
    # Load icons for form
    user_icon = ImageTk.PhotoImage(Image.open(os.path.join(BASE_DIR, "Icons", "user_icon.png")).resize((20, 20), Image.Resampling.LANCZOS))
    pass_icon = ImageTk.PhotoImage(Image.open(os.path.join(BASE_DIR, "Icons", "lock_icon.png")).resize((20, 20), Image.Resampling.LANCZOS))
except Exception as e:
    print("Error loading icons:", e)
    user_icon = None
    pass_icon = None

def clear_placeholder(e, entry, placeholder):
    """Clear placeholder text on focus."""
    if entry.get() == placeholder:
        entry.delete(0, tk.END)
        entry.config(fg="white", show="*" if entry == password_entry else "")

def restore_placeholder(e, entry, placeholder):
    """Restore placeholder text if empty."""
    if entry.get() == "":
        entry.insert(0, placeholder)
        entry.config(fg="#888888", show="")

# Username field
username_row = tk.Frame(form_frame, bg="#2B2C3F")
username_row.pack(pady=(5, 10))
if user_icon:
    tk.Label(username_row, image=user_icon, bg="#2B2C3F").pack(side="left", padx=5)
username_entry = tk.Entry(username_row, width=30, font=("Segoe UI", 10), relief="flat", 
                         highlightthickness=0, bg="#2B2C3F", fg="#888888", insertbackground="white")
username_entry.insert(0, "Type your Username")
username_entry.pack(side="left")
username_entry.bind("<FocusIn>", lambda e: clear_placeholder(e, username_entry, "Type your Username"))
username_entry.bind("<FocusOut>", lambda e: restore_placeholder(e, username_entry, "Type your Username"))
tk.Frame(form_frame, bg="white", height=1, width=280).pack(pady=(0, 10))

# Password field
password_row = tk.Frame(form_frame, bg="#2B2C3F")
password_row.pack(pady=(5, 10))
if pass_icon:
    tk.Label(password_row, image=pass_icon, bg="#2B2C3F").pack(side="left", padx=5)
password_entry = tk.Entry(password_row, width=30, font=("Segoe UI", 10), relief="flat", 
                         highlightthickness=0, bg="#2B2C3F", fg="#888888", insertbackground="white")
password_entry.insert(0, "Type your Password")
password_entry.pack(side="left")
password_entry.bind("<FocusIn>", lambda e: clear_placeholder(e, password_entry, "Type your Password"))
password_entry.bind("<FocusOut>", lambda e: restore_placeholder(e, password_entry, "Type your Password"))
tk.Frame(form_frame, bg="white", height=1, width=280).pack(pady=(0, 5))

# Forgot password link
forgot = tk.Label(form_frame, text="Forgot Password?", font=("Segoe UI", 9, "bold"), 
                 fg="#4DA6FF", bg="#2B2C3F", cursor="hand2")
forgot.pack(pady=(5, 20))

def attempt_login():
    """Attempt user login with credentials validation."""
    u = username_entry.get().strip()
    p = password_entry.get().strip()
    if authenticate_user(u, p):
        open_main_page(login_root, u)
    else:
        messagebox.showerror("Login Failed", "Invalid username or password")

# Login button
tk.Button(login_root, text="Login", font=("Segoe UI", 12, "bold"), bg="#6ECB64", fg="black", 
         width=20, height=2, relief="flat", command=attempt_login).pack()

# Footer
footer = tk.Frame(login_root, bg="#1B1C1E", height=60)
footer.pack(side="bottom", fill="x", pady=(20, 0))

def make_footer_button(parent, text, fg, bg, icon_path):
    """Create styled footer button with icon."""
    frame = tk.Frame(parent, bg=bg, padx=6, pady=4)
    try:
        # Load icon
        img = Image.open(icon_path).resize((16, 16), Image.Resampling.LANCZOS)
        img_tk = ImageTk.PhotoImage(img)
    except:
        img_tk = None
    icon = tk.Label(frame, image=img_tk, bg=bg)
    if img_tk:
        icon.image = img_tk
        icon.pack(side="left", padx=(2, 3))
    label = tk.Label(frame, text=text, font=("Segoe UI", 9, "bold"), bg=bg, fg=fg)
    label.pack(side="left", padx=(0, 4))
    return frame

# Footer buttons
tos = make_footer_button(footer, "Terms of Service", "#00BFFF", "#0D223D", os.path.join(BASE_DIR, "Icons", "tos_icon.png"))
faq = make_footer_button(footer, "FAQs", "#D0AFFF", "#3D1C4F", os.path.join(BASE_DIR, "Icons", "faq_icon.png"))
help_btn = make_footer_button(footer, "Help", "#7AE582", "#173F2A", os.path.join(BASE_DIR, "Icons", "help_icon.png"))

tos.pack(side="left", padx=5)
faq.pack(side="left", padx=5)
help_btn.pack(side="left", padx=5)

# Start login loop
login_root.mainloop()