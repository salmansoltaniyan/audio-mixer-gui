import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pygame
import numpy as np
from pydub import AudioSegment
from pydub.utils import which
import threading
import os
from pathlib import Path

class AudioMixer:
    def __init__(self, root):
        self.root = root
        self.root.title("Audio Mixer - TTS & Background Music")
        self.root.geometry("800x600")
        self.root.configure(bg='#2b2b2b')
        
        # Initialize pygame mixer
        pygame.mixer.init()
        
        # Check for ffmpeg
        self.check_ffmpeg()
        
        # Audio data storage
        self.tts_audio = None
        self.bg_music = None
        self.mixed_audio = None
        
        # File paths
        self.tts_file_path = None
        self.bg_file_path = None
        
        self.setup_ui()
        
    def check_ffmpeg(self):
        """Check if ffmpeg is available for MP3 support"""
        if not which("ffmpeg"):
            messagebox.showwarning(
                "FFmpeg Not Found", 
                "FFmpeg is required for MP3 support.\n\n"
                "Please install FFmpeg:\n"
                "1. Download from: https://ffmpeg.org/download.html\n"
                "2. Or install via package manager\n"
                "3. Or run: pip install ffmpeg-python\n\n"
                "WAV files will work without FFmpeg."
            )
            self.ffmpeg_available = False
        else:
            self.ffmpeg_available = True
        
    def setup_ui(self):
        # Main title
        title_label = tk.Label(
            self.root, 
            text="Audio Mixer", 
            font=("Arial", 24, "bold"),
            fg='#ffffff',
            bg='#2b2b2b'
        )
        title_label.pack(pady=20)
        
        # Create main frame
        main_frame = tk.Frame(self.root, bg='#2b2b2b')
        main_frame.pack(expand=True, fill='both', padx=20, pady=10)
        
        # TTS Audio Section
        self.create_audio_section(main_frame, "Text-to-Speech Audio", "tts")
        
        # Background Music Section
        self.create_audio_section(main_frame, "Background Music", "bg")
        
        # Volume Control Section
        self.create_volume_controls(main_frame)
        
        # Control Buttons
        self.create_control_buttons(main_frame)
        
        # Status Bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = tk.Label(
            self.root, 
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            bg='#1e1e1e',
            fg='#ffffff'
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def create_audio_section(self, parent, title, audio_type):
        # Section frame
        section_frame = tk.LabelFrame(
            parent, 
            text=title,
            font=("Arial", 12, "bold"),
            fg='#ffffff',
            bg='#2b2b2b',
            relief=tk.RAISED,
            bd=2
        )
        section_frame.pack(fill='x', pady=10)
        
        # File selection frame
        file_frame = tk.Frame(section_frame, bg='#2b2b2b')
        file_frame.pack(fill='x', padx=10, pady=5)
        
        # File path display
        file_path_var = tk.StringVar()
        file_path_var.set("No file selected")
        
        file_label = tk.Label(
            file_frame,
            textvariable=file_path_var,
            bg='#3b3b3b',
            fg='#ffffff',
            relief=tk.SUNKEN,
            anchor='w',
            padx=5
        )
        file_label.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        # Browse button
        browse_btn = tk.Button(
            file_frame,
            text="Browse",
            command=lambda: self.browse_file(audio_type, file_path_var),
            bg='#4a4a4a',
            fg='#ffffff',
            relief=tk.RAISED,
            bd=2
        )
        browse_btn.pack(side='right')
        
        # Play/Pause controls
        control_frame = tk.Frame(section_frame, bg='#2b2b2b')
        control_frame.pack(fill='x', padx=10, pady=5)
        
        play_btn = tk.Button(
            control_frame,
            text="▶ Play",
            command=lambda: self.play_audio(audio_type),
            bg='#4a4a4a',
            fg='#ffffff',
            relief=tk.RAISED,
            bd=2
        )
        play_btn.pack(side='left', padx=(0, 5))
        
        stop_btn = tk.Button(
            control_frame,
            text="⏹ Stop",
            command=self.stop_audio,
            bg='#4a4a4a',
            fg='#ffffff',
            relief=tk.RAISED,
            bd=2
        )
        stop_btn.pack(side='left')
        
        # Store references
        if audio_type == "tts":
            self.tts_file_path_var = file_path_var
        else:
            self.bg_file_path_var = file_path_var
            
    def create_volume_controls(self, parent):
        # Volume control frame
        volume_frame = tk.LabelFrame(
            parent,
            text="Volume Controls",
            font=("Arial", 12, "bold"),
            fg='#ffffff',
            bg='#2b2b2b',
            relief=tk.RAISED,
            bd=2
        )
        volume_frame.pack(fill='x', pady=10)
        
        # Background music volume
        bg_volume_frame = tk.Frame(volume_frame, bg='#2b2b2b')
        bg_volume_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(
            bg_volume_frame,
            text="Background Music Volume:",
            bg='#2b2b2b',
            fg='#ffffff'
        ).pack(side='left')
        
        self.bg_volume_var = tk.DoubleVar(value=0.3)  # Default 30%
        bg_volume_scale = tk.Scale(
            bg_volume_frame,
            from_=0.0,
            to=1.0,
            resolution=0.01,
            orient=tk.HORIZONTAL,
            variable=self.bg_volume_var,
            bg='#3b3b3b',
            fg='#ffffff',
            highlightbackground='#2b2b2b',
            troughcolor='#4a4a4a'
        )
        bg_volume_scale.pack(side='right', fill='x', expand=True, padx=(10, 0))
        
        # Volume percentage label
        self.bg_volume_label = tk.Label(
            bg_volume_frame,
            text="30%",
            bg='#2b2b2b',
            fg='#ffffff'
        )
        self.bg_volume_label.pack(side='right', padx=(5, 0))
        
        # Update volume label when scale changes
        self.bg_volume_var.trace('w', self.update_volume_label)
        
    def create_control_buttons(self, parent):
        # Control buttons frame
        control_frame = tk.Frame(parent, bg='#2b2b2b')
        control_frame.pack(fill='x', pady=20)
        
        # Mix button
        mix_btn = tk.Button(
            control_frame,
            text="🎵 Mix Audio",
            command=self.mix_audio,
            font=("Arial", 14, "bold"),
            bg='#4CAF50',
            fg='#ffffff',
            relief=tk.RAISED,
            bd=3,
            padx=20,
            pady=10
        )
        mix_btn.pack(side='left', padx=(0, 10))
        
        # Export button
        export_btn = tk.Button(
            control_frame,
            text="💾 Export Mixed Audio",
            command=self.export_audio,
            font=("Arial", 14, "bold"),
            bg='#2196F3',
            fg='#ffffff',
            relief=tk.RAISED,
            bd=3,
            padx=20,
            pady=10
        )
        export_btn.pack(side='left', padx=(0, 10))
        
        # Preview mixed button
        preview_btn = tk.Button(
            control_frame,
            text="🎧 Preview Mixed",
            command=self.preview_mixed,
            font=("Arial", 14, "bold"),
            bg='#FF9800',
            fg='#ffffff',
            relief=tk.RAISED,
            bd=3,
            padx=20,
            pady=10
        )
        preview_btn.pack(side='left')
        
    def browse_file(self, audio_type, file_path_var):
        file_types = [
            ("Audio files", "*.mp3 *.wav"),
            ("MP3 files", "*.mp3"),
            ("WAV files", "*.wav"),
            ("All files", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(
            title=f"Select {audio_type.upper()} audio file",
            filetypes=file_types
        )
        
        if file_path:
            file_path_var.set(os.path.basename(file_path))
            if audio_type == "tts":
                self.tts_file_path = file_path
                self.load_tts_audio(file_path)
            else:
                self.bg_file_path = file_path
                self.load_bg_audio(file_path)
                
    def load_tts_audio(self, file_path):
        try:
            self.status_var.set("Loading TTS audio...")
            
            # Check file extension
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext == '.mp3' and not self.ffmpeg_available:
                messagebox.showerror("Error", "MP3 files require FFmpeg. Please install FFmpeg first.")
                self.status_var.set("MP3 support requires FFmpeg")
                return
                
            # Load audio file
            self.tts_audio = AudioSegment.from_file(file_path)
            self.status_var.set(f"TTS audio loaded: {len(self.tts_audio)}ms")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load TTS audio: {str(e)}")
            self.status_var.set("Error loading TTS audio")
            
    def load_bg_audio(self, file_path):
        try:
            self.status_var.set("Loading background music...")
            
            # Check file extension
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext == '.mp3' and not self.ffmpeg_available:
                messagebox.showerror("Error", "MP3 files require FFmpeg. Please install FFmpeg first.")
                self.status_var.set("MP3 support requires FFmpeg")
                return
                
            # Load audio file
            self.bg_music = AudioSegment.from_file(file_path)
            self.status_var.set(f"Background music loaded: {len(self.bg_music)}ms")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load background music: {str(e)}")
            self.status_var.set("Error loading background music")
            
    def play_audio(self, audio_type):
        try:
            if audio_type == "tts" and self.tts_audio:
                pygame.mixer.music.stop()
                # Convert to temporary file for pygame
                temp_file = "temp_tts.wav"
                self.tts_audio.export(temp_file, format="wav")
                pygame.mixer.music.load(temp_file)
                pygame.mixer.music.play()
                self.status_var.set("Playing TTS audio...")
            elif audio_type == "bg" and self.bg_music:
                pygame.mixer.music.stop()
                temp_file = "temp_bg.wav"
                self.bg_music.export(temp_file, format="wav")
                pygame.mixer.music.load(temp_file)
                pygame.mixer.music.play()
                self.status_var.set("Playing background music...")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to play audio: {str(e)}")
            
    def stop_audio(self):
        pygame.mixer.music.stop()
        self.status_var.set("Audio stopped")
        
    def update_volume_label(self, *args):
        volume = self.bg_volume_var.get()
        percentage = int(volume * 100)
        self.bg_volume_label.config(text=f"{percentage}%")
        
    def mix_audio(self):
        if not self.tts_audio or not self.bg_music:
            messagebox.showwarning("Warning", "Please load both TTS audio and background music files.")
            return
            
        try:
            self.status_var.set("Mixing audio...")
            
            # Get volume level
            bg_volume = self.bg_volume_var.get()
            
            # Adjust background music volume
            bg_music_adjusted = self.bg_music - (20 * (1 - bg_volume))  # Reduce volume
            
            # IMPORTANT: TTS length determines the final output length
            # We NEVER modify the TTS audio - only adjust background music to match
            tts_length = len(self.tts_audio)
            bg_length = len(bg_music_adjusted)
            
            # Handle background music length to match TTS exactly
            if bg_length < tts_length:
                # Background music is shorter - loop it to match TTS length
                repeats_needed = (tts_length // bg_length) + 1
                
                # Create looped background music
                bg_music_looped = bg_music_adjusted
                for _ in range(repeats_needed - 1):
                    bg_music_looped = bg_music_looped + bg_music_adjusted
                
                # Trim to exact TTS length (no more, no less)
                bg_music_final = bg_music_looped[:tts_length]
                
            elif bg_length > tts_length:
                # Background music is longer - trim it to TTS length
                bg_music_final = bg_music_adjusted[:tts_length]
                
            else:
                # Same length - use as is
                bg_music_final = bg_music_adjusted
                
            # Mix the audio (TTS on top, background music underneath)
            # Result will be exactly TTS length
            self.mixed_audio = self.tts_audio.overlay(bg_music_final)
            
            # Verify final length matches TTS length
            final_length = len(self.mixed_audio)
            if final_length != tts_length:
                self.status_var.set(f"Warning: Length mismatch! Expected: {tts_length}ms, Got: {final_length}ms")
            else:
                self.status_var.set(f"Audio mixed successfully! Duration: {final_length}ms (matches TTS)")
            
            messagebox.showinfo("Success", f"Audio mixed successfully!\nFinal duration: {final_length}ms (matches TTS length)")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to mix audio: {str(e)}")
            self.status_var.set("Error mixing audio")
            
    def preview_mixed(self):
        if not self.mixed_audio:
            messagebox.showwarning("Warning", "Please mix the audio first.")
            return
            
        try:
            pygame.mixer.music.stop()
            temp_file = "temp_mixed.wav"
            self.mixed_audio.export(temp_file, format="wav")
            pygame.mixer.music.load(temp_file)
            pygame.mixer.music.play()
            self.status_var.set("Playing mixed audio...")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to preview mixed audio: {str(e)}")
            
    def export_audio(self):
        if not self.mixed_audio:
            messagebox.showwarning("Warning", "Please mix the audio first.")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Save mixed audio",
            defaultextension=".wav",
            filetypes=[
                ("WAV files", "*.wav"),
                ("MP3 files", "*.mp3"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.status_var.set("Exporting audio...")
                
                # Determine format from file extension
                if file_path.lower().endswith('.mp3'):
                    self.mixed_audio.export(file_path, format="mp3")
                else:
                    self.mixed_audio.export(file_path, format="wav")
                    
                self.status_var.set(f"Audio exported to: {os.path.basename(file_path)}")
                messagebox.showinfo("Success", f"Audio exported successfully to:\n{file_path}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export audio: {str(e)}")
                self.status_var.set("Error exporting audio")
                
    def cleanup_temp_files(self):
        """Clean up temporary files"""
        temp_files = ["temp_tts.wav", "temp_bg.wav", "temp_mixed.wav"]
        for temp_file in temp_files:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except:
                    pass

def main():
    root = tk.Tk()
    app = AudioMixer(root)
    
    # Cleanup on exit
    def on_closing():
        app.cleanup_temp_files()
        root.destroy()
        
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
