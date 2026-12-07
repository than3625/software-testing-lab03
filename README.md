# EduParking — Automated Unit Testing & Regression Lab

Bộ kiểm thử tự động (Unit Testing), phân tích độ phủ mã nguồn (Code Coverage), kiểm thử hồi quy (Regression Testing) và kiểm thử đột biến (Mutation Testing) bằng `pytest` cho hệ thống quản lý bãi giữ xe **EduParking**.

---

## 1. Cấu trúc thư mục dự án

```text
├── parking_app.py           # Mã nguồn ứng dụng EduParking phiên bản đã sửa lỗi (v2)
├── parking_app_v1.py        # Bản lưu mã nguồn gốc chứa 4 lỗi nghiệp vụ (v1)
├── test_functions.py        # Unit test cho các hàm độc lập (REQ-01 → REQ-05)
├── test_parking_lot.py      # Unit test có trạng thái cho lớp ParkingLot (REQ-06 → REQ-12)
├── test_report.py           # Module tự động chạy pytest, tính coverage và xuất báo cáo
├── reports/
│   ├── v1/                  # Kết quả thực thi, biểu đồ & HTML report trên bản v1
│   └── v2/                  # Kết quả thực thi, biểu đồ & HTML report sau khi sửa (v2)
├── STLab03_EduParking.ipynb # Google Colab Notebook đã thực thi đầy đủ các bước
├── .gitignore               # Loại bỏ các tệp tạm (__pycache__, .pytest_cache, .coverage)
└── README.md                # Tài liệu mô tả dự án
```

---

## 2. Phạm vi kiểm thử (Requirements Coverage)

Bộ kiểm thử gồm **46 test cases** (`positive`, `negative`, `edge`) bao phủ **100% (12/12)** yêu cầu nghiệp vụ:

| Nhóm kiểm thử | File test | Phạm vi yêu cầu | Số lượng test |
| :--- | :--- | :--- | :---: |
| **Pure Functions** | `test_functions.py` | `REQ-01` (Biển số), `REQ-02` (Giờ gửi), `REQ-03` (Phí xe máy), `REQ-04` (Phí ô tô), `REQ-05` (Tỷ lệ lấp đầy) | 29 |
| **Stateful Class** | `test_parking_lot.py` | `REQ-06` (Điều kiện vào), `REQ-07` (Check-in), `REQ-08` (Bãi đầy), `REQ-09` (Trùng xe), `REQ-10` (Check-out), `REQ-11` (Xe không trong bãi), `REQ-12` (Mất vé) | 17 |

---

## 3. Tóm tắt lỗi phát hiện & Kết quả Hồi quy (`v1` vs `v2`)

### Các lỗi phát hiện trên `EduParking v1`
1. **DEF-01 (`REQ-02`, kéo theo `REQ-10`):** Hàm `parked_hours` dùng `minutes // 60 + 1` khiến thời gian gửi đúng `60` phút bị làm tròn sai thành `2` giờ.
2. **DEF-02 (`REQ-06`):** Phương thức `can_enter` dùng điều kiện `<= DEBT_LIMIT`, cho phép xe có mức nợ đúng `100.000đ` vẫn được vào bãi.
3. **DEF-03 (`REQ-09`):** Phương thức `check_in` tăng `self.occupied += 1` trước khi kiểm tra trùng biển số trong bãi (`ALREADY_INSIDE`).
4. **DEF-04 (`REQ-12`):** Phương thức `check_out` cộng dồn `self.revenue += fee` trước khi cộng khoản phụ thu mất vé `50.000đ`.

### Đối chiếu chỉ số trước và sau khi sửa lỗi

| Chỉ số đánh giá | EduParking v1 | EduParking v2 |
| :--- | :---: | :---: |
| **Executed** | 46 | 46 |
| **PASS** | 40 | **46** |
| **FAIL** | 6 | **0** |
| **BLOCKED** | 0 | **0** |
| **Pass Rate (%)** | 87.0% | **100.0%** |
| **REQ Covered** | 12/12 | **12/12** |
| **Line Coverage (%)** | 100.0% | **100.0%** |
| **Branch Coverage (%)** | 100.0% | **100.0%** |
| **Mutation Score** | — | **100.0% (5/5 killed)** |

---

## 4. Hướng dẫn cài đặt và chạy kiểm thử

### Cài đặt thư viện cần thiết
```bash
pip install pytest pytest-cov pytest-html pandas matplotlib
```

### Chạy toàn bộ bộ test với `pytest`
```bash
pytest -v test_functions.py test_parking_lot.py
```

### Chạy kiểm thử kèm đo độ phủ mã nguồn (Line & Branch Coverage)
```bash
pytest -v --cov=parking_app --cov-branch --cov-report=term-missing test_functions.py test_parking_lot.py
```