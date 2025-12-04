import vlc
import tkinter as tk
from tkinter import filedialog, ttk
import time
import sys  # <--- Needed to read file paths from Explorer
import os  # <--- Needed for cross-platform path handling

# --- CONSTANTS ---
# Modern dark theme with accent colors
BG_COLOR = "#0A0A0A"  # Deeper black
PANEL_BG = "#1A1A1A"  # Slightly lighter for panel
FG_COLOR = "#FFFFFF"  # Pure white text
FG_SECONDARY = "#B0B0B0"  # Muted text
BUTTON_BG = "#2A2A2A"  # Button background
BUTTON_HOVER = "#3A3A3A"  # Button hover
ACCENT_COLOR = "#6366F1"  # Modern indigo accent
ACCENT_HOVER = "#818CF8"  # Lighter indigo
STATUS_COLOR = "#10B981"  # Green for status
TIMELINE_BG = "#2A2A2A"
TIMELINE_FILL = ACCENT_COLOR
CONTROLS_HIDE_TIMEOUT = 3.0  # Seconds of inactivity before hiding (like VLC)

class ModernButton(tk.Button):
    def __init__(self, master, icon="", text="", command=None, is_primary=False, **kwargs):
        # Combine icon and text
        display_text = f"{icon} {text}".strip() if text else icon
        
        super().__init__(master, text=display_text, command=command, **kwargs)
        
        # Primary buttons (like Play) get accent color
        if is_primary:
            bg_color = ACCENT_COLOR
            hover_color = ACCENT_HOVER
            fg = "#FFFFFF"
        else:
            bg_color = BUTTON_BG
            hover_color = BUTTON_HOVER
            fg = FG_COLOR
        
        self.config(
            bg=bg_color, 
            fg=fg, 
            activebackground=hover_color, 
            activeforeground=fg, 
            relief=tk.FLAT, 
            bd=0, 
            padx=16, 
            pady=8, 
            font=("Segoe UI", 10, "normal"),
            cursor="hand2"
        )
        self.original_bg = bg_color
        self.hover_bg = hover_color
        
        self.bind("<Enter>", lambda e: self.config(bg=self.hover_bg))
        self.bind("<Leave>", lambda e: self.config(bg=self.original_bg))

class NeumorphicSlider(tk.Canvas):
    def __init__(self, parent, width=120, height=20, min_val=0, max_val=100, 
                 initial_val=50, callback=None, bg_color=BG_COLOR):
        super().__init__(parent, width=width, height=height, bg=bg_color, 
                        highlightthickness=0, relief=tk.FLAT)
        self.width = width
        self.height = height
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.callback = callback
        self.bg_color = bg_color
        self.is_dragging = False
        
        # Neumorphic colors - updated for better contrast
        self.light_shadow = "#3A3A3A"
        self.dark_shadow = "#0A0A0A"
        self.track_color = "#2A2A2A"
        
        self.bind("<Button-1>", self.on_click)
        self.bind("<B1-Motion>", self.on_drag)
        self.bind("<ButtonRelease-1>", self.on_release)
        
        self.draw_slider()
    
    def draw_slider(self):
        self.delete("all")
        
        # Calculate thumb position
        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        thumb_x = 10 + (self.width - 20) * ratio
        
        # Draw track (debossed effect)
        track_y = self.height // 2
        track_left = 5
        track_right = self.width - 5
        
        # Track shadow (dark)
        self.create_line(track_left, track_y + 1, track_right, track_y + 1, 
                        fill=self.dark_shadow, width=2)
        # Track highlight (light)
        self.create_line(track_left, track_y - 1, track_right, track_y - 1, 
                        fill=self.light_shadow, width=2)
        # Track main
        self.create_line(track_left, track_y, track_right, track_y, 
                        fill=self.track_color, width=2)
        
        # Draw thumb (embossed effect)
        thumb_radius = 8
        # Thumb shadow (dark, bottom-right)
        self.create_oval(thumb_x - thumb_radius + 1, track_y - thumb_radius + 1,
                        thumb_x + thumb_radius + 1, track_y + thumb_radius + 1,
                        fill=self.dark_shadow, outline="")
        # Thumb highlight (light, top-left)
        self.create_oval(thumb_x - thumb_radius - 1, track_y - thumb_radius - 1,
                        thumb_x + thumb_radius - 1, track_y + thumb_radius - 1,
                        fill=self.light_shadow, outline="")
        # Thumb main (white/light gray)
        self.create_oval(thumb_x - thumb_radius, track_y - thumb_radius,
                        thumb_x + thumb_radius, track_y + thumb_radius,
                        fill="#E8E8E8", outline="")
    
    def on_click(self, event):
        self.is_dragging = True
        self.update_value_from_x(event.x)
    
    def on_drag(self, event):
        if self.is_dragging:
            self.update_value_from_x(event.x)
    
    def on_release(self, event):
        self.is_dragging = False
    
    def update_value_from_x(self, x):
        # Clamp x to track bounds
        track_left = 5
        track_right = self.width - 5
        x = max(track_left, min(track_right, x))
        
        # Convert to value
        ratio = (x - track_left) / (track_right - track_left)
        self.value = self.min_val + ratio * (self.max_val - self.min_val)
        self.value = max(self.min_val, min(self.max_val, self.value))
        
        self.draw_slider()
        
        if self.callback:
            self.callback(self.value)
    
    def set_value(self, value):
        self.value = max(self.min_val, min(self.max_val, value))
        self.draw_slider()
    
    def get_value(self):
        return self.value

class VolumeControl(tk.Frame):
    def __init__(self, parent, player_ref):
        super().__init__(parent, bg=PANEL_BG)
        self.player = player_ref
        self.volume = 50  # Default volume (0-100)
        
        # Speaker icon label
        self.speaker_icon = tk.Label(self, text="🔊", bg=PANEL_BG, fg=FG_COLOR, 
                                     font=("Segoe UI", 14))
        self.speaker_icon.pack(side=tk.LEFT, padx=(0, 10))
        
        # Neumorphic volume slider
        self.volume_slider = NeumorphicSlider(self, width=120, height=20, 
                                             min_val=0, max_val=100, 
                                             initial_val=self.volume,
                                             callback=self.on_volume_change,
                                             bg_color=PANEL_BG)
        self.volume_slider.pack(side=tk.LEFT, padx=5, pady=2)
        
        # Volume percentage label
        self.volume_label = tk.Label(self, text=f"{int(self.volume)}%", bg=PANEL_BG, 
                                     fg=FG_SECONDARY, font=("Segoe UI", 9, "normal"), width=4)
        self.volume_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Set initial volume
        self.player.audio_set_volume(int(self.volume))
    
    def on_volume_change(self, value):
        self.volume = value
        volume_int = int(self.volume)
        self.volume_label.config(text=f"{volume_int}%")
        self.player.audio_set_volume(volume_int)
        
        # Update speaker icon based on volume
        if volume_int == 0:
            self.speaker_icon.config(text="🔇")
        elif volume_int < 30:
            self.speaker_icon.config(text="🔈")
        elif volume_int < 70:
            self.speaker_icon.config(text="🔉")
        else:
            self.speaker_icon.config(text="🔊")

class SmartIntroButton(tk.Frame):
    def __init__(self, parent, player_ref, default_skip=50):
        super().__init__(parent, bg=PANEL_BG)
        self.player = player_ref
        self.skip_seconds = default_skip
        
        self.main_btn = ModernButton(self, icon="⏩", text=f"Skip Intro ({self.skip_seconds}s)", command=self.do_skip)
        self.main_btn.pack(side=tk.LEFT, fill=tk.Y)
        
        self.drawer = tk.Frame(self, bg=PANEL_BG)
        tk.Label(self.drawer, text="Sec:", bg=PANEL_BG, fg=FG_SECONDARY, 
                font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=4)
        
        self.time_entry = tk.Entry(self.drawer, width=4, bg=BUTTON_BG, fg=FG_COLOR, 
                                   insertbackground=FG_COLOR, relief=tk.FLAT, bd=0,
                                   font=("Segoe UI", 9), selectbackground=ACCENT_COLOR)
        self.time_entry.insert(0, str(default_skip))
        self.time_entry.pack(side=tk.LEFT, padx=2)
        
        ModernButton(self.drawer, icon="✓", command=self.update_time).pack(side=tk.LEFT, padx=2)

        self.bind("<Enter>", self.show_drawer)
        self.bind("<Leave>", self.schedule_hide)
        self.hide_job = None

    def do_skip(self):
        if self.player.get_media():
            self.player.set_time(self.player.get_time() + (self.skip_seconds * 1000))

    def show_drawer(self, event):
        if self.hide_job: self.after_cancel(self.hide_job)
        self.drawer.pack(side=tk.LEFT, padx=5, fill=tk.Y)

    def schedule_hide(self, event):
        def hide_if_not_focused():
            try:
                focused = self.focus_get()
                if focused != self.time_entry:
                    self.drawer.pack_forget()
            except tk.TclError:
                # Widget might be destroyed, just hide
                self.drawer.pack_forget()
        self.hide_job = self.after(300, hide_if_not_focused)

    def update_time(self):
        try:
            self.skip_seconds = int(self.time_entry.get())
            self.main_btn.config(text=f"Skip Intro ({self.skip_seconds}s)")
            self.focus_set()
            self.drawer.pack_forget()
        except ValueError: pass

class CustomPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("Nexus Player Final")
        self.root.geometry("1000x700")
        self.root.configure(bg=BG_COLOR)
        
        # Set window icon (if icon.ico exists)
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"Could not load icon: {e}")
        
        # Set window icon color scheme
        try:
            self.root.option_add('*TCombobox*Listbox.background', BUTTON_BG)
            self.root.option_add('*TCombobox*Listbox.foreground', FG_COLOR)
            self.root.option_add('*TCombobox*Listbox.selectBackground', ACCENT_COLOR)
            self.root.option_add('*TCombobox*Listbox.selectForeground', "#FFFFFF")
        except:
            pass
        
        self.instance = vlc.Instance('--file-caching=2000') 
        self.player = self.instance.media_player_new()
        
        self.short_skip_val = 10
        self.is_holding_space = False
        self.is_seeking = False
        
        # Auto-hide controls (VLC-like behavior)
        self.controls_hidden = False
        self.last_activity_time = time.time()
        self.hide_timer_id = None

        # --- UI: VIDEO AREA (Top) ---
        self.video_frame = tk.Frame(root, bg="black")
        self.video_frame.pack(fill=tk.BOTH, expand=True)
        self.player.set_hwnd(self.video_frame.winfo_id())
        
        # Bind mouse events to video frame for auto-hide
        self.video_frame.bind('<Motion>', self.on_activity)
        self.video_frame.bind('<Button-1>', self.on_activity)

        # --- UI: BOTTOM CONTAINER (Holds everything else) ---
        self.bottom_panel = tk.Frame(root, bg=PANEL_BG)
        self.bottom_panel.pack(fill=tk.X, side=tk.BOTTOM)

        # Add subtle top border effect using a thin frame
        border_frame = tk.Frame(self.bottom_panel, bg="#2A2A2A", height=1)
        border_frame.pack(fill=tk.X)

        # 1. Timeline
        timeline_container = tk.Frame(self.bottom_panel, bg=PANEL_BG, pady=8)
        timeline_container.pack(fill=tk.X, padx=20)
        
        self.timeline_var = tk.DoubleVar()
        
        # Style the timeline with modern look
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Horizontal.TScale",
                       background=PANEL_BG,
                       troughcolor=TIMELINE_BG,
                       borderwidth=0,
                       sliderthickness=16,
                       sliderrelief=tk.FLAT,
                       sliderlength=16,
                       darkcolor=TIMELINE_BG,
                       lightcolor=TIMELINE_BG)
        style.map("Horizontal.TScale",
                 background=[("active", PANEL_BG)],
                 troughcolor=[("active", TIMELINE_BG)],
                 slidercolor=[("active", ACCENT_COLOR)])
        
        self.timeline = ttk.Scale(timeline_container, variable=self.timeline_var, from_=0, to=1000, 
                                  orient=tk.HORIZONTAL, command=self.on_seek, style="Horizontal.TScale")
        self.timeline.pack(fill=tk.X)
        # Bind activity to timeline
        self.timeline.bind('<Button-1>', self.on_activity)
        self.timeline.bind('<B1-Motion>', self.on_activity)

        # 2. Status Bar
        status_container = tk.Frame(self.bottom_panel, bg=PANEL_BG, pady=4)
        status_container.pack(fill=tk.X, padx=20)
        self.status_lbl = tk.Label(status_container, text="Ready", bg=PANEL_BG, fg=STATUS_COLOR, 
                                   font=("Segoe UI", 9, "normal"))
        self.status_lbl.pack(side=tk.LEFT)

        # 3. Controls
        self.controls = tk.Frame(self.bottom_panel, bg=PANEL_BG, pady=12)
        self.controls.pack(fill=tk.X, padx=20)
        
        # Left side controls
        left_controls = tk.Frame(self.controls, bg=PANEL_BG)
        left_controls.pack(side=tk.LEFT)
        
        ModernButton(left_controls, icon="📁", text="Load", command=self.load_video_dialog).pack(side=tk.LEFT, padx=4)
        ModernButton(left_controls, icon="⏮", command=lambda: self.short_skip(-1)).pack(side=tk.LEFT, padx=4)
        self.play_btn = ModernButton(left_controls, icon="▶", text="Play", command=self.toggle_play, is_primary=True)
        self.play_btn.pack(side=tk.LEFT, padx=4)
        ModernButton(left_controls, icon="⏭", command=lambda: self.short_skip(1)).pack(side=tk.LEFT, padx=4)

        # Center controls
        center_controls = tk.Frame(self.controls, bg=PANEL_BG)
        center_controls.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=20)
        
        speed_label = tk.Label(center_controls, text="Speed", bg=PANEL_BG, fg=FG_SECONDARY, 
                              font=("Segoe UI", 9, "normal"))
        speed_label.pack(side=tk.LEFT, padx=(0, 8))
        
        # Style the combobox
        style.configure("TCombobox",
                       fieldbackground=BUTTON_BG,
                       background=BUTTON_BG,
                       foreground=FG_COLOR,
                       borderwidth=0,
                       relief=tk.FLAT,
                       arrowcolor=FG_COLOR)
        style.map("TCombobox",
                 fieldbackground=[("readonly", BUTTON_BG)],
                 background=[("readonly", BUTTON_BG)])
        
        self.speed_combo = ttk.Combobox(center_controls, values=["0.5", "1.0", "1.5", "2.0"], 
                                        width=5, style="TCombobox", state="readonly")
        self.speed_combo.current(1)
        self.speed_combo.bind("<<ComboboxSelected>>", self.change_speed)
        self.speed_combo.pack(side=tk.LEFT)

        # Volume control
        self.volume_control = VolumeControl(center_controls, self.player)
        self.volume_control.pack(side=tk.LEFT, padx=(20, 0))

        # Right side controls
        right_controls = tk.Frame(self.controls, bg=PANEL_BG)
        right_controls.pack(side=tk.RIGHT)
        
        self.intro_skipper = SmartIntroButton(right_controls, self.player, default_skip=60)
        self.intro_skipper.pack(side=tk.RIGHT)

        # --- BINDINGS ---
        self.root.bind('<Left>', lambda e: self.short_skip(-1))
        self.root.bind('<Right>', lambda e: self.short_skip(1))
        self.root.bind('<KeyPress-space>', self.on_space_press)
        self.root.bind('<KeyRelease-space>', self.on_space_release)
        
        # Bind mouse activity events globally (VLC-like behavior)
        self.root.bind_all('<Motion>', self.on_activity)
        self.root.bind_all('<Button-1>', self.on_activity)
        self.root.bind_all('<ButtonRelease-1>', self.on_activity)
        self.root.bind_all('<Enter>', self.on_activity)
        
        # Bind activity to bottom panel to keep controls visible when hovering
        self.bottom_panel.bind('<Motion>', self.on_activity)
        self.bottom_panel.bind('<Enter>', self.on_activity)

        # --- LOGIC START ---
        self.update_timer()
        self.schedule_hide_check()  # Start auto-hide timer

        # --- EXPLORER FILE CHECK ---
        # If sys.argv has more than 1 item, the 2nd item is the file path
        if len(sys.argv) > 1:
            file_path = sys.argv[1]
            self.load_video(file_path)

    def load_video_dialog(self):
        filepath = filedialog.askopenfilename()
        if filepath:
            self.load_video(filepath)

    def load_video(self, filepath):
        # Helper to load video from either Dialog or Explorer
        media = self.instance.media_new(filepath)
        self.player.set_media(media)
        self.player.play()
        self.update_status(f"Playing: {os.path.basename(filepath)}")
        self.play_btn.config(text="⏸ Pause")

    def toggle_play(self):
        if self.player.is_playing():
            self.player.pause()
            self.play_btn.config(text="▶ Play")
            self.update_status("Paused")
        else:
            self.player.play()
            self.play_btn.config(text="⏸ Pause")
            self.update_status("Playing")
        self.on_activity()  # Reset hide timer on play/pause

    # --- AUTO-HIDE CONTROLS (VLC-like behavior) ---
    def on_activity(self, event=None):
        """Called on any mouse activity - shows controls and resets hide timer"""
        self.last_activity_time = time.time()
        
        # If controls are hidden, show them immediately
        if self.controls_hidden:
            self.show_controls()
        
        # Cancel any pending hide timer and schedule a new one
        if self.hide_timer_id:
            self.root.after_cancel(self.hide_timer_id)
        self.schedule_hide_check()
    
    def schedule_hide_check(self):
        """Schedule a check to hide controls after timeout"""
        if self.hide_timer_id:
            self.root.after_cancel(self.hide_timer_id)
        
        # Check after timeout period
        self.hide_timer_id = self.root.after(int(CONTROLS_HIDE_TIMEOUT * 1000), self.check_hide_controls)
    
    def check_hide_controls(self):
        """Check if controls should be hidden based on inactivity"""
        if self.controls_hidden:
            return  # Already hidden
        
        # Calculate time since last activity
        time_since_activity = time.time() - self.last_activity_time
        
        # If timeout has passed, hide controls
        if time_since_activity >= CONTROLS_HIDE_TIMEOUT:
            self.hide_controls()
        else:
            # Schedule another check for the remaining time
            remaining_time = int((CONTROLS_HIDE_TIMEOUT - time_since_activity) * 1000)
            if remaining_time > 0:
                self.hide_timer_id = self.root.after(remaining_time, self.check_hide_controls)
    
    def hide_controls(self):
        """Hide the navigation bar"""
        if not self.controls_hidden:
            self.bottom_panel.pack_forget()
            self.controls_hidden = True
    
    def show_controls(self):
        """Show the navigation bar"""
        if self.controls_hidden:
            self.bottom_panel.pack(fill=tk.X, side=tk.BOTTOM)
            self.controls_hidden = False
            self.root.update_idletasks()

    # --- STANDARD PLAYER LOGIC ---
    def on_space_press(self, event):
        if self.is_holding_space: return
        self.is_holding_space = True
        self.hold_start_time = time.time()
        self.root.after(200, self.check_long_press)

    def check_long_press(self):
        if self.is_holding_space:
            self.player.set_rate(2.0)
            self.update_status("Speed: 2.0x")

    def on_space_release(self, event):
        self.is_holding_space = False
        if hasattr(self, 'hold_start_time'):
            if time.time() - self.hold_start_time < 0.2:
                self.toggle_play()
            else:
                self.player.set_rate(float(self.speed_combo.get()))
                self.update_status("Speed: Normal")
        else:
            # Fallback if space was released without press (shouldn't happen, but safe)
            self.toggle_play()

    def update_status(self, text):
        self.status_lbl.config(text=text)

    def change_speed(self, event):
        self.player.set_rate(float(self.speed_combo.get()))
        self.on_activity()  # Reset hide timer on speed change

    def short_skip(self, direction):
        if self.player.get_media():
            self.player.set_time(self.player.get_time() + (direction * self.short_skip_val * 1000))
        self.on_activity()  # Reset hide timer on skip

    def on_seek(self, value):
        if self.player.get_media():
            self.is_seeking = True
            target = int((float(value) / 1000) * self.player.get_length())
            self.player.set_time(target)
            self.root.after(100, lambda: setattr(self, 'is_seeking', False))
        self.on_activity()  # Reset hide timer on seek

    def update_timer(self):
        if self.player.is_playing() and not self.is_seeking:
            length = self.player.get_length()
            if length > 0:
                self.timeline_var.set((self.player.get_time() / length) * 1000)
        self.root.after(500, self.update_timer)

if __name__ == "__main__":
    root = tk.Tk()
    app = CustomPlayer(root)
    root.mainloop()