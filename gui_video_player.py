import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
# import cv2
import threading
import os

class VideoPlayerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Video Player - Trình Phát Video")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Variables
        self.video_path = None
        self.cap = None
        self.is_playing = False
        self.current_frame = 0
        self.total_frames = 0
        self.fps = 0
        
        # Setup UI
        self.setup_ui()
        
    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(
            main_frame, 
            text="Trình Phát Video", 
            font=("Arial", 18, "bold"),
            bg="#f0f0f0"
        )
        title_label.pack(pady=10)
        
        # Button Frame
        button_frame = tk.Frame(main_frame, bg="#f0f0f0")
        button_frame.pack(fill=tk.X, pady=10)
        
        upload_btn = tk.Button(
            button_frame,
            text="📁 Chọn Video",
            command=self.upload_video,
            width=15,
            font=("Arial", 10),
            bg="#4CAF50",
            fg="white",
            padx=10,
            pady=5
        )
        upload_btn.pack(side=tk.LEFT, padx=5)
        
        # Info Label
        self.info_label = tk.Label(
            button_frame,
            text="Chưa có video nào được chọn",
            font=("Arial", 10),
            bg="#f0f0f0",
            fg="#666"
        )
        self.info_label.pack(side=tk.LEFT, padx=10)
        
        # Video Display Frame
        video_frame = tk.LabelFrame(
            main_frame,
            text="Video Preview",
            font=("Arial", 12, "bold"),
            bg="#f0f0f0",
            padx=5,
            pady=5
        )
        video_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Canvas for video display
        self.canvas = tk.Canvas(
            video_frame,
            bg="black",
            width=800,
            height=450
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Control Frame
        control_frame = tk.Frame(main_frame, bg="#f0f0f0")
        control_frame.pack(fill=tk.X, pady=10)
        
        # Play/Pause Button
        self.play_btn = tk.Button(
            control_frame,
            text="▶ Phát",
            command=self.play_video,
            width=10,
            font=("Arial", 10),
            bg="#2196F3",
            fg="white",
            padx=10,
            pady=5
        )
        self.play_btn.pack(side=tk.LEFT, padx=5)
        
        # Stop Button
        self.stop_btn = tk.Button(
            control_frame,
            text="⏹ Dừng",
            command=self.stop_video,
            width=10,
            font=("Arial", 10),
            bg="#f44336",
            fg="white",
            padx=10,
            pady=5,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Progress Bar Frame
        progress_frame = tk.Frame(main_frame, bg="#f0f0f0")
        progress_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(
            progress_frame,
            text="Progress:",
            font=("Arial", 9),
            bg="#f0f0f0"
        ).pack(side=tk.LEFT, padx=5)
        
        self.progress_var = tk.IntVar()
        self.progress_bar = tk.Scale(
            progress_frame,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            variable=self.progress_var,
            bg="#f0f0f0",
            command=self.on_progress_change
        )
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        self.time_label = tk.Label(
            progress_frame,
            text="00:00 / 00:00",
            font=("Arial", 9),
            bg="#f0f0f0"
        )
        self.time_label.pack(side=tk.LEFT, padx=5)
        
        # Status Frame
        status_frame = tk.Frame(main_frame, bg="#e8f5e9", relief=tk.SUNKEN, bd=1)
        status_frame.pack(fill=tk.X, pady=10)
        
        self.status_label = tk.Label(
            status_frame,
            text="Sẵn sàng",
            font=("Arial", 9),
            bg="#e8f5e9",
            fg="#2e7d32",
            padx=10,
            pady=5
        )
        self.status_label.pack(side=tk.LEFT)
    
    def upload_video(self):
        """Chọn file video"""
        file_types = [
            ("Video files", "*.mp4 *.avi *.mov *.mkv *.flv *.wmv"),
            ("MP4 files", "*.mp4"),
            ("AVI files", "*.avi"),
            ("All files", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(
            title="Chọn file video",
            filetypes=file_types
        )
        
        if file_path:
            self.video_path = file_path
            self.load_video()
    
    def load_video(self):
        """Tải video"""
        try:
            if self.cap:
                self.cap.release()
            
            self.cap = cv2.VideoCapture(self.video_path)
            
            if not self.cap.isOpened():
                messagebox.showerror("Lỗi", "Không thể mở file video!")
                return
            
            # Get video properties
            self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.fps = self.cap.get(cv2.CAP_PROP_FPS)
            self.current_frame = 0
            
            # Update UI
            file_name = os.path.basename(self.video_path)
            duration = self.total_frames / self.fps if self.fps > 0 else 0
            duration_str = self.format_time(duration)
            
            self.info_label.config(
                text=f"📹 {file_name} | {self.total_frames} frames | {self.fps:.2f} FPS | Thời lượng: {duration_str}"
            )
            
            self.progress_bar.config(to=self.total_frames)
            self.progress_var.set(0)
            self.update_status("Video đã sẵn sàng")
            
            # Display first frame
            self.display_frame()
            
            # Reset button states
            self.play_btn.config(state=tk.NORMAL)
            self.is_playing = False
            self.play_btn.config(text="▶ Phát")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi tải video: {str(e)}")
    
    def play_video(self):
        """Phát video"""
        if not self.cap:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn video trước!")
            return
        
        if self.is_playing:
            self.is_playing = False
            self.play_btn.config(text="▶ Phát")
            self.update_status("Video tạm dừng")
        else:
            self.is_playing = True
            self.play_btn.config(text="⏸ Tạm dừng")
            self.stop_btn.config(state=tk.NORMAL)
            self.update_status("Đang phát video...")
            threading.Thread(target=self.play_thread, daemon=True).start()
    
    def play_thread(self):
        """Thread để phát video"""
        while self.is_playing and self.cap:
            ret, frame = self.cap.read()
            
            if not ret:
                self.is_playing = False
                self.play_btn.config(text="▶ Phát")
                self.stop_btn.config(state=tk.DISABLED)
                self.update_status("Video kết thúc")
                break
            
            self.display_frame()
            self.current_frame = int(self.cap.get(cv2.CAP_PROP_POS_FRAMES))
            self.progress_var.set(self.current_frame)
            self.update_time_label()
            
            # Delay for frame rate
            delay = int(1000 / self.fps) if self.fps > 0 else 30
            self.root.after(delay)
    
    def stop_video(self):
        """Dừng phát video"""
        self.is_playing = False
        self.play_btn.config(text="▶ Phát")
        self.stop_btn.config(state=tk.DISABLED)
        self.current_frame = 0
        self.progress_var.set(0)
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        self.display_frame()
        self.update_time_label()
        self.update_status("Video đã dừng")
    
    def on_progress_change(self, value):
        """Khi người dùng kéo thanh progress"""
        if self.cap and not self.is_playing:
            frame_num = int(float(value))
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
            self.current_frame = frame_num
            self.display_frame()
            self.update_time_label()
    
    def display_frame(self):
        """Hiển thị frame trên canvas"""
        if not self.cap:
            return
        
        ret, frame = self.cap.read()
        if not ret:
            return
        
        # Resize frame to fit canvas
        frame = cv2.resize(frame, (800, 450))
        
        # Convert from BGR to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Convert to PIL Image
        pil_image = Image.fromarray(frame_rgb)
        
        # Convert to PhotoImage
        photo = ImageTk.PhotoImage(pil_image)
        
        # Update canvas
        self.canvas.create_image(0, 0, anchor=tk.NW, image=photo)
        self.canvas.image = photo
    
    def update_time_label(self):
        """Cập nhật nhãn thời gian"""
        if self.fps > 0:
            current_time = self.current_frame / self.fps
            total_time = self.total_frames / self.fps
            current_str = self.format_time(current_time)
            total_str = self.format_time(total_time)
            self.time_label.config(text=f"{current_str} / {total_str}")
    
    def update_status(self, message):
        """Cập nhật trạng thái"""
        self.status_label.config(text=message)
    
    @staticmethod
    def format_time(seconds):
        """Định dạng thời gian"""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"
    
    def on_closing(self):
        """Khi đóng ứng dụng"""
        if self.cap:
            self.cap.release()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = VideoPlayerApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
