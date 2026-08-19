import os
import math
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from PIL import Image
from win32_setctime import setctime
import time
import re
import shutil
import pillow_heif

# Register HEIF opener to allow reading and writing Apple HEIC/HEIF files
pillow_heif.register_heif_opener()

class ImageResizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MBP's Media Resizer")
        
        # Explicitly center the window using coordinate math instead of tk::PlaceWindow
        self.window_width = 450
        self.window_height = 730
        self.center_window()
        
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.file_paths = []
        self.current_ffmpeg = None
        self.is_processing = False
        
        self.current_save_path = None
        self.current_filename = ""
        self.current_file_size = 0
        self.current_video_duration = 0.0
        self.current_video_progress = 0.0
        
        self.total_bytes = 0
        self.processed_bytes = 0
        self.start_time = 0

        self.setup_style()
        self.setup_ui()

    def center_window(self):
        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = int((screen_width / 2) - (self.window_width / 2))
        y = int((screen_height / 2) - (self.window_height / 2))
        self.root.geometry(f"{self.window_width}x{self.window_height}+{x}+{y}")

    def setup_style(self):
        style = ttk.Style()
        style.theme_use('clam')
        self.bg_color = "#f0f0f0"
        self.root.configure(bg=self.bg_color)

        style.configure("TLabel", background=self.bg_color, font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 10, "bold"), background=self.bg_color)
        style.configure("TRadiobutton", background=self.bg_color, font=("Segoe UI", 10, "bold"))
        style.configure("TCheckbutton", background=self.bg_color, font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=5)
        style.configure("TEntry", fieldbackground="white", font=("Segoe UI", 11))
        style.configure("Horizontal.TProgressbar", thickness=15, background="#0078D7")

    def setup_ui(self):
        self.main_frame = tk.Frame(self.root, bg=self.bg_color, padx=25, pady=15)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.mode_var = tk.StringVar(value="image")
        radio_frame = tk.Frame(self.main_frame, bg=self.bg_color)
        radio_frame.pack(fill=tk.X, pady=(0, 5))

        self.radio_img = ttk.Radiobutton(radio_frame, text="Image Mode", variable=self.mode_var, value="image", command=self.toggle_mode)
        self.radio_img.pack(side=tk.LEFT, expand=True)

        self.radio_vid = ttk.Radiobutton(radio_frame, text="Video Mode", variable=self.mode_var, value="video", command=self.toggle_mode)
        self.radio_vid.pack(side=tk.RIGHT, expand=True)

        ttk.Separator(self.main_frame, orient='horizontal').pack(fill=tk.X, pady=10)

        self.dynamic_container = tk.Frame(self.main_frame, bg=self.bg_color)
        self.dynamic_container.pack(fill=tk.X, pady=5)

        # --- Image Settings ---
        self.image_frame = tk.Frame(self.dynamic_container, bg=self.bg_color)
        ttk.Label(self.image_frame, text="Target Megapixels:", style="Header.TLabel").pack(anchor="w")
        self.mp_entry = ttk.Entry(self.image_frame, justify="center")
        self.mp_entry.insert(0, "12.0")
        self.mp_entry.pack(fill=tk.X, pady=(2, 10))

        ttk.Label(self.image_frame, text="Quality (1-100):", style="Header.TLabel").pack(anchor="w")
        self.jpeg_entry = ttk.Entry(self.image_frame, justify="center")
        self.jpeg_entry.insert(0, "85")
        self.jpeg_entry.pack(fill=tk.X, pady=(2, 10))

        ttk.Label(self.image_frame, text="Output Format:", style="Header.TLabel").pack(anchor="w")
        self.image_format_var = tk.StringVar()
        self.image_format_dropdown = ttk.Combobox(self.image_frame, textvariable=self.image_format_var, state="readonly", font=("Segoe UI", 11), justify="center")
        self.image_format_dropdown['values'] = ("JPEG", "HEIC")
        self.image_format_dropdown.current(0)
        self.image_format_dropdown.pack(fill=tk.X, pady=(2, 5))

        # --- Video Settings ---
        self.video_frame = tk.Frame(self.dynamic_container, bg=self.bg_color)
        ttk.Label(self.video_frame, text="Target Resolution:", style="Header.TLabel").pack(anchor="w")
        self.video_res_var = tk.StringVar()
        self.video_dropdown = ttk.Combobox(self.video_frame, textvariable=self.video_res_var, state="readonly", font=("Segoe UI", 11), justify="center")
        self.video_dropdown['values'] = ("2160p", "1080p", "720p", "480p")
        self.video_dropdown.current(1)
        self.video_dropdown.pack(fill=tk.X, pady=(2, 10))

        ttk.Label(self.video_frame, text="Video Quality Preset:", style="Header.TLabel").pack(anchor="w")
        self.video_qual_var = tk.StringVar()
        self.video_qual_dropdown = ttk.Combobox(self.video_frame, textvariable=self.video_qual_var, state="readonly", font=("Segoe UI", 11), justify="center")
        self.video_qual_dropdown['values'] = ("Super High", "High", "Medium", "Low")
        self.video_qual_dropdown.current(1)
        self.video_qual_dropdown.pack(fill=tk.X, pady=(2, 10))

        ttk.Label(self.video_frame, text="Video Codec:", style="Header.TLabel").pack(anchor="w")
        self.video_codec_var = tk.StringVar()
        self.video_codec_dropdown = ttk.Combobox(self.video_frame, textvariable=self.video_codec_var, state="readonly", font=("Segoe UI", 11), justify="center")
        self.video_codec_dropdown['values'] = ("H.264", "H.265")
        self.video_codec_dropdown.current(0)
        self.video_codec_dropdown.pack(fill=tk.X, pady=(2, 5))

        # --- Output Selection ---
        self.out_frame = tk.Frame(self.main_frame, bg=self.bg_color)
        self.out_frame.pack(fill=tk.X, pady=(10, 10))

        ttk.Label(self.out_frame, text="Output Folder:", style="Header.TLabel").pack(anchor="w")
        out_row = tk.Frame(self.out_frame, bg=self.bg_color)
        out_row.pack(fill=tk.X, pady=(2, 0))
        
        self.out_var = tk.StringVar(value=os.path.join(os.path.expanduser("~"), "Desktop"))
        self.out_entry = ttk.Entry(out_row, textvariable=self.out_var, font=("Segoe UI", 10))
        self.out_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        self.btn_out = ttk.Button(out_row, text="Browse", command=self.browse_output, width=8)
        self.btn_out.pack(side=tk.RIGHT)

        # Checkbox for Subfolder (Defaulting to False as requested)
        self.create_subfolder_var = tk.BooleanVar(value=False)
        self.chk_subfolder = ttk.Checkbutton(
            self.out_frame, 
            text="Create 'Resized' subfolder", 
            variable=self.create_subfolder_var,
            style="TCheckbutton"
        )
        self.chk_subfolder.pack(anchor="w", pady=(5, 0))

        self.btn_select = ttk.Button(self.main_frame, text="1. Select Media", command=self.select_media)
        self.btn_select.pack(fill=tk.X, pady=(10, 5))

        self.files_label = ttk.Label(self.main_frame, text="0 files selected", foreground="#0078D7", anchor="center")
        self.files_label.pack(fill=tk.X, pady=(0, 5))

        action_row = tk.Frame(self.main_frame, bg=self.bg_color)
        action_row.pack(fill=tk.X, pady=(0, 15))

        self.btn_start = ttk.Button(action_row, text="2. Start", command=self.start_processing, state=tk.DISABLED)
        self.btn_start.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        self.btn_cancel = ttk.Button(action_row, text="Cancel", command=self.cancel_processing, state=tk.DISABLED)
        self.btn_cancel.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))

        self.progress_bar = ttk.Progressbar(self.main_frame, orient="horizontal", mode="determinate", style="Horizontal.TProgressbar")
        self.progress_bar.pack(fill=tk.X, pady=(0, 5))

        self.stats_label = ttk.Label(self.main_frame, text="Ready.", foreground="#333333", anchor="center", font=("Segoe UI", 10, "bold"))
        self.stats_label.pack(fill=tk.X)

        self.current_file_label = ttk.Label(self.main_frame, text="", foreground="#0078D7", anchor="center")
        self.current_file_label.pack(fill=tk.X, pady=(2, 0))

        self.toggle_mode()

    def browse_output(self):
        folder = filedialog.askdirectory(title="Select Output Directory")
        if folder:
            self.out_var.set(folder)

    def toggle_mode(self):
        if self.mode_var.get() == "image":
            self.video_frame.pack_forget()
            self.image_frame.pack(fill=tk.BOTH, expand=True)
        else:
            self.image_frame.pack_forget()
            self.video_frame.pack(fill=tk.BOTH, expand=True)
            
        self.file_paths = []
        self.files_label.config(text="0 files selected")
        self.btn_start.config(state=tk.DISABLED)

    def select_media(self):
        mode = self.mode_var.get()
        if mode == "image":
            filetypes = [("Image files", "*.jpg *.jpeg *.png *.bmp *.webp *.tiff *.heic")]
        else:
            filetypes = [("Video files", "*.mp4 *.mkv *.mov *.avi *.webm")]

        paths = filedialog.askopenfilenames(title=f"Select {mode}s", filetypes=filetypes)
        
        if paths:
            self.file_paths = paths
            count = len(self.file_paths)
            self.files_label.config(text=f"{count} file{'s' if count > 1 else ''} selected")
            self.btn_start.config(state=tk.NORMAL)

    def get_unique_path(self, directory, filename):
        base, ext = os.path.splitext(filename)
        counter = 1
        new_path = os.path.join(directory, filename)
        while os.path.exists(new_path):
            new_path = os.path.join(directory, f"{base}_{counter}{ext}")
            counter += 1
        return new_path

    @staticmethod
    def find_ffmpeg():
        """Bundled ffmpeg.exe next to the app first, then PATH. None if absent."""
        exe_dir = os.path.dirname(sys.executable)
        bundled = os.path.join(exe_dir, "ffmpeg.exe")
        if os.path.exists(bundled):
            return bundled
        return shutil.which("ffmpeg")

    def cancel_processing(self):
        if not self.is_processing: return
        self.is_processing = False
        self.stats_label.config(text="Aborting process... Please wait.")
        self.current_file_label.config(text="")
        self.btn_cancel.config(state=tk.DISABLED)

        if self.current_ffmpeg:
            try:
                self.current_ffmpeg.kill()
            except Exception:
                pass

    def reset_ui(self):
        self.btn_select.config(state=tk.NORMAL)
        self.btn_start.config(state=tk.NORMAL)
        self.btn_out.config(state=tk.NORMAL)
        self.out_entry.config(state=tk.NORMAL)
        self.chk_subfolder.config(state=tk.NORMAL)
        self.radio_img.config(state=tk.NORMAL)
        self.radio_vid.config(state=tk.NORMAL)
        self.mp_entry.config(state=tk.NORMAL)
        self.jpeg_entry.config(state=tk.NORMAL)
        self.image_format_dropdown.config(state=tk.NORMAL)
        self.video_dropdown.config(state=tk.NORMAL)
        self.video_qual_dropdown.config(state=tk.NORMAL)
        self.video_codec_dropdown.config(state=tk.NORMAL)
        self.btn_cancel.config(state=tk.DISABLED)
        self.progress_bar['value'] = 0

    def start_processing(self):
        mode = self.mode_var.get()
        target_mp = 0.0
        jpeg_quality = 0
        video_res_str = ""
        video_qual_str = ""
        image_fmt_str = ""
        video_codec_str = ""

        if mode == "image":
            try:
                target_mp = float(self.mp_entry.get())
                jpeg_quality = int(self.jpeg_entry.get())
                if target_mp <= 0 or not (1 <= jpeg_quality <= 100):
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid Input", "Make sure Megapixels is positive and Quality is 1-100.")
                return
            image_fmt_str = self.image_format_var.get()
        else:
            video_res_str = self.video_res_var.get()
            video_qual_str = self.video_qual_var.get()
            video_codec_str = self.video_codec_var.get()
            if not video_res_str or not video_qual_str:
                messagebox.showerror("Invalid Input", "Please select a video resolution and quality preset.")
                return

        out_base = self.out_var.get()
        
        try:
            os.makedirs(out_base, exist_ok=True)
        except Exception:
            messagebox.showerror("Invalid Output", "Could not create or access the selected output folder.")
            return

        if self.create_subfolder_var.get():
            self.output_dir = os.path.join(out_base, "Resized")
        else:
            self.output_dir = out_base
            
        os.makedirs(self.output_dir, exist_ok=True)

        self.is_processing = True
        self.btn_select.config(state=tk.DISABLED)
        self.btn_start.config(state=tk.DISABLED)
        self.btn_out.config(state=tk.DISABLED)
        self.out_entry.config(state=tk.DISABLED)
        self.chk_subfolder.config(state=tk.DISABLED)
        self.radio_img.config(state=tk.DISABLED)
        self.radio_vid.config(state=tk.DISABLED)
        self.mp_entry.config(state=tk.DISABLED)
        self.jpeg_entry.config(state=tk.DISABLED)
        self.image_format_dropdown.config(state=tk.DISABLED)
        self.video_dropdown.config(state=tk.DISABLED)
        self.video_qual_dropdown.config(state=tk.DISABLED)
        self.video_codec_dropdown.config(state=tk.DISABLED)
        self.btn_cancel.config(state=tk.NORMAL)
        
        self.total_bytes = sum(os.path.getsize(f) for f in self.file_paths)
        self.processed_bytes = 0
        self.start_time = time.time()
        
        self.progress_bar['maximum'] = self.total_bytes
        self.progress_bar['value'] = 0
        
        self.stats_label.config(text="Starting process...")
        self.current_file_label.config(text="")

        self.update_live_stats()

        thread = threading.Thread(
            target=self.process_files, 
            args=(mode, target_mp, jpeg_quality, video_res_str, video_qual_str, image_fmt_str, video_codec_str)
        )
        thread.daemon = True
        thread.start()

    def update_live_stats(self):
        if not self.is_processing: return
            
        elapsed = time.time() - self.start_time
        current_display_bytes = self.processed_bytes
        
        if self.mode_var.get() == "video" and self.current_video_duration > 0:
            ratio = self.current_video_progress / self.current_video_duration
            ratio = max(0.0, min(1.0, ratio))
            current_display_bytes += (self.current_file_size * ratio)
            
        current_display_bytes = min(current_display_bytes, self.total_bytes)
        
        self.progress_bar['value'] = current_display_bytes
        percent = (current_display_bytes / self.total_bytes) * 100 if self.total_bytes > 0 else 0

        rate = current_display_bytes / elapsed if elapsed > 0 else 0
        remaining_bytes = self.total_bytes - current_display_bytes
        
        if rate > 0 and current_display_bytes > 0:
            remaining_time = remaining_bytes / rate
            mins, secs = divmod(int(remaining_time), 60)
            eta_str = f"{mins:02d}:{secs:02d}"
        else:
            eta_str = "Calculating..."
            
        if rate > 1024*1024:
            rate_str = f"{rate/(1024*1024):.1f} MB/s"
        else:
            rate_str = f"{rate/1024:.1f} KB/s"
            
        mb_processed = current_display_bytes / (1024 * 1024)
        mb_total = self.total_bytes / (1024 * 1024)
        
        self.stats_label.config(text=f"{percent:.1f}% | {mb_processed:.1f} / {mb_total:.1f} MB | {rate_str} | ETA: {eta_str}")
        
        if self.current_save_path and self.current_filename and os.path.exists(self.current_save_path):
            try:
                live_mb = os.path.getsize(self.current_save_path) / (1024 * 1024)
                if self.mode_var.get() == "video" and self.current_video_duration > 0:
                    video_pct = (self.current_video_progress / self.current_video_duration) * 100
                    video_pct = min(100.0, video_pct)
                    self.current_file_label.config(text=f"Working on: {self.current_filename} ({video_pct:.1f}% | {live_mb:.1f} MB written)")
                else:
                    self.current_file_label.config(text=f"Working on: {self.current_filename} ({live_mb:.1f} MB written)")
            except OSError:
                pass
        else:
            self.current_file_label.config(text="")
        
        self.root.after(500, self.update_live_stats)

    def process_files(self, mode, target_mp, quality, video_res_str, video_qual_str, image_fmt_str, video_codec_str):
        error_count = 0

        v_bitrates = {
            "2160p": {"Super High": "25000k", "High": "10000k", "Medium": "6000k", "Low": "2000k"},
            "1080p": {"Super High": "10000k", "High": "6000k", "Medium": "3000k", "Low": "1500k"},
            "720p": {"Super High": "7000k", "High": "5000k", "Medium": "2000k", "Low": "1000k"},
            "480p": {"Super High": "4000k", "High": "3000k", "Medium": "1500k", "Low": "500k"}
        }
        a_bitrates = {"2160p": "256k", "1080p": "192k", "720p": "128k", "480p": "96k"}
        heights = {"2160p": 2160, "1080p": 1080, "720p": 720, "480p": 480}

        duration_re = re.compile(r"Duration: (\d+):(\d{2}):(\d{2}(?:\.\d+)?)")
        time_re = re.compile(r"time=(\d+):(\d{2}):(\d{2}(?:\.\d+)?)")

        for i, path in enumerate(self.file_paths):
            if not self.is_processing: 
                break 

            original_filename = os.path.basename(path)
            self.current_filename = original_filename
            self.current_file_size = os.path.getsize(path)
            
            self.current_video_duration = 0.0
            self.current_video_progress = 0.0

            try:
                if mode == "video":
                    save_path = self.get_unique_path(self.output_dir, original_filename)
                    self.current_save_path = save_path
                    
                    h = heights[video_res_str]
                    v_bitrate = v_bitrates[video_res_str][video_qual_str]
                    a_bitrate = a_bitrates[video_res_str]
                    v_codec = "libx264" if video_codec_str == "H.264" else "libx265"

                    ffmpeg = self.find_ffmpeg()
                    if not ffmpeg:
                        messagebox.showerror("ffmpeg missing", "ffmpeg was not found. Install ffmpeg or reinstall with the bundled version.")
                        break

                    # Added flags to force strict cloning of all metadata and stream data
                    cmd = [
                        ffmpeg, '-y', '-i', path,
                        '-vf', f'scale=-2:{h}',
                        '-c:v', v_codec, '-b:v', v_bitrate,
                        '-c:a', 'aac', '-b:a', a_bitrate,
                        '-map_metadata', '0',
                        '-map_metadata:s:v', '0:s:v',
                        '-map_metadata:s:a', '0:s:a',
                        '-movflags', 'use_metadata_tags',
                        save_path
                    ]
                    
                    self.current_ffmpeg = subprocess.Popen(
                        cmd, 
                        stdout=subprocess.PIPE, 
                        stderr=subprocess.STDOUT, 
                        text=True,
                        bufsize=1, 
                        creationflags=subprocess.CREATE_NO_WINDOW
                    )
                    
                    buffer = ""
                    while True:
                        char = self.current_ffmpeg.stdout.read(1)
                        if not char and self.current_ffmpeg.poll() is not None:
                            break
                            
                        if char in ('\r', '\n'):
                            if self.current_video_duration == 0.0:
                                match = duration_re.search(buffer)
                                if match:
                                    vh, vm, vs = match.groups()
                                    self.current_video_duration = float(vh)*3600 + float(vm)*60 + float(vs)

                            match = time_re.search(buffer)
                            if match:
                                vh, vm, vs = match.groups()
                                self.current_video_progress = float(vh)*3600 + float(vm)*60 + float(vs)
                                
                            buffer = ""
                        else:
                            buffer += char
                            if len(buffer) > 1024: buffer = ""

                        if not self.is_processing:
                            break

                    self.current_ffmpeg.wait() 
                    self.current_ffmpeg = None

                    if not self.is_processing:
                        raise Exception("User Cancelled")

                else:
                    base_name, _ = os.path.splitext(original_filename)
                    target_ext = ".jpg" if image_fmt_str == "JPEG" else ".heic"
                    new_filename = base_name + target_ext
                    
                    save_path = self.get_unique_path(self.output_dir, new_filename)
                    self.current_save_path = save_path

                    target_pixels = target_mp * 1_000_000
                    with Image.open(path) as img:
                        # Extract all available metadata payloads
                        exif_data = img.info.get('exif')
                        icc_profile = img.info.get('icc_profile')
                        
                        if img.mode in ("RGBA", "P"):
                            img = img.convert("RGB")

                        current_pixels = img.width * img.height
                        scale_factor = math.sqrt(target_pixels / current_pixels)
                        new_width = max(1, int(img.width * scale_factor))
                        new_height = max(1, int(img.height * scale_factor))

                        resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                        
                        kwargs = {'quality': quality}
                        if exif_data: kwargs['exif'] = exif_data
                        if icc_profile: kwargs['icc_profile'] = icc_profile

                        if image_fmt_str in ("HEIC", "HEIF"):
                            resized_img.save(save_path, "HEIF", **kwargs)
                        else:
                            kwargs['optimize'] = True
                            resized_img.save(save_path, "JPEG", **kwargs)

                # Clone original dates only if the process wasn't aborted
                if os.path.exists(save_path) and self.is_processing:
                    time.sleep(0.1) # Micro-delay guarantees Windows fully releases the file lock
                    file_stats = os.stat(path)
                    os.utime(save_path, (file_stats.st_atime, file_stats.st_mtime))
                    try:
                        setctime(save_path, file_stats.st_ctime)
                    except Exception:
                        pass # Silently fail on OS restriction instead of crashing the UI

            except Exception as e:
                if not self.is_processing:
                    break 
                self.root.after(0, lambda err=str(e): self.stats_label.config(text=f"Error: {err}"))
                error_count += 1

            self.processed_bytes += self.current_file_size
            self.current_save_path = None
            self.current_filename = ""
            self.current_file_size = 0
            self.current_video_duration = 0.0
            self.current_video_progress = 0.0

        if not self.is_processing:
            if self.current_save_path and os.path.exists(self.current_save_path):
                try: os.remove(self.current_save_path)
                except: pass

        was_cancelled = not self.is_processing
        self.is_processing = False
        self.root.after(0, self.finish_processing, error_count, was_cancelled)

    def finish_processing(self, error_count, was_cancelled):
        self.current_file_label.config(text="")
        if was_cancelled:
            self.stats_label.config(text="Processing cancelled.")
            self.reset_ui()
        elif error_count > 0:
            self.stats_label.config(text=f"Done (with {error_count} errors. Check FFmpeg.)")
            self.root.after(2500, self.root.destroy)
        else:
            self.progress_bar['value'] = self.total_bytes
            self.stats_label.config(text="100.0% | Done! Closing...")
            self.root.after(1500, self.root.destroy)

    def on_closing(self):
        self.is_processing = False
        self.stats_label.config(text="Force closing... terminating processes.")
        self.current_file_label.config(text="")
        self.root.update()
        
        if self.current_ffmpeg:
            try:
                self.current_ffmpeg.kill()
            except Exception:
                pass
                
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageResizerApp(root)
    root.mainloop()