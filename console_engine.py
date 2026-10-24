import json, time, hashlib, os

print("=" * 80)
print("🖥️ [CONSOLE ANDON ENGINE THỨC TỈNH] Bảng điều khiển trực quan nhà máy sẵn sàng.")
print("=" * 80)

def render_andon_board(capsule_state):
    print("\n" + "═" * 70)
    print("         🏭 MÀN HÌNH ANDON TRUNG TÂM - BĂNG CHUYỀN BODHI")
    print("═" * 70)
    stations = ["clean", "open", "tag", "verify", "storage", "choice", "investigation", "medicine", "cover", "on", "review", "testing", "release"]
    current = capsule_state.get("current_station", "clean")
    status = capsule_state.get("status", "RUNNING")
    
    for idx, st in enumerate(stations, 1):
        icon = "⚪ [Chờ]"
        if st == current:
            icon = "🔴 [ĐANG CHẠY]" if status == "RUNNING" else "⚠️ [KẸT LỖI]"
        elif stations.index(st) < stations.index(current):
            icon = "🟢 [ĐÃ XONG]"
        print(f"  [{idx:02d}] Trạm {st:<15} ──► {icon}")
    print("═" * 70)
    print(f"📌 Thông điệp Khay Phôi: {capsule_state.get('message', 'Đang luân chuyển bình thường.')}")
    print("═" * 70)

# Mô phỏng hiển thị trạng thái mẫu
sample_state = {"current_station": "open", "status": "RUNNING", "message": "Đang mổ xẻ 5 tầng repo retina"}
render_andon_board(sample_state)
