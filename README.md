# Việt Gigs 💛

**Trang của mình / Our page:** https://vgigs.github.io/contact/

[Tiếng Việt](#tiếng-việt) · [English](#english)

---

## Tiếng Việt

Thông tin của mọi người nằm trong **một tập tin**: [contacts.csv](contacts.csv). Bạn sửa ở đó, khoảng 2 phút sau trang web tự cập nhật: tên, nút bấm, mã QR và thẻ liên lạc. Bạn không cần biết lập trình.

**Đừng lo làm hỏng.** Nếu có lỗi mà hệ thống nhận ra, trang cũ vẫn còn nguyên. Bản cũ cũng được giữ lại.

**Trước khi bắt đầu:** đăng nhập GitHub. Dùng máy tính sẽ dễ hơn điện thoại.

### ✏️ Sửa thông tin

1. Mở [contacts.csv](contacts.csv).
2. Bấm **hình cây bút** ở góc phải phía trên.
3. Sửa. Mỗi người **một dòng**. **Đừng sửa dòng đầu tiên** (tên các cột).
4. Bấm nút xanh **Commit changes**, rồi bấm **Commit changes** một lần nữa.

Thứ tự các dòng là thứ tự trên trang. Dòng `Việt Gigs` là thẻ lớn. Tên trong `fn` cũng là tên tập tin thẻ và tên hình.

| Cột | Ghi gì |
|---|---|
| `fn` | Tên đầy đủ, có dấu |
| `active` | `true` = hiện, `false` = ẩn |
| `last`, `first` | Họ, tên |
| `org`, `title` | Tổ chức, vai trò |
| `phone1`, `phone2`, `phone3` | Số điện thoại, ví dụ `+17145551234` |
| `email1`, `email2`, `email3` | Email, mỗi ô một địa chỉ |
| `tagline` | Dòng chữ nhỏ dưới vai trò |
| `website` | Trang web, ví dụ `https://example.com` |

- Trước số hoặc email có thể ghi loại: `cell:` (di động), `home:` (nhà), `work:` (cơ quan).
- `phone2`, `phone3`, `email2`, `email3` nằm ở **cuối dòng**. Không có thì để trống, giữ các dấu phẩy.
- Nút Gọi và Email trên trang dùng `phone1` và `email1`. Thẻ lưu vào điện thoại có đủ tất cả.
- Nếu trong ô có dấu phẩy, đặt cả ô trong ngoặc kép: `"Vui, khỏe"`.
- `Việt Gigs` và `Chiêu Phương` luôn hiện. Đừng đổi tên hai dòng này.

### ➕ Thêm hoặc bớt người

**Thêm:** thêm một dòng ở cuối, ví dụ:

```
Lan Anh,true,,Lan Anh,Việt Gigs,,+17145551234,work:lananh@example.com,,,,,,
```

**Tạm ẩn:** đổi `true` thành `false`. **Bớt hẳn:** xóa dòng đó và hình của họ.

### 📷 Đổi hình

1. **Đổi tên hình** đúng như cột `fn`, ví dụ `Quế Phượng.jpg`. Hình iPhone thì giữ đuôi `.heic`.
2. Mở thư mục [images](images).
3. Nếu người đó đã có hình với đuôi khác, xóa hình cũ trước.
4. Bấm **Add file**, chọn **Upload files**, kéo hình vào.
5. Bấm nút xanh **Commit changes**.

Hình sẽ được tự động cắt quanh khuôn mặt. Đẹp nhất là hình một người, nhìn thẳng, rõ mặt.

### 💬 Đổi câu khẩu hiệu

Mở [motto.txt](motto.txt) và bấm hình cây bút. Dòng đầu là tiếng Việt, dòng thứ hai là tiếng Anh. Chỉ hai dòng thôi nhé.

### ✅ Xem đã xong chưa

Mở [trang Actions](../../actions) và nhìn dòng trên cùng:

- 🟡 **Chấm vàng:** đang làm, chờ khoảng 2 phút.
- ✅ **Dấu xanh:** xong rồi! Mở trang web và tải lại.
- ❌ **Dấu đỏ:** có lỗi. Trang cũ vẫn còn. Bấm vào đó để xem dòng nào cần sửa. Nếu lỗi không nhắc tới tập tin nào của bạn, bấm **Re-run jobs** để chạy lại.

### ↩️ Lỡ sửa sai?

Mở tập tin đó, bấm **History** để xem bản cũ, rồi sửa lại cho giống. Hoặc nhắn Kỳ Anh giúp.

### ⚠️ Xin nhớ

- Trang web đã yêu cầu các công cụ tìm kiếm (như Google) không liệt kê. Nhưng **kho GitHub này vẫn công khai**, nên đừng coi là bí mật.
- **Mọi thứ ở đây đều công khai**, kể cả dòng `false`, bản cũ và hình gốc. Đừng để địa chỉ nhà hay thông tin riêng tư.
- Hỏi ý người đó trước khi đăng hình hoặc số điện thoại của họ.
- Đừng sửa thư mục `_build`.

---

## English

Everyone's details are in **one file**: [contacts.csv](contacts.csv). Edit it, and about 2 minutes later the web page updates itself: names, buttons, QR codes and contact cards. No coding needed.

**Don't worry about breaking it.** If the system spots a mistake, the old page stays up. Older versions are kept too.

**Before you start:** sign in to GitHub. A computer is easier than a phone.

### ✏️ Change details

1. Open [contacts.csv](contacts.csv).
2. Click the **pencil** at the top right.
3. Make your change. Each person is **one line**. **Do not change the first line** (the column names).
4. Click the green **Commit changes** button, then **Commit changes** once more.

The order of the lines is the order on the page. The `Việt Gigs` line is the big card. The `fn` name is also the name of the card file and the photo.

| Column | What to write |
|---|---|
| `fn` | Full name |
| `active` | `true` = shown, `false` = hidden |
| `last`, `first` | Family name, given name |
| `org`, `title` | Organization, role |
| `phone1`, `phone2`, `phone3` | Phone numbers, like `+17145551234` |
| `email1`, `email2`, `email3` | Emails, one per box |
| `tagline` | The small line under the role |
| `website` | Web address, like `https://example.com` |

- You may put a type before a phone or email: `cell:`, `home:`, `work:`.
- `phone2`, `phone3`, `email2`, `email3` are at the **end of the line**. Leave them empty if unused, but keep the commas.
- The Call and Email buttons on the page use `phone1` and `email1`. The saved contact gets all of them.
- If a box contains a comma, put the whole box in double quotes: `"Fun, healthy"`.
- `Việt Gigs` and `Chiêu Phương` are always shown. Don't rename those two.

### ➕ Add or remove someone

**Add:** add a line at the bottom, for example:

```
Lan Anh,true,,Lan Anh,Việt Gigs,,+17145551234,work:lananh@example.com,,,,,,
```

**Hide for now:** change `true` to `false`. **Remove:** delete the line and their photo.

### 📷 Change a photo

1. **Rename the photo** exactly like the `fn` column, for example `Quế Phượng.jpg`. For iPhone photos, keep the `.heic` ending.
2. Open the [images](images) folder.
3. If that person already has a photo with a different ending, delete the old one first.
4. Click **Add file**, choose **Upload files**, and drag the photo in.
5. Click the green **Commit changes** button.

The photo is cropped around the face automatically. One person, facing the camera, works best.

### 💬 Change the motto

Open [motto.txt](motto.txt) and click the pencil. The first line is Vietnamese, the second is English. Two lines only.

### ✅ Check that it worked

Open the [Actions page](../../actions) and look at the top line:

- 🟡 **Yellow dot:** still working. Wait about 2 minutes.
- ✅ **Green check:** done! Open the web page and refresh it.
- ❌ **Red X:** there's a mistake. The old page is still up. Click it to see which line to fix. If the message doesn't mention one of your files, click **Re-run jobs** to try again.

### ↩️ Made a mistake?

Open the file, click **History** to see the older version, and change it back to match. Or message Kỳ Anh for help.

### ⚠️ Please remember

- The web page asks search engines (like Google) not to list it. But **this GitHub project is still public**, so do not treat it as secret.
- **Everything here is public**, including `false` lines, older versions and original photos. Don't add home addresses or anything private.
- Ask people before posting their photo or phone number.
- Leave the `_build` folder alone.
