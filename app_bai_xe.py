import cv2
import face_recognition
import pickle
import os
import numpy as np
import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
import urllib.request
from datetime import datetime

# --- CẤU HÌNH HỆ THỐNG ---
FILE_DU_LIEU = "du_lieu_khach_hang.pickle"

# THAY THÔNG TIN NGÂN HÀNG CỦA BẠN VÀO ĐÂY ĐỂ NHẬN TIỀN THẬT
NGAN_HANG = "mbbank"        # vcb, mbbank, techcombank, bidv...
SO_TAI_KHOAN = "595936636666" # Số tài khoản của bạn
TEN_TAI_KHOAN = "CHU DUC HIEU" # Tên không dấu

class PhanMemBaiXeThongMinh:
    def __init__(self, root):
        self.root = root
        self.root.title("Hệ Thống Bãi Gửi Xe AI - Smart Parking IoT")
        self.root.geometry("950x750")
        self.root.configure(bg="#f0f2f5")

        self.du_lieu = self.tai_du_lieu()
        self.khung_hinh_hien_tai = None 

        # --- GIAO DIỆN (UI) ---
        tk.Label(root, text="QUẢN LÝ BÃI XE THÔNG MINH (AI & QR PAY)", font=("Arial", 18, "bold"), bg="#f0f2f5", fg="#1a73e8").pack(pady=10)

        # 1. Khung hiển thị Ảnh/Camera
        self.lbl_video = tk.Label(root, text="Bấm 'TẢI ẢNH' để bắt đầu", bg="white", width=70, height=15, relief="groove", font=("Arial", 12))
        self.lbl_video.pack(pady=10)

        # 2. Khung hiển thị Mã QR
        self.lbl_qr = tk.Label(root, bg="#f0f2f5")
        self.lbl_qr.pack(pady=5)

        # 3. Khu vực điều khiển
        frame_ctrl = tk.Frame(root, bg="#f0f2f5")
        frame_ctrl.pack(pady=20)

        # Nút Tải ảnh
        tk.Button(frame_ctrl, text="1. TẢI ẢNH LÊN", bg="#f39c12", fg="white", width=15, font=("Arial", 11, "bold"), command=self.chon_anh).grid(row=0, column=0, padx=10)

        # Nhập ID/Tên
        tk.Label(frame_ctrl, text="ID Xe:", font=("Arial", 12, "bold"), bg="#f0f2f5").grid(row=0, column=1)
        self.o_nhap_ten = tk.Entry(frame_ctrl, font=("Arial", 14), width=15)
        self.o_nhap_ten.grid(row=0, column=2, padx=5)

        # Nút Đăng ký
        tk.Button(frame_ctrl, text="2. ĐĂNG KÝ", bg="#1a73e8", fg="white", width=12, font=("Arial", 11, "bold"), command=self.thuc_hien_dang_ky).grid(row=0, column=3, padx=10)

        # Nút Nhận diện (Thanh toán)
        tk.Button(frame_ctrl, text="3. LẤY XE (QR)", bg="#27ae60", fg="white", width=15, font=("Arial", 11, "bold"), command=self.thuc_hien_nhan_dien).grid(row=0, column=4, padx=10)

    # --- LOGIC XỬ LÝ ---

    def tai_du_lieu(self):
        if os.path.exists(FILE_DU_LIEU):
            with open(FILE_DU_LIEU, "rb") as f:
                return pickle.loads(f.read())
        return {"encodings": [], "names": []}

    def tinh_tien_theo_gio(self):
        """Logic tính tiền: Sáng 3k, Tối 5k, Đêm 20k"""
        gio_hien_tai = datetime.now().hour
        if 7 <= gio_hien_tai < 18:
            return 3000, "Giá ngày (7h-18h)"
        elif 18 <= gio_hien_tai < 24:
            return 5000, "Giá tối (18h-24h)"
        else:
            return 20000, "Giá đêm (0h-7h)"

    def tao_qr_vietqr(self, ten_khach, so_tien):
        noi_dung = f"Thanh toan xe {ten_khach}"
        noi_dung_format = noi_dung.replace(" ", "%20")
        ten_format = TEN_TAI_KHOAN.replace(" ", "%20")
        
        url_api = f"https://img.vietqr.io/image/{NGAN_HANG}-{SO_TAI_KHOAN}-compact2.png?amount={so_tien}&addInfo={noi_dung_format}&accountName={ten_format}"
        
        try:
            urllib.request.urlretrieve(url_api, "qr_tam.png")
            return "qr_tam.png"
        except:
            return None

    def chon_anh(self):
        self.lbl_qr.configure(image="", text="")
        duong_dan = filedialog.askopenfilename(filetypes=[("Image", "*.jpg *.png *.jpeg")])
        if duong_dan:
            anh = cv2.imread(duong_dan)
            if anh is not None:
                h, w = anh.shape[:2]
                ti_le = 400 / max(h, w)
                self.khung_hinh_hien_tai = cv2.resize(anh, (int(w * ti_le), int(h * ti_le)))
                self.hien_thi_anh_len_app(self.khung_hinh_hien_tai)

    def hien_thi_anh_len_app(self, anh_cv2):
        anh_rgb = cv2.cvtColor(anh_cv2, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(anh_rgb)
        imgtk = ImageTk.PhotoImage(image=img)
        self.lbl_video.imgtk = imgtk
        self.lbl_video.configure(image=imgtk, text="")

    def thuc_hien_dang_ky(self):
        ten = self.o_nhap_ten.get().strip()
        if not ten or self.khung_hinh_hien_tai is None:
            messagebox.showwarning("Thiếu dữ liệu", "Vui lòng tải ảnh và nhập ID xe!")
            return

        rgb = cv2.cvtColor(self.khung_hinh_hien_tai, cv2.COLOR_BGR2RGB)
        encodings = face_recognition.face_encodings(rgb)

        if len(encodings) > 0:
            self.du_lieu["encodings"].append(encodings[0])
            self.du_lieu["names"].append(ten)
            with open(FILE_DU_LIEU, "wb") as f:
                f.write(pickle.dumps(self.du_lieu))
            messagebox.showinfo("Thành công", f"Đã đăng ký xe: {ten}")
            self.o_nhap_ten.delete(0, tk.END)
        else:
            messagebox.showerror("Lỗi AI", "Không tìm thấy khuôn mặt trong ảnh!")

    def thuc_hien_nhan_dien(self):
        if self.khung_hinh_hien_tai is None: return

        anh_copy = self.khung_hinh_hien_tai.copy()
        rgb = cv2.cvtColor(anh_copy, cv2.COLOR_BGR2RGB)
        locations = face_recognition.face_locations(rgb)
        encodings = face_recognition.face_encodings(rgb, locations)

        khach_tim_thay = None

        for (top, right, bottom, left), encoding in zip(locations, encodings):
            name = "Khach La"
            color = (0, 0, 255) # Đỏ

            if self.du_lieu["encodings"]:
                distances = face_recognition.face_distance(self.du_lieu["encodings"], encoding)
                best_match = np.argmin(distances)
                if distances[best_match] < 0.45:
                    name = self.du_lieu["names"][best_match]
                    color = (0, 255, 0) # Xanh
                    khach_tim_thay = name

            cv2.rectangle(anh_copy, (left, top), (right, bottom), color, 2)
            cv2.putText(anh_copy, name, (left, top-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        self.hien_thi_anh_len_app(anh_copy)

        if khach_tim_thay:
            so_tien, mo_ta = self.tinh_tien_theo_gio()
            file_qr = self.tao_qr_vietqr(khach_tim_thay, so_tien)
            
            if file_qr:
                img_qr = Image.open(file_qr).resize((220, 220))
                imgtk_qr = ImageTk.PhotoImage(image=img_qr)
                self.lbl_qr.imgtk = imgtk_qr
                info = f"THANH TOÁN: {so_tien:,} VNĐ\n({mo_ta})"
                self.lbl_qr.configure(image=imgtk_qr, text=info, compound="top", fg="#1a73e8", font=("Arial", 12, "bold"))
        else:
            self.lbl_qr.configure(image="", text="Khuôn mặt chưa có trong hệ thống!", fg="red", font=("Arial", 12, "bold"))

if __name__ == "__main__":
    root = tk.Tk()
    app = PhanMemBaiXeThongMinh(root)
    root.mainloop()