# Sổ chi tiêu (bản offline)
- `src/ui.html` giao diện, `src/local.js` lưu trữ trên máy, `android/` vỏ Android.
- `python3 build.py` tạo `dist/so-chi-tieu.apk` và `dist/web` (PWA, đặt lên bất kỳ host HTTPS nào).
- **Giữ kỹ `android/signing.keystore`** (mật khẩu `sochitieu`), đừng đưa lên nơi công khai. Mất tệp này thì không cập nhật đè lên app đã cài được; phải gỡ app, và gỡ là mất dữ liệu.
- Mỗi lần ra bản mới, tăng `android:versionCode` trong `android/AndroidManifest.xml`.
