import urllib.request

print("Đang kết nối với hệ thống Ngân hàng (VietQR)...")

# 1. THÔNG TIN CỐ ĐỊNH CỦA CHỦ BÃI XE (Thay bằng thông tin thật của bạn)
NGAN_HANG = "mbbank" # Tên viết tắt: vcb, mbbank, techcombank, bidv, tpbank...
SO_TAI_KHOAN = "595936636666" 
TEN_TAI_KHOAN = "CHU DUC HIEU" # Viết không dấu, cách nhau bằng dấu cách

# 2. THÔNG TIN ĐỘNG (Thay đổi theo từng khách hàng)
so_tien = 5000 
noi_dung = "Thanh toan xe 01" # Chữ không dấu, thay dấu cách bằng %20 nếu muốn an toàn, hoặc để nguyên cũng được

# Format nội dung để đưa lên web (thay dấu cách bằng %20)
noi_dung_format = noi_dung.replace(" ", "%20")
ten_format = TEN_TAI_KHOAN.replace(" ", "%20")

# 3. GỌI API VIETQR ĐỂ LẤY ẢNH VỀ
url_api = f"https://img.vietqr.io/image/{NGAN_HANG}-{SO_TAI_KHOAN}-compact2.png?amount={so_tien}&addInfo={noi_dung_format}&accountName={ten_format}"

try:
    # Tải bức ảnh từ đường link đó về, lưu với tên "qr_khach_hang_hien_tai.png"
    urllib.request.urlretrieve(url_api, "qr_khach_hang_hien_tai.png")
    print("=> THÀNH CÔNG! Đã tạo xong QR Động.")
    print("Bạn hãy mở file 'qr_khach_hang_hien_tai.png' ra và dùng App Ngân hàng quét thử nhé!")
except Exception as e:
    print("Lỗi tải QR. Hãy kiểm tra lại mạng Internet hoặc tên Ngân hàng:", e)