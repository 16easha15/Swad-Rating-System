import customtkinter as ctk
from tkinter.messagebox import showinfo, showerror, showwarning
from pymongo import MongoClient

# =======================================================================
# 1. PREMIUM THEME CONFIGURATION (Light / Dark Adaptive Palette)
# =======================================================================
ctk.set_appearance_mode("light")

# Sophisticated Hotel & Bistro Color Matrix
COLOR_BG            = ("#FDFBF7", "#0F0E0C")  # Soft Fine Ivory vs Deep Charcoal Black Velvet
COLOR_CARD          = ("#FFFFFF", "#1C1A17")  # Pure Alabaster vs Warm Dark Earth Card Base
COLOR_TEXT_PRIMARY  = ("#2B2621", "#F9F6F0")  # Espresso Dark Text vs Delicate Creamy White
COLOR_TEXT_MUTED    = ("#7A7065", "#A69C90")  # Muted Taupe Grey vs Warm Silver Almond

# Vibrant Branding Accents
COLOR_ACCENT        = ("#D97706", "#F59E0B")  # Deep Royal Saffron Gold Marigold Accent
COLOR_HOVER         = ("#B45309", "#D97706")  
COLOR_SUCCESS       = ("#15803D", "#10B981")  # Rich Emerald Mint Leaf
COLOR_SUCCESS_HOVER = ("#166534", "#059669")  
COLOR_SECONDARY     = ("#F3F4F6", "#2A2723")  # Clean Mist Ash vs Warm Slate-Clay Buttons
COLOR_SECONDARY_HOV = ("#E5E7EB", "#36322D")  
COLOR_BORDER        = ("#DCD6CD", "#3A352E")# Tailored Subtle Framing Borders

# High-End Modern Typography Scale
FONT_DISPLAY        = ("Segoe UI", 34, "bold")
FONT_SUBHEADING     = ("Segoe UI", 18, "normal")
FONT_FIELD_LABEL    = ("Segoe UI", 16, "bold")
FONT_BODY           = ("Segoe UI", 17)
FONT_INTERACTIVE    = ("Segoe UI", 17, "bold")


# ==============================================================================
# 2. CORE SYSTEM CONTROLLER
# ==============================================================================
def toggle_theme():
    """Switches application visuals seamlessly between custom light and dark modes."""
    if theme_switch.get() == 1:
        ctk.set_appearance_mode("dark")
    else:
        ctk.set_appearance_mode("light")


def show_frame(frame_to_show):
    """Handles view transition parameters smoothly without clipping screen heights."""
    post_frame.pack_forget()
    show_frame_layout.pack_forget()
    menu_frame.pack_forget()
    frame_to_show.pack(fill="both", expand=True, padx=50, pady=(10, 50))


def open_show_reviews():
    """Navigates to the review scene and polls database records."""
    show_frame(show_frame_layout)
    review()


def save():
    """Validates inputs and saves guest records securely into MongoDB with overflow guard logic."""
    con = None
    try:
        con = MongoClient("localhost", 27017)
        db = con["jc18june26"]
        coll = db["reviews"]
        
        name = pw_ent_name.get().strip()
        rating = pw_cmb_rating.get()
        review_text = pw_st_review.get("1.0", "end-1c").strip()
        
        # 1. Presence Validation (Ensures fields are filled)
        if not name or not review_text:
            showwarning("Incomplete Form", "Please provide both the dish name and your review notes.")
            return

        # 2. Length Validation / Overflow Guard (Prevents layout-breaking entries)
        if len(name) > 60:
            showwarning("Input Too Long", "The dish designation name must be under 60 characters.")
            return
            
        if len(review_text) > 1000:
            showwarning("Input Too Long", "Your detailed review summary must be under 1000 characters.")
            return

        # 3. ComboBox White-list Validation
        valid_ratings = ["⭐⭐⭐⭐⭐ 5 (Excellent)", "⭐⭐⭐⭐ 4 (Good)", "⭐⭐⭐ 3 (Average)", "⭐⭐ 2 (Fair)", "⭐ 1 (Poor)"]
        if rating not in valid_ratings:
            showwarning("Invalid Selection", "Please select a valid rating score from the provided dropdown menu options.")
            return

        # Secure Document Construction
        doc = {
            "name": name, 
            "rating": rating,
            "review": review_text
        }
        coll.insert_one(doc)
        
        showinfo("Dhanyavad! 🙏", "Thank you for your valuable feedback!\n\nWe look forward to serving you again soon!")
        
        # Reset inputs seamlessly
        pw_ent_name.delete(0, 'end')
        pw_cmb_rating.set("⭐⭐⭐⭐⭐ 5 (Excellent)")
        pw_st_review.delete("1.0", 'end')
        pw_ent_name.focus()
        
    except Exception as e:
        showerror("Database Error", f"Failed to log your entry: {str(e)}")
    finally:
        if con is not None:
            con.close()


def review():
    """Fetches custom documents from MongoDB collection and renders them cleanly."""
    con = None
    try:
        con = MongoClient("localhost", 27017)
        db = con["jc18june26"]
        coll = db["reviews"]
        data = coll.find()
        
        sw_st_data.delete("1.0", 'end')
        
        info = ""
        for index, d in enumerate(data, start=1):
            name = d.get("name", "Unknown Dish").strip().upper()
            rating = d.get("rating", "⭐⭐⭐⭐⭐").split(" ")[0]
            review_text = d.get("review", "No text provided.").strip()
            
            info += f" [{index}]  DISH: {name}\n"
            info += f" RATING: {rating}\n"
            info += f" 💬  \"{review_text}\"\n"
            info += " ⎯" * 40 + "\n\n"
            
        if not info:
            info = "\n\n No customer reviews found yet. Be the first to share your culinary experience!"
            
        sw_st_data.insert("1.0", info)
    except Exception as e:
        showerror("Database Error", f"Fetch Pipeline Failed: {str(e)}")
    finally:
        if con is not None:
            con.close()     


# ==============================================================================
# 3. INTERFACE INITIALIZATION & WINDOW CONFIGURATION
# ==============================================================================
root = ctk.CTk()
root.title("Swad Rating System")
root.geometry("900x780+250+40")
root.minsize(800, 750)
root.configure(fg_color=COLOR_BG)

# Sticky Global Sub-Navigation Top Bar (Theme Engine Controller)
top_bar = ctk.CTkFrame(root, fg_color="transparent")
top_bar.pack(fill="x", padx=50, pady=(20, 10))

theme_switch = ctk.CTkSwitch(
    top_bar, text="Dark Mode View", font=FONT_BODY,
    command=toggle_theme, progress_color=COLOR_ACCENT[0],
    text_color=COLOR_TEXT_PRIMARY
)
theme_switch.pack(side="right")


# ------------------------------------------------------------------------------
# SCENE 1: MAIN MENU DASHBOARD
# ------------------------------------------------------------------------------
menu_frame = ctk.CTkFrame(root, corner_radius=20, fg_color=COLOR_CARD, border_color=COLOR_BORDER, border_width=2)
menu_frame.pack(fill="both", expand=True, padx=50, pady=(10, 50))
lbl_spacer = ctk.CTkLabel(menu_frame, text="")
lbl_spacer.pack(expand=True)

lbl_main_title = ctk.CTkLabel(
    menu_frame, text="Swad Rating System", 
    font=FONT_DISPLAY, text_color=COLOR_ACCENT
)
lbl_main_title.pack(pady=(0, 10))

lbl_sub_title = ctk.CTkLabel(
    menu_frame, text="Manage guest experiences, culinary dish feedback, and restaurant scores.", 
    font=FONT_SUBHEADING, text_color=COLOR_TEXT_MUTED
)
lbl_sub_title.pack(pady=(0, 40))

# Custom larger font specifically to make the icons pop out cleanly
FONT_DASHBOARD_BUTTON = ("Segoe UI", 17, "bold")

btn_go_post = ctk.CTkButton(
    menu_frame, text="📝   Log Dish Feedback", font=FONT_DASHBOARD_BUTTON, 
    fg_color=COLOR_ACCENT, hover_color=COLOR_HOVER,
    text_color="#FFFFFF", height=64, width=340, corner_radius=12, 
    command=lambda: show_frame(post_frame)
)
btn_go_post.pack(pady=12)

btn_go_show = ctk.CTkButton(
    menu_frame, text="👀   View Review Feed", font=FONT_DASHBOARD_BUTTON, 
    fg_color=COLOR_SECONDARY, hover_color=COLOR_SECONDARY_HOV,
    text_color=COLOR_TEXT_PRIMARY, height=64, width=340, corner_radius=12, 
    command=open_show_reviews
)
btn_go_show.pack(pady=12)

lbl_spacer_bottom = ctk.CTkLabel(menu_frame, text="")
lbl_spacer_bottom.pack(expand=True)

# ------------------------------------------------------------------------------
# SCENE 2: REVIEW CREATION FORM (Layout Engine Repacked For Fullscreen Visibility)
# ------------------------------------------------------------------------------
post_frame = ctk.CTkFrame(root, corner_radius=20, fg_color=COLOR_CARD, border_color=COLOR_BORDER, border_width=2)

ctk.CTkLabel(
    post_frame, text="Share Guest Experience", 
    font=FONT_DISPLAY, text_color=COLOR_TEXT_PRIMARY
).pack(pady=(40, 20))

# CRUCIAL FIX STEP 1: Pack the button container FIRST, anchored explicitly to the bottom of the card frame.
# This prevents it from being squeezed down when the app scales into wide resolutions.
pw_btn_container = ctk.CTkFrame(post_frame, fg_color="transparent")
pw_btn_container.pack(side="bottom", fill="x", padx=70, pady=(0, 40))

btn_submit = ctk.CTkButton(
    pw_btn_container, text="Submit Review", font=FONT_INTERACTIVE, 
    fg_color=COLOR_SUCCESS, hover_color=COLOR_SUCCESS_HOVER, 
    text_color="#FFFFFF", height=52, width=180, corner_radius=10, command=save
)
btn_submit.pack(side="left")

btn_post_back = ctk.CTkButton(
    pw_btn_container, text="Back to Dashboard", font=FONT_INTERACTIVE, 
    fg_color=COLOR_SECONDARY, hover_color=COLOR_SECONDARY_HOV, 
    text_color=COLOR_TEXT_PRIMARY, height=52, width=180, corner_radius=10,
    command=lambda: show_frame(menu_frame)
)
btn_post_back.pack(side="right")

# CRUCIAL FIX STEP 2: The content forms take up remaining background layout space smoothly.
form_container = ctk.CTkFrame(post_frame, fg_color="transparent")
form_container.pack(fill="both", expand=True, padx=70)

# Field 1: Dish Designation Field
lbl_name = ctk.CTkLabel(form_container, text="DISH NAME", font=FONT_FIELD_LABEL, text_color=COLOR_ACCENT)
lbl_name.pack(anchor="w", pady=(0, 6))

pw_ent_name = ctk.CTkEntry(
    form_container, font=FONT_BODY, height=50, corner_radius=10,
    fg_color=COLOR_BG, border_color=COLOR_BORDER, border_width=1.5,
    text_color=COLOR_TEXT_PRIMARY, placeholder_text="e.g. Malai Kofta, Garlic Naan, Biryani..."
)
pw_ent_name.pack(fill="x", pady=(0, 20))

# Field 2: Multi-Option Rating ComboBox
lbl_rating = ctk.CTkLabel(form_container, text="SELECT RATING", font=FONT_FIELD_LABEL, text_color=COLOR_ACCENT)
lbl_rating.pack(anchor="w", pady=(0, 6))

pw_cmb_rating = ctk.CTkComboBox(
    form_container, font=FONT_BODY, height=50, corner_radius=10,
    fg_color=COLOR_BG, border_color=COLOR_BORDER, border_width=1.5,
    text_color=COLOR_TEXT_PRIMARY, button_color=COLOR_ACCENT, button_hover_color=COLOR_HOVER,
    values=["⭐⭐⭐⭐⭐ 5 (Excellent)", "⭐⭐⭐⭐ 4 (Good)", "⭐⭐⭐ 3 (Average)", "⭐⭐ 2 (Fair)", "⭐ 1 (Poor)"],
    state="readonly"
)
pw_cmb_rating.set("⭐⭐⭐⭐⭐ 5 (Excellent)")
pw_cmb_rating.pack(fill="x", pady=(0, 20))

# Field 3: Text Box Description Container
lbl_review = ctk.CTkLabel(form_container, text="DETAILED CUSTOMER REVIEW", font=FONT_FIELD_LABEL, text_color=COLOR_ACCENT)
lbl_review.pack(anchor="w", pady=(0, 6))

pw_st_review = ctk.CTkTextbox(
    form_container, font=FONT_BODY, corner_radius=10,
    fg_color=COLOR_BG, border_color=COLOR_BORDER, border_width=1.5,
    text_color=COLOR_TEXT_PRIMARY, wrap="word"
)
pw_st_review.pack(fill="both", expand=True, pady=(0, 10))


# ------------------------------------------------------------------------------
# SCENE 3: CUSTOMER FEED STREAM LOGS (Fixed Layout Alignment)
# ------------------------------------------------------------------------------
show_frame_layout = ctk.CTkFrame(root, corner_radius=20, fg_color=COLOR_CARD, border_color=COLOR_BORDER, border_width=2)

ctk.CTkLabel(
    show_frame_layout, text="Guest Review Database", 
    font=FONT_DISPLAY, text_color=COLOR_TEXT_PRIMARY
).pack(pady=(40, 25))

# Anchor navigation row firmly to the absolute base platform boundary structure
show_btn_container = ctk.CTkFrame(show_frame_layout, fg_color="transparent")
show_btn_container.pack(side="bottom", fill="x", padx=70, pady=(0, 40))

btn_show_back = ctk.CTkButton(
    show_btn_container, text="Return to Dashboard", font=FONT_INTERACTIVE, 
    fg_color=COLOR_SECONDARY, hover_color=COLOR_SECONDARY_HOV, 
    text_color=COLOR_TEXT_PRIMARY, height=52, width=220, corner_radius=10,
    command=lambda: show_frame(menu_frame)
)
btn_show_back.pack(side="right")

show_container = ctk.CTkFrame(show_frame_layout, fg_color="transparent")
show_container.pack(fill="both", expand=True, padx=70)

sw_st_data = ctk.CTkTextbox(
    show_container, font=FONT_BODY, corner_radius=12, 
    fg_color=COLOR_BG, border_color=COLOR_BORDER, border_width=1.5,
    text_color=COLOR_TEXT_PRIMARY, wrap="word"
)
sw_st_data.pack(fill="both", expand=True, pady=(0, 10))


# =======================================================================
# 4. RUN TIME LIFECYCLE INITIALIZER
# =======================================================================
show_frame(menu_frame)
root.mainloop()