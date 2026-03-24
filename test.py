from ultralytics import YOLO

model = YOLO("yolo26n.pt")
results = model("Video_Chai_Trắng_Đen_Chạy_Băng_Chuyền.mp4", save=True)