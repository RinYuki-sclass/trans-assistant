# Hướng dẫn bật Realtime cả nhóm cùng gõ thấy nhau (3 phút, miễn phí)

Cách này giúp cả nhóm **mở chung 1 đường link** trên điện thoại hoặc máy tính, ai gõ / tick xong thì **người khác thấy ngay sau chưa tới 1 giây** (giống Google Sheets), kèm bộ đếm **🟢 số người đang mở**.

## Bước 1: Tạo Database miễn phí trên Firebase
1. Mở https://console.firebase.google.com/ (đăng nhập bằng Gmail).
2. Bấm **Create a project** → đặt tên (ví dụ `travel-planner-nhom`) → bấm Tiếp tục đến khi xong.
3. Ở menu bên trái chọn **Build → Realtime Database → Create Database**.
4. Chọn vùng **Singapore (asia-southeast1)** → chọn **Start in test mode** → bấm **Enable**.

## Bước 2: Copy 1 dòng link duy nhất
Trên trang Realtime Database vừa tạo, bạn sẽ thấy **1 đường link** dạng:
```
https://travel-planner-nhom-default-rtdb.asia-southeast1.firebasedatabase.app
```
Bấm biểu tượng copy để lấy link đó.

## Bước 3: Gắn vào web & gửi 1 link cho cả nhóm
- **Cách nhanh nhất:** Gửi link Firebase đó cho mình — mình gắn cứng thẳng vào `index.html`, bạn chỉ việc kéo thả thư mục `Travel-Planner-Web` lên **Netlify Drop** (https://app.netlify.com/drop) để lấy 1 đường link web gửi Zalo cho cả nhóm.
- **Tự bật ngay trên trình duyệt:** Mở `index.html` → bấm nút **Lưu máy này** ở góc trên → dán link Firebase vào → đặt mã phòng (ví dụ `danang-2027`) → bấm **Kết nối Realtime ngay**.

> 💡 Lưu ý: Chế độ *test mode* mặc định của Firebase cho phép đọc/ghi thử miễn phí trong 30 ngày. Nếu dùng lâu hơn, vào tab **Rules** trên Firebase đổi hạn ngày hoặc nhờ mình chỉnh lại rule cho nhóm.
