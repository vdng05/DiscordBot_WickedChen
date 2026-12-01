# 🏰 CẨM NANG HƯỚNG DẪN HỆ THỐNG BĂNG ĐẢNG (CLAN)

> 💡 **Tài liệu này được biên soạn ngắn gọn, dễ hiểu dành cho toàn thể thành viên server, game thủ và các chủ băng. Toàn bộ tính năng đều được tự động hóa bằng nút bấm và popup (Modal) trực quan, bạn có thể copy nguyên nội dung này để dán vào kênh `#huong-dan` hoặc `#luat-clan` của server Discord!**

---

## ⚡ TRUNG TÂM ĐIỀU KHIỂN 1-CLICK: `/clan hub`
👉 **Cách nhanh nhất để dùng bot:** Bạn chỉ cần gõ lệnh duy nhất `/clan hub`.
Mọi tính năng quan trọng đều được **model hóa 100% bằng nút bấm, menu thả xuống và popup (Modal)**:
- **Nếu chưa có băng:**
  - Bấm **`[📩 Nộp Đơn Vào Băng]`**: Mở trực tiếp hộp thoại Modal nhập liệu nộp đơn (nếu server có 1 băng thì popup ngay lập tức, nếu nhiều băng sẽ hiện menu chọn băng rồi popup modal).
  - Bấm **`[📜 Xem Danh Sách Băng Mở Tuyển]`**: Menu thả xuống danh sách băng để chọn xem hồ sơ và bấm **`[📩 Nộp Đơn / Gia Nhập]`** chỉ với 1 click, không cần gõ bất kỳ câu lệnh nào.
  - Bấm **`[✨ Thành Lập Băng Mới]`**: Mở form đăng ký băng mới.
  - Bấm **`[🏆 Bảng Xếp Hạng Server]`**: Xem bảng vàng danh dự và chuyển đổi các tiêu chí (Cấp độ, Tuần, Sĩ số) bằng nút bấm.
- **Nếu đã có băng:**
  - **Hằng ngày & Gắn kết:** Bấm **`[🎯 Nhiệm Vụ & Điểm Danh]`** (gom Điểm danh hằng ngày, Nhiệm vụ Ngày & Nhiệm vụ Tuần), **`[🏰 Hồ Sơ Băng Của Bạn]`** (xem thông số, **🔥 Chuỗi Lửa Băng**, xuất **Ảnh Nền Full HD**, bật/tắt **🔥 Lửa Streak trên biệt danh**, hoặc **Rời Băng**), **`[🐾 Linh Thú Băng]`**, **`[⚔️ Thách Đấu / Tạo Kèo]`**.
  - **Vinh danh & Xếp hạng:** Bấm **`[🏆 Bảng Xếp Hạng Server]`**, **`[📜 Cột Mốc Lịch Sử]`**.
  - **Quản lý & Nhân sự (Cán Bộ / Chủ Băng):** Bấm **`[👥 Quản Lý Thành Viên]`** (Mời, Thăng/Giáng chức, Trục xuất, Trao Danh Hiệu, Chuyển quyền Chủ Băng), **`[📢 Đăng Tin Tuyển]`**, **`[⚙️ Cài Đặt Băng]`** (bao gồm Cài Đặt Role, Logo/Banner & Chế độ tuyển).

### 🧹 Cơ Chế Tự Động Dọn Dẹp & Chống Đầy Chat (Auto-Dismiss & In-Place Navigation)
- **Điều Hướng Tại Chỗ (In-Place Edit):** Khi bấm vào các mục con (Hồ sơ, Nhiệm vụ, Cột mốc, Cài đặt, Bảng xếp hạng...), bot sẽ biến đổi trực tiếp trên cùng một tin nhắn, **không spam thêm tin nhắn mới** làm trôi chat.
- **Tự Động Thu Hồi Bảng Cũ (Auto-Dismiss):** Khi bạn dùng một lệnh khác hoặc mở tính năng mới, bot sẽ tự động xóa/dismiss bảng điều khiển trước đó để màn hình luôn gọn gàng.
- **Nút `[🏠 Quay Lại Hub]` & `[🗑️ Đóng Bảng]`:** Tích hợp sẵn trên mọi giao diện để bạn quay về trang chính hoặc đóng bảng ngay lập tức khi hoàn thành thao tác.
- **Thông Báo Tự Biến Mất:** Các thông báo trạng thái nhỏ (điểm danh thành công, cảnh báo thiếu quyền...) sẽ tự động biến mất sau 5-6 giây.

---

## 👤 PHẦN 1: DÀNH CHO THÀNH VIÊN & NGƯỜI CHƠI (GAMERS)

### 1. Cách Tìm Băng & Xin Gia Nhập (1-Click)
- **Xem danh sách & xin gia nhập ngay:** Bấm nút **`[📜 Xem Danh Sách Băng Mở Tuyển]`** trong `/clan hub` (hoặc gõ `/clan list`).
  - **Nộp đơn siêu tốc:** Bấm nút **`[📩 Nộp Đơn Vào Băng]`** ngay dưới danh sách, Modal điền đơn sẽ hiện ra ngay lập tức!
  - **Hoặc chọn từ Menu:** Chọn băng bạn quan tâm từ Menu thả xuống để xem hồ sơ chi tiết cùng nút **`[📩 Nộp Đơn / Gia Nhập]`** và **`[👥 Xem Thành Viên]`**!
- **Nếu được mời vào băng:** Khi Cán Bộ mời bạn, bot sẽ gửi **tin nhắn riêng (DM)** kèm sẵn nút **`[✅ Chấp Nhận Lời Mời]`** màu xanh — bấm 1 cái là vào ngay! *(Nếu bạn khóa DM, bot sẽ gửi lời mời ra một kênh công khai để bạn bấm).*

### 2. Điểm Danh & Lửa Streak Băng Đảng
- Bấm **`[🎯 Nhiệm Vụ & Điểm Danh]`** ➔ **`[📅 Điểm Danh Hằng Ngày]`** (hoặc nút **`[📅 Điểm Danh Nhanh]`** trong Hồ Sơ Băng, hoặc gõ `/clan checkin`).
- Mỗi ngày nhận ngay **+10 Điểm cống hiến cá nhân**, **+30 EXP băng** và **+15 Xu Linh Thú** *(Reset lúc 00:00 hằng ngày theo giờ Việt Nam)*.
- **🔥 Chuỗi Lửa Băng & Biệt Danh (`🔥 N`):**
  - Khi băng có **tối thiểu 2 thành viên điểm danh trong ngày**, **Chuỗi Lửa Băng** (hiển thị ngay trong **Hồ Sơ Băng**, bắt đầu từ `0 ngày`) sẽ tăng lên +1 (mốc 7 ngày thưởng thêm **+50 EXP** cho băng).
  - Trong **Hồ Sơ Băng**, bấm nút **`[🔥 Lửa Streak: Đang Tắt / Đang Bật]`** để tự nguyện gắn hậu tố ` 🔥 N` vào sau biệt danh gốc *(kể cả thành viên mới vào băng khi bật lên cũng dùng chung chuỗi lửa hiện tại của băng)*.
  - Bot **tuyệt đối không cắt xén hay ghi đè tên gốc**; nếu tên + lửa vượt giới hạn 32 ký tự của Discord, bot sẽ giữ nguyên tên và báo rõ số ký tự cần tự rút gọn.

### 3. Cày Nhiệm Vụ Ngày & Nhiệm Vụ Tuần Đồng Đội
- Bấm nút **`[🎯 Nhiệm Vụ & Điểm Danh]`** trong `/clan hub` (hoặc gõ `/clan quests`) để chuyển đổi giữa **🌤️ Nhiệm Vụ Ngày** (làm mới mỗi ngày lúc 00:00 VN, thưởng EXP + Xu Linh Thú) và **🎯 Nhiệm Vụ Tuần** (làm mới 00:00 Thứ Hai):
  1. **📅 Điểm Danh Đồng Đội:** Đạt đủ tổng số lượt check-in của cả băng (+350 EXP).
  2. **🎙️ Voice Co-op Chơi Game:** Từ 2 thành viên trở lên ngồi chung kênh Voice (+500 EXP khi đạt 300 phút; mute/deafen vẫn tính).
  3. **💬 Sôi Nổi Kênh Chat:** Trò chuyện trong kênh chat riêng của băng (+300 EXP khi đạt 100 tin nhắn).

### 4. Nuôi Linh Thú Băng Đảng: `/clan-pet` (hoặc nút `🐾 Linh Thú Băng` trong `/clan hub`)
- Mỗi băng chọn 1 trong 4 loài (**Mèo Cyber, Tiểu Long, Cáo Tinh, Slime Hoàng Gia**) và cả băng cùng chăm sóc (Cho ăn, Vuốt ve, Tặng quà) để tích **Pet EXP** & **Xu Linh Thú**.
- Pet tiến hóa qua **5 giai đoạn** (Trứng → Sơ Sinh → Thiếu Niên → Trưởng Thành → Tối Thượng), mở khóa thêm các ô trang bị và buff thụ động **+5% đến +15% EXP Điểm danh**.
- **Cửa hàng & Tủ đồ:** Có nút **Xem trước** vật phẩm trước khi mua và trang phục được vẽ **ôm khít dáng thân Pet**.

### 5. Rời Băng Tự Do (Không Bị Timeout / Cooldown)
- Vào **`[🏰 Hồ Sơ Băng Của Bạn]`** ➔ bấm nút **`[🚪 Rời Băng]`** màu đỏ (hoặc gõ `/clan leave`).
- Bot sẽ mở hộp thoại xác nhận 2 lớp, tự động gỡ hậu tố Lửa Streak (nếu đang bật) và hoàn toàn không phạt cooldown khi chuyển băng.

---

## 🏰 PHẦN 2: DÀNH CHO CHỦ BĂNG (LEADER) & CÁN BỘ

### 1. Thành Lập Băng Mới: `/clan create`
- Gõ `/clan create`, một bảng nhập liệu (Modal) sẽ hiện lên:
  - **Tên băng:** 3 đến 25 ký tự (Ví dụ: *Hoàng Gia*).
  - **Tag viết tắt:** 2 đến 5 ký tự in hoa (Ví dụ: *HG*).
  - **Khẩu hiệu:** Phương châm hoặc slogan của nhóm.
- Sau khi gửi, bot sẽ tự động tạo Role riêng `[TAG] Tên Băng`, 1 **Kênh Chat riêng tư**, 1 **Kênh Nhật Ký riêng tư** và 1 **Kênh Voice công khai**, đồng thời cấp vai trò Chủ Băng cho bạn!

### 2. Thiết Lập & Tùy Biến Role Băng: `/clan setup-role` (hoặc nút 🛡️ trong `/clan hub`)
Chủ Băng có toàn quyền thiết lập Role cho clan:
- **🌈 Màu Gradient Chuyển Sắc 2 Màu:**
  - Chọn nhanh từ **8 dải Gradient cực đẹp có sẵn** (Sunset Fire, Cyberpunk Neon, Magic Violet, Emerald Forest, Dragon Flame, Golden Luxury, Deep Ocean, Dark Phantom).
  - Hoặc bấm nút **`[🌈 Nhập Màu Gradient]`** (hoặc gõ `/clan set-gradient start_hex:#... end_hex:#...`) để tùy chọn 2 màu bạn thích.
  - 💎 *Lưu ý về Server Boost:* Nếu Server của bạn có Server Boost hỗ trợ đổi màu Gradient, role sẽ chuyển màu tuyệt đẹp trên danh sách thành viên. Nếu Server chưa có Boost, bot sẽ **tự động fallback sang màu đơn sắc chính** mà không gây lỗi!
- **🎨 Bảng Màu Đơn Sắc:** Chọn nhanh 12 màu có sẵn hoặc bấm **`[🎨 Nhập Màu Đơn]`** để gõ mã Hex tùy ý.
- **✏️ Đổi Tên Hiển Thị Role:** Tùy chỉnh tên role hiển thị trên server.
- **📌 Tách Nhóm Thành Viên (Hoist):** 1-click Bật/Tắt hiển thị thành viên clan thành một nhóm riêng biệt trên danh sách online server.
- **🔔 Cho Phép Tag (@mention):** 1-click Bật/Tắt cho phép mọi người tag role.
- **🔗 Liên Kết Role Có Sẵn:** Chọn một Role an toàn đã có sẵn trong Server để làm Role Clan (qua menu chọn Role hoặc gõ lệnh `/clan set-role @role`). *Lưu ý bảo mật: bot chặn các Role mang quyền quản trị/nhạy cảm, Role của băng khác, và chỉ Admin Server mới được gắn Role đang có người ngoài băng nắm giữ.*

### 3. Tải Lên Trực Tiếp Ảnh Logo, Banner & Icon Role
Không cần phải đi copy link ảnh trên mạng phức tạp, bạn có thể **tải trực tiếp file ảnh từ máy tính hoặc điện thoại**:
- **📸 Cách 1 — Trực tiếp qua Giao diện Bảng Điều Khiển:** Vào `/clan settings` (hoặc `/clan hub` ➔ `Cài Đặt Băng`) ➔ chọn **`Cập Nhật Logo & Banner`**:
  - Bấm **`[📤 Gửi Tệp Logo]`** hoặc **`[🎨 Gửi Tệp Banner]`** ➔ Kéo thả/chọn file ảnh gửi thẳng vào kênh chat trong **15 phút**.
  - Bot sẽ tự động chụp lấy ảnh, **xóa tin nhắn tải ảnh trong kênh để giữ sạch phòng chat** và cập nhật ngay lập tức!
  - Bấm **`[🔄 Về Mặc Định]`** nếu muốn chuyển lại về đồ họa Bát Giác & Cyber Gaming Canvas hoàng gia cực chất.
- **⚡ Cách 2 — Bằng Slash Command:**
  - **🖼️ Logo Băng:** `/clan upload-image loai:logo file:[chọn ảnh]` — Ảnh đại diện hiển thị ở góc hồ sơ băng.
  - **🎨 Banner Băng:** `/clan upload-image loai:banner file:[chọn ảnh]` — Ảnh bìa lớn trang trí hồ sơ băng.
  - **🌟 Icon Role Băng:** `/clan upload-image loai:role_icon file:[chọn ảnh]` — Gán Icon hiển thị ngay bên cạnh tên của toàn thể anh em trong server *(Yêu cầu Server Boost Cấp 2)*.

### 4. Bảng Cài Đặt Băng Tổng Thể: `/clan settings`
Mở bảng điều khiển tương tác (dành cho **Chủ Băng** hoặc **Quản Trị Viên Server**):
- **🛡️ Cài Đặt Role Băng:** Mở nhanh giao diện thiết lập role (Màu Gradient, màu đơn, đổi tên, tách nhóm hoist...).
- **🖼️ Cập Nhật Logo & Banner:** Mở Trung Tâm Tải Ảnh Trực Tiếp (gửi file ảnh, dán link hoặc quay về mặc định).
- **🚪 Chế Độ Tuyển Quân:**
  - *🟢 Mở Tự Do (OPEN):* Ai xin vào cũng được duyệt ngay lập tức.
  - *🟡 Cần Duyệt (APPROVAL - Mặc định):* Gửi đơn vào kênh chat để cán bộ bấm nút duyệt.
  - *🔒 Chỉ Nhận Lời Mời (INVITE_ONLY):* Khóa nộp đơn ngoài, chỉ cán bộ mời mới vào được.

### 5. Gửi Thư Thách Đấu Băng Đảng & Lập Kèo Game: `/clan party` (hoặc nút `⚔️ Thách Đấu / Tạo Kèo` trong `/clan hub`)
- **⚔️ Gửi Thư Thách Đấu (Giao hữu giữa các băng):**
  - Bấm **`[⚔️ Thách Đấu / Tạo Kèo]`** trong `/clan hub` (hoặc gõ `/clan party`) ➔ chọn **1 băng đối thủ cụ thể** hoặc chọn **📢 Gửi tới TẤT CẢ các băng trong server** *(tính năng gửi toàn server chỉ dành cho Chủ Băng / Phó Băng, giới hạn 12 giờ/lần để chống spam ping)* từ menu thả xuống.
  - Điền vào bảng popup: **Tựa Game Muốn Thách Đấu**, **Thể Thức & Quy Mô**, **Thời Gian Dự Kiến**, và **Nội Dung Thư Khiêu Chiến**.
  - Bot sẽ gửi Thư Thách Đấu kèm tag `@Role Băng Đối Thủ` sang kênh chat của băng nhận, kèm nút **`[⚔️ Chấp Nhận Thách Đấu]`** và **`[🛡️ Từ Chối Lịch Sự]`** để hai bên phản hồi trực tiếp!
- **🎮 Lập Kèo Nội Bộ Băng Mình (LFG):**
  - Chọn nút **`[🎮 Lập Kèo Nội Bộ Băng Mình]`** để rủ anh em trong băng lập team leo rank/custom.
  - Tin nhắn kèo có nút **`[⚔️ Tham Gia]`**, **`[🛡️ Dự Bị]`**, **`[🚪 Rút Lui]`**, **`[🔒 Chốt / Đóng Kèo]`** và bot tự động tag nhắc trước giờ thi đấu 10 phút!

### 6. Duyệt Đơn & Chào Đón Thành Viên Mới
- Khi có thành viên nộp đơn, bot sẽ gửi thẻ thông báo vào kênh chat riêng của băng.
- Cán bộ chỉ cần bấm nút **`[✅ Duyệt Đơn]`** hoặc **`[❌ Từ Chối]`** ngay trên tin nhắn.
- Sau khi duyệt thành công, bot sẽ gửi tin nhắn chào mừng kèm nút **`[🎉 Chào Mừng! 👋]`** để anh em trong băng bấm vào gửi lời chào đón đồng đội mới!

### 7. Bổ Nhiệm & Quản Lý Nhân Sự (Nút `[👥 Quản Lý Thành Viên]` Trong `/clan hub`)
Bạn không cần phải nhớ các câu lệnh slash command phức tạp, chỉ cần bấm **`[👥 Quản Lý Thành Viên]`** trong `/clan hub`:
- **➕ Mời thành viên mới:** Menu chọn người dùng Discord (User Picker) trực quan, chọn ai là bot tự động gửi lời mời kèm nút xác nhận thẳng vào **DM** của họ *(hoặc kênh công khai nếu họ khóa DM, hạn 15 phút)*.
- **📢 Đăng Tin Tuyển Thành Viên (`/clan-recruit` hoặc nút trong Hub / Quản lý thành viên):** Chủ Băng hoặc Cán Bộ nhập tựa game, yêu cầu & nội dung chiêu mộ qua Modal → Bot tự tạo Category `BOT CLAN` + kênh `#tuyen-thanh-vien` (nếu chưa có) và đăng bài tuyển kèm Logo, Banner, Khẩu hiệu cùng nút **`[📩 Xin Gia Nhập Băng]`** & **`[👥 Xem Thành Viên]`**.
- **⬆️ Thăng chức:** Bấm nút $\rightarrow$ Chọn thành viên từ menu thả xuống để thăng lên Cán Bộ hoặc Phó Băng.
- **⬇️ Giáng chức:** Bấm nút $\rightarrow$ Chọn cán bộ để hạ bậc chức vụ. *(Tối đa 2 Phó Băng và 4 Cán Bộ)*.
- **👢 Trục xuất:** Bấm nút $\rightarrow$ Chọn thành viên vi phạm $\rightarrow$ Nhập lý do trong popup để trục xuất (Bot sẽ gửi thông báo riêng qua DM kèm lý do cho thành viên, không phạt cooldown).
- **👑 Chuyển giao Chủ Băng:** Chỉ dành cho Chủ Băng, chọn người kế vị từ menu thả xuống và xác nhận an toàn 2 lớp.
- **💥 Giải Tán Băng:** Nút Giải Tán Băng (yêu cầu gõ chính xác tên băng trong Modal để xác nhận an toàn, tránh bấm nhầm).
*(Ngoài ra, bạn vẫn có thể dùng các lệnh `/clan invite`, `/clan promote`, `/clan demote`, `/clan kick`, `/clan transfer`, `/clan disband` nếu thích gõ lệnh)*.

### 8. Trao Danh Hiệu & Biệt Danh Nội Bộ: Trong `[👥 Quản Lý Thành Viên]`
- Cán Bộ, Phó Băng và Chủ Băng có thể trao tặng các danh hiệu/biệt danh độc đáo cho thành viên (Ví dụ: `Gánh Team 👑`, `Cú Đêm 🌙`, `Chúa Hề 🤡`, `Trùm Nấu Lẩu 🍲`...).
- **Cách dùng:** Mở `/clan hub` $\rightarrow$ bấm **`[👥 Quản Lý Thành Viên]`** $\rightarrow$ bấm **`[🎖️ Trao Danh Hiệu]`** $\rightarrow$ chọn thành viên từ menu thả xuống $\rightarrow$ nhập danh hiệu mong muốn (hoặc để trống để gỡ).
- Danh hiệu sẽ xuất hiện kiêu hãnh trên **Bảng thành viên (`/clan members`)** và khắc ghi trang trọng trên **Ảnh Nền Wallpaper Full HD** của băng!

### 9. Biên Niên Sử & Xuất Ảnh Nền Wallpaper Full HD (1920x1080)
- **📜 Cột Mốc Lịch Sử:** Bấm **`[📜 Cột Mốc Lịch Sử]`** trong `/clan hub` để xem dòng thời gian ghi dấu các sự kiện trọng đại của băng (ngày thành lập, các mốc thăng cấp).
- **🖼️ Xuất Ảnh Nền Desktop Full HD:** Vào **`[🏰 Hồ Sơ Băng Của Bạn]`** $\rightarrow$ bấm **`[🖼️ Ảnh Nền Băng]`** *(cooldown 45 giây/băng)*. Bot sẽ vẽ tự động tác phẩm Wallpaper 1920x1080 mang biểu tượng, chỉ số, danh sách nòng cốt, biên niên sử và **Linh Thú Trưởng Thành** của băng!

### 10. Đồ Họa Mặc Định Siêu Lộng Lẫy (Tự Động Kiến Tạo Bằng Discord Framework)
- **Không lo thiếu ảnh:** Nếu Chủ Băng chưa tải ảnh tùy chỉnh lên, bot **hoàn toàn không sử dụng ảnh stock mạng chung chung** mà sẽ tự động vẽ đồ họa nhận diện thương hiệu riêng cho băng bằng Canvas Engine:
  - 🛡️ **Default Clan Logo (512x512):** Khiên Bát Giác Hoàng Gia (Royal Octagon Shield) mạ vàng, hào quang đa tầng neon theo màu chủ đạo của băng, vương miện hoàng gia, Tag băng phát sáng 3D và các hạt sao lấp lánh (Sparkles).
  - 🚩 **Default Clan Banner (1200x420 Widescreen):** Phong cách Cyber Gaming hiện đại với ma trận tổ ong lục giác, vệt sáng năng lượng, 4 góc bo kim loại, huy hiệu vương miện, 4 khối thông số glassmorphism và thanh tiến độ cấp độ rực rỡ.
- **Nút Xem Banner Tiện Lợi:** Bấm nút **`[🚩 Xem Banner Băng]`** trong `/clan info` hoặc khi duyệt danh sách băng để chiêm ngưỡng tác phẩm đồ họa của băng bất cứ lúc nào!

---

## 👑 PHẦN 3: DÀNH CHO QUẢN TRỊ VIÊN SERVER (ADMIN)

### 1. Cơ Chế Tổ Chức Kênh & An Toàn Dữ Liệu Discord
- **Category `🏰 BĂNG ĐẢNG` (tự động mở rộng nếu server cực lớn):** Toàn bộ các băng được gom gọn trong 1 Category duy nhất *(khi server phát triển vượt 46 kênh gần chạm trần 50 kênh của Discord, bot tự động tạo Category nối tiếp `🏰 BĂNG ĐẢNG 2` mà không ảnh hưởng dữ liệu cũ)*. Mỗi băng sở hữu 3 kênh:
  1. **💬 Kênh Chat Riêng của băng** *(Riêng tư — chỉ thành viên băng mới nhìn thấy & nhắn tin, không sợ rối sidebar)*.
  2. **📜 Kênh Nhật Ký của băng (`📜・nhat-ky-...`)** *(Riêng tư — chỉ thành viên băng mới nhìn thấy; bot **tự động ghi nhận mọi hoạt động** của băng vào kênh này)*.
  3. **🔊 Kênh Voice của băng** *(Công khai/Public — mọi thành viên server đều có thể nhìn thấy và vào giao lưu)*.
- **Không tự tiện sửa/xóa kênh & tin nhắn:** Bot **tuyệt đối không tự ý sửa tên, thay đổi hay xóa bất kỳ kênh, role hoặc tin nhắn trò chuyện thông thường nào** của người dùng trên Discord *(chỉ tự động dọn tin nhắn gửi tệp ảnh trong luồng upload ảnh và các bảng điều khiển của bot để giữ sạch chat)*.
- **Tùy chỉnh thủ công (nếu muốn):** Dùng `/clan-admin setup` để chỉ định Category hoặc kênh Log server riêng theo ý bạn.

### 2. Phân Quyền Vai Trò Của Bot Trên Discord (RẤT QUAN TRỌNG)
Để bot có thể cấp role và quản lý kênh cho các thành viên:
1. Vào **Cài Đặt Máy Chủ (Server Settings)** $\rightarrow$ **Vai trò (Roles)**.
2. Tìm vai trò của Bot $\rightarrow$ **Kéo vai trò của Bot lên vị trí cao nhất** (hoặc cao hơn toàn bộ các Role Băng Đảng).
3. Đảm bảo vai trò Bot có quyền `Quản lý Vai trò (Manage Roles)` và `Quản lý Kênh (Manage Channels)`.

### 3. Chuẩn Hóa Tên Kênh Không Dấu & Cứu Hộ 1-Click: `/clan-admin sync`
- **Tên Kênh Tiếng Việt Không Dấu Chuẩn Discord:** Khi tạo mới băng, bot chuyển đổi tên băng thành slug không dấu gọn gàng (`💬・cho-dien`, `📜・nhat-ky-...`) thay vì để dấu gạch nối rời rạc.
- **Cứu Hộ An Toàn:** Khi Admin chạy lệnh `/clan-admin sync`, bot **tuyệt đối không tự ý sửa tên hay xóa các kênh đang tồn tại**; nếu ai đó lỡ tay xóa nhầm Role hoặc Kênh của một băng, bot sẽ **tự động tạo lại Role/Kênh bị thiếu** và đồng bộ lại thành viên chuẩn xác 100%!

### 4. Xóa Bắt Buộc Khi Băng Vi Phạm: `/clan-admin force-delete`
- Gõ `/clan-admin force-delete [tên_băng] [lý_do]`: Bot sẽ hiện nút xác nhận 2 lớp, sau đó xóa sạch Role, Kênh và dữ liệu của băng vi phạm, đồng thời lưu nhật ký xử lý vào kênh Log server.

### 5. Phân Quyền & Bộ Công Cụ Quản Lý Toàn Hệ Thống (Dành Riêng Cho Chủ Bot): `/bot-access`
- Gõ `/bot-access` để mở bảng điều khiển theo từng máy chủ:
  - **🟢 Bật Tất Cả (Mặc định):** Mọi thành viên trong server đều có thể sử dụng bot.
  - **🎯 Chọn Role Cụ Thể:** Chọn 1 hoặc nhiều Role từ menu thả xuống (có phân trang cho server đông role) — chỉ người có Role đó mới dùng được bot.
  - **🔴 Tắt Tất Cả:** Tạm khóa sử dụng bot với toàn bộ thành viên (riêng Chủ Bot luôn có quyền thao tác).
  - **👑 Quản Lý & Buff Hệ Thống:** Chọn bất kỳ băng nào để **Buff EXP Băng**, **Buff Pet & Xu**, **Đổi Chủng Loài & Stage Pet (1→5) kèm xem trước ảnh trực tiếp**, **Mở Full Tủ Đồ**, **Random Style**, **Sửa thông tin băng** hoặc **Xóa Pet / Xóa Băng**.

---

## 📈 PHẦN 4: BẢNG CẤP ĐỘ BĂNG (10 CẤP) & CÁCH KIẾM EXP

| Cấp Độ | EXP Yêu Cầu | Sĩ Số Tối Đa | Đặc Quyền Nổi Bật |
| :---: | :---: | :---: | :--- |
| **Cấp 1** | 0 EXP | 15 người | 1 Kênh Chat + 1 Nhật Ký + 1 Voice, màu Role, Logo/Banner/Ảnh Chào Mừng |
| **Cấp 2** | 1.500 EXP | 20 người | Tăng sĩ số tối đa lên 20 thành viên |
| **Cấp 3** | 5.000 EXP | 30 người | 🔥 **Tự động mở khóa Kênh Voice thứ 2** |
| **Cấp 4** | 12.000 EXP | 40 người | Tăng sĩ số lên 40 *(Icon Role tự động chèn từ Logo nếu Boost Lv.2)* |
| **Cấp 5** | 25.000 EXP | 55 người | Không giới hạn tạo kèo Party song song |
| **Cấp 6–9** | 45.000 → 180.000 | 70 → 130 người | Mở rộng quy mô băng hội cấp cao |
| **Cấp 10** | 260.000 EXP | 150 người | Đỉnh cao Thần Thoại — tối đa 150 thành viên |

### Bí Quyết Cày Cấp Băng Nhanh Nhất:
1. **Điểm danh mỗi ngày (`/clan checkin`):** +30 EXP/người, chuỗi 7 ngày thưởng thêm +50 EXP.
2. **Chat giao lưu trong kênh riêng:** +5 EXP mỗi tin nhắn (cooldown 60 giây chống spam) và tích lũy nhiệm vụ tuần.
3. **Treo Voice chơi game cùng nhau:** Cứ từ 2 thành viên cùng băng ngồi chung phòng Voice, mỗi 5 phút băng được cộng thẳng **+15 EXP**!
4. **Hoàn thành Nhiệm Vụ Tuần (`/clan quests`):** Nhận ngay **+300 đến +500 EXP** cho mỗi nhiệm vụ hoàn thành.
5. **🔥 Sự Kiện Đêm Lửa Trại Cuối Tuần (Weekend Clan Bonfire - x2 EXP):**
   - Diễn ra vào **Thứ Bảy & Chủ Nhật, từ 20:00 đến 23:00** (giờ Việt Nam).
   - Đúng 20:00, bot sẽ **tự động tag vai trò băng (`@Role Clan`)** trong kênh chat riêng của từng băng để hiệu triệu anh em tập hợp.
   - Trong suốt thời gian lửa trại, toàn bộ EXP nhận được từ **Chat và Voice Co-op đều được nhân đôi (x2)**!
   - Đến 23:00, bot sẽ gửi thông báo tổng kết khép lại đêm lửa trại. Đừng bỏ lỡ khung giờ vàng này để bứt phá bảng xếp hạng nhé!
