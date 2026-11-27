# Phân Tích Chi Tiêu Công & Mua Sắm Đô Thị Thành Phố Boulder
## Boulder City Public Expenditure & Procurement Analysis

**Môn học:** Lập trình cho Khoa học Dữ liệu (CSC17104)  
**Trường:** Đại học Khoa học Tự nhiên – ĐHQG-HCM (HCMUS / ITUS)  
**Học kỳ:** HK1, Năm học 2026–2027  

---

## 1. Giới Thiệu & Mục Tiêu Dự Án (Project Overview)

Chi tiêu công và mua sắm đô thị (Public Procurement & Accounts Payable) là bức tranh phản ánh trực tiếp và minh bạch nhất về cách một chính quyền vận hành ngân sách từ tiền thuế của người dân.

Dự án này thực hiện một chu trình Khoa học Dữ liệu hoàn chỉnh (End-to-End Data Science Pipeline) trên bộ dữ liệu chi trả công nợ thực tế của chính quyền **Thành phố Boulder, bang Colorado, Hoa Kỳ**. Thông qua phân tích khám phá (EDA), kiểm định thống kê chuyên sâu và xây dựng mô hình Học máy (Machine Learning), dự án tập trung giải quyết 4 nhóm bài toán cốt lõi:
- Đo lường mức độ tập trung nhà thầu (Pareto, HHI, Bootstrap CI, CLES) và kiểm chứng độ vững thứ hạng chi tiêu giữa các phòng ban khi kiểm soát ngoại lai và cỡ mẫu.
- Kiểm định giả thuyết dồn giải ngân cuối tháng và phân rã cơ cấu chi tiêu Hạ tầng – An sinh qua lăng kính `General Fund` và `Other Funds`.
- Kiểm toán cơ chế thiếu dữ liệu hệ thống của `484` dòng khuyết phòng ban (`Unassigned`) trong sổ cái ERP và định lượng sai lệch nếu dùng `dropna()`.
- Xây dựng pipeline Học máy không rò rỉ dữ liệu (`Temporal Split` + `TimeSeriesSplit`) dự đoán sớm các hóa đơn mua sắm giá trị lớn (`>= $10,000`) phục vụ kiểm toán chủ động.

---

## 2. Thông Tin Nhóm & Phân Công Nhiệm Vụ (Team & Task Breakdown)

Nhóm gồm **3 thành viên**, mỗi thành viên đảm nhiệm chính **2 câu hỏi nghiên cứu** (đáp ứng đầy đủ các tiêu chí chiều sâu D2–D6 và bài toán Machine Learning):

| Thành viên | MSSV | Notebook / Mã nguồn phụ trách | Câu hỏi đảm nhiệm (Owner) | Đóng góp & Trách nhiệm chính |
| :--- | :---: | :--- | :--- | :--- |
| **Nguyễn Minh Hiếu Nhân** | `24120399` | `notebooks/02_analysis_1.ipynb` | **Q1** (`D3, D5, D6`)<br>**Q2** (`D4, D6`) | • Phân tích mức độ tập trung nhà thầu (Pareto 80/20, HHI, Mann-Whitney U, Bootstrap CI, CLES).<br>• Kiểm chứng độ vững thứ hạng phòng ban qua Tổng thô, Trimmed Sum (`Top 1%`), Trung vị và kiểm soát cỡ mẫu (`n >= 100`). |
| **Dương Phan Minh Trí** | `24120470` | `notebooks/02_analysis_2.ipynb`<br>`src/act2_utils.py`<br>`tests/test_act2_utils.py` | **Q3** (`D2, D3, D4, D5, D6`)<br>**Q4** (`D3, D4, D5, D6`) | • Kiểm định nhịp điệu giải ngân `5` ngày cuối tháng, kiểm soát biến nhiễu theo phòng ban và `4` kịch bản độ vững.<br>• Phân rã cơ cấu chi Hạ tầng vs An sinh qua `General Fund` và `Other Funds`, kiểm định nhạy cảm `2` khối / `3` khối và hoán đổi `Parks`.<br>• Module hóa hàm phân tích tái sử dụng và viết unit tests. |
| **Trương Huệ Trí** | `24120472` | `notebooks/01_collection_exploration.ipynb`<br>`notebooks/02_analysis_3.ipynb`<br>`notebooks/03_ml_question.ipynb` | **EDA**<br>**Q5** (`D2, D3, D5`)<br>**Q6** (`ML`) | • Thu thập dữ liệu, kiểm định chất lượng và khám phá toàn diện sổ cái (EDA).<br>• Kiểm toán `484` dòng `Unassigned` khuyết đồng thời `7` cột kế toán ERP và định lượng thiên lệch `dropna()`.<br>• Xây dựng pipeline ML dự đoán hóa đơn giá trị lớn (`>= $10,000`) với tách thời gian chặt và phân tích lỗi. |

---

## 3. Dữ Liệu Nghiên Cứu (Dataset Information)

### 3.1. Nguồn Gốc & Thu Thập Dữ Liệu
- **Chủ thể (Subject):** Dữ liệu chi trả công nợ và mua sắm công của chính quyền Thành phố Boulder, bang Colorado, Hoa Kỳ. Phản ánh chi tiết từng dòng hóa đơn (line-item) thanh toán cho nhà thầu/nhà cung ứng bên ngoài.
- **Nguồn dữ liệu (Source):** [City of Boulder Open Data - Accounts Payable Current](https://open-data.bouldercolorado.gov/datasets/Boulder::accounts-payable-current/about).
- **Ngày phát hành:** 04/02/2025 | **Ngày trích xuất dữ liệu:** 28/10/2026.
- **Quy mô dữ liệu thô:** **35,251 dòng** và **13 cột** (định dạng CSV, dung lượng ~6.5 MB).
- **Giấy phép (License):** **CC0 1.0 Universal (Public Domain Dedication)** — Dữ liệu thuộc phạm vi công cộng, cho phép tự do khai thác, phân tích và công bố phục vụ nghiên cứu và giáo dục.
- **Phương pháp thu thập:** Dữ liệu hành chính thứ cấp (Secondary Administrative Data) được trích xuất trực tiếp từ Hệ thống Quản trị Doanh nghiệp / Kế toán nội bộ (ERP) của Phòng Tài chính thành phố Boulder.

### 3.2. Giới Hạn & Thiên Lệch Dữ Liệu (Limitations & Biases)
1. **Thiên lệch địa lý (Geographic Bias):** Dữ liệu chỉ phản ánh cơ cấu hoạt động của một đô thị đặc thù (Boulder, Colorado), không khái quát hóa cho toàn bộ các bang hay nước Mỹ.
2. **Phạm vi chi phí (Scope Limitation):** Chỉ bao gồm chi trả cho bên thứ ba (Accounts Payable), không bao gồm chi phí chi trả lương trực tiếp cho đội ngũ công chức nội bộ (Payroll được bảo mật theo quy định pháp lý).
3. **Đặc thù kế toán (Accounting Mechanics):** Chứa các dòng giao dịch có giá trị âm (`transaction_amount < 0`) do các nghiệp vụ giảm trừ công nợ, hoàn trả hàng hóa hoặc chứng từ ghi có (Credit Memo).
4. **Không có mã hóa đơn duy nhất (No Unique Invoice ID):** Bản ghi ở cấp độ dòng chi tiết sản phẩm/dịch vụ nên xuất hiện nhiều dòng trùng lặp về mặt nghiệp vụ đối với các đơn hàng gồm nhiều hạng mục giống nhau.

### 3.3. Tuyên Bố Về Các Nghiên Cứu Công Khai Trước Đó (Declaration of Existing Work)
Bộ dữ liệu được tải trực tiếp từ cổng dữ liệu mở của chính quyền Thành phố Boulder. Tại thời điểm thực hiện đề tài, chưa có notebook công khai nào trên Kaggle hoặc GitHub thực hiện các phân tích chuyên sâu về kinh tế lượng, kiểm định giả thuyết và mô hình hóa danh mục chi tiêu như đồ án này. Toàn bộ câu hỏi nghiên cứu, phương pháp xử lý và mã nguồn đều do nhóm tự xây dựng từ đầu.

---

## 4. Danh Sách 6 Câu Hỏi Nghiên Cứu (Research Questions)

Các câu hỏi được thiết kế bám sát yêu cầu chiều sâu (`D2–D6` và bài toán `ML`) của đề cương đồ án, thống nhất chính sách phạm vi dữ liệu theo bản chất từng bài toán:

| STT | Câu hỏi nghiên cứu | Phụ trách | Phạm vi dữ liệu | Tiêu chí chiều sâu | Notebook |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **Q1** | **Mức độ tập trung nhà thầu:** Chi tiêu công năm 2025 tập trung vào nhóm nhà thầu lớn đến mức nào theo Pareto 80/20 và chỉ số HHI? Quy mô từng hóa đơn của nhóm Top `5%` nhà thầu khác biệt ra sao so với `95%` còn lại? | Nguyễn Minh Hiếu Nhân | Trọn năm `2025` (`33,601` dòng) | `D3, D5, D6` | `02_analysis_1.ipynb` |
| **Q2** | **Độ vững thứ hạng phòng ban:** Thứ hạng chi tiêu của các phòng ban năm 2025 có bền vững khi chuyển từ Tổng chi thô sang Tổng cắt tỉa Top `1%` (Trimmed Sum), Trung vị (Median) và khi kiểm soát cỡ mẫu (`n >= 100`)? | Nguyễn Minh Hiếu Nhân | Trọn năm `2025` (`33,601` dòng) | `D4, D6` | `02_analysis_1.ipynb` |
| **Q3** | **Nhịp điệu giải ngân cuối tháng:** Chi tiêu công năm 2025 có dồn vào `5` ngày cuối tháng hay không? Hiệu ứng này có giữ vững qua các kịch bản độ vững (loại tháng 12, cắt ngoại lai, bỏ Credit Memo) và đồng nhất trên `13` phòng ban? | Dương Phan Minh Trí | Trọn năm `2025` (`33,601` dòng) | `D2, D3, D4, D5, D6` | `02_analysis_2.ipynb` |
| **Q4** | **Cơ cấu Hạ tầng vs An sinh qua lăng kính nguồn quỹ:** Khoảng cách chi tiêu lớn giữa khối Hạ tầng và khối An sinh năm 2025 đến từ ngân sách chung (`General Fund`) hay các quỹ chuyên biệt (`Other Funds`), và kết luận nhạy cảm thế nào khi mở rộng sang mô hình `3` khối hoặc hoán đổi `Parks`? | Dương Phan Minh Trí | Trọn năm `2025` (`33,601` dòng) | `D3, D4, D5, D6` | `02_analysis_2.ipynb` |
| **Q5** | **Kiểm toán `484` dòng `Unassigned`:** Các bản ghi khuyết tên phòng ban trên toàn sổ cái có phải dữ liệu lỗi ngẫu nhiên không? Cơ chế hạch toán đằng sau là gì và việc xóa bỏ (`dropna()`) gây sai lệch định lượng thế nào đến các danh mục chi tiêu? | Trương Huệ Trí | Toàn sổ cái (`35,251` dòng) | `D2, D3, D5` | `02_analysis_3.ipynb` |
| **Q6** | **Dự đoán hóa đơn giá trị lớn (Machine Learning):** Có thể dự đoán sớm một dòng hóa đơn mua sắm có giá trị lớn (`>= $10,000`) chỉ từ ngữ cảnh kế toán – thời gian (phòng ban, quỹ, danh mục, nhà thầu, thời điểm) theo tách thời gian chặt mà không rò rỉ dữ liệu hay không? | Trương Huệ Trí | Giai đoạn `2025–2026` (`33,859` dòng) | `ML` | `03_ml_question.ipynb` |

---

## 5. Cấu Trúc Thư Mục Dự Án (Repository Structure)

```text
public-expenditure-analysis/
├── README.md                                  # Báo cáo tổng quan dự án, phân công & phát hiện chính
├── CONTRIBUTING.md                            # Quy chế làm việc nhóm, Git flow & chuẩn bị Q&A
├── environment.yml                            # File cấu hình môi trường Conda tái lập (pfds-boulder)
├── LLM_USAGE.md                               # Nhật ký sử dụng công cụ AI minh bạch
├── slides.pdf                                 # Slide thuyết trình bảo vệ đồ án
├── data/
│   ├── raw/
│   │   └── Accounts_Payable_Current.csv       # Dữ liệu gốc từ City of Boulder Open Data (35,251 dòng)
│   └── processed/                             # Thư mục lưu dữ liệu trung gian (nếu xuất)
├── src/
│   └── act2_utils.py                          # Module Python tái sử dụng cho Q3 & Q4 (Bootstrap, kiểm định)
├── tests/
│   └── test_act2_utils.py                     # Unit tests kiểm chứng các hàm tính toán trong src/act2_utils.py
└── notebooks/
    ├── 01_collection_exploration.ipynb        # Thu thập dữ liệu, EDA toàn sổ cái & kế hoạch làm sạch
    ├── 02_analysis_1.ipynb                    # Phân tích Q1 & Q2 (Tập trung nhà thầu & Độ vững thứ hạng)
    ├── 02_analysis_2.ipynb                    # Phân tích Q3 & Q4 (Giải ngân cuối tháng & Hạ tầng vs An sinh)
    ├── 02_analysis_3.ipynb                    # Phân tích Q5 (Kiểm toán 484 dòng Unassigned & tác động dropna)
    └── 03_ml_question.ipynb                   # Bài toán Machine Learning Q6 (Dự đoán hóa đơn >= $10,000)
```

---

## 6. Hướng Dẫn Tái Lập Môi Trường & Chạy Dự Án (How to Reproduce)

Dự án được thiết kế để có thể tái lập kết quả 100% trên môi trường Linux/macOS/Windows thông qua Conda.

### Bước 1: Khởi tạo môi trường Conda
```bash
# Clone repository
git clone https://github.com/ITUSaccident21/public-expenditure-analysis.git
cd public-expenditure-analysis

# Tạo môi trường từ file cấu hình
conda env create -f environment.yml

# Kích hoạt môi trường
conda activate pfds-boulder
```

### Bước 2: Kiểm tra dữ liệu thô
Đảm bảo file dữ liệu thô `Accounts_Payable_Current.csv` đã nằm trong thư mục `data/raw/`.  
*(Nếu chưa có, tải trực tiếp từ [City of Boulder Open Data](https://open-data.bouldercolorado.gov/datasets/Boulder::accounts-payable-current/about) và đặt vào `data/raw/Accounts_Payable_Current.csv`).*

### Bước 3: Chạy Unit Tests kiểm chứng module `src/`
```bash
python3 tests/test_act2_utils.py
```

### Bước 4: Thực thi các Notebook theo đúng thứ tự
Chạy lần lượt 5 notebook trong thư mục `notebooks/` (`Kernel -> Restart & Run All`) để tái lập toàn bộ kết quả phân tích và mô hình:
1. `notebooks/01_collection_exploration.ipynb`: Khám phá dữ liệu, kiểm định chất lượng, phân tích thiếu dữ liệu và kế hoạch làm sạch.
2. `notebooks/02_analysis_1.ipynb`: Phân tích **Q1** (Tập trung nhà thầu) và **Q2** (Độ vững thứ hạng phòng ban).
3. `notebooks/02_analysis_2.ipynb`: Phân tích **Q3** (Nhịp điệu giải ngân cuối tháng) và **Q4** (Hạ tầng vs An sinh qua `General Fund` & `Other Funds`).
4. `notebooks/02_analysis_3.ipynb`: Phân tích **Q5** (Kiểm toán `484` dòng `Unassigned` và tác động của `dropna()`).
5. `notebooks/03_ml_question.ipynb`: Bài toán Machine Learning **Q6** (Dự đoán hóa đơn `>= $10,000`, `TimeSeriesSplit` CV, đánh giá tập Test và giải thích mô hình).

---

## 7. Các Phát Hiện Chính (Key Findings)

1. **Q1 — Tập trung chi tiêu cao nhưng không độc quyền (`2025`, `33,601` dòng, `$312.70M`):** Chỉ `4.75%` (`109/2,296`) nhà thầu nắm `80.07%` tổng chi (`Top 5%` = `80.66%`), nhưng chỉ số `HHI = 220.70` (thấp hơn rất nhiều ngưỡng độc quyền `1,500`). Ở cấp từng hóa đơn, trung vị giữa nhóm Top `5%` và `95%` còn lại là `$640.76` so với `$336.56` (`CLES = 0.5566`).
2. **Q2 — Thứ hạng phòng ban vững trước ngoại lai nhưng đảo chiều mạnh theo trung vị (`2025`):** Top 3 tổng chi (`Utilities` `$85.54M`, `Facilities and Fleet` `$81.37M`, `Transportation and Mobility` `$40.38M`) giữ vững vị trí khi cắt Top `1%` (`> $143,740.11`), nhưng tụt hạng mạnh ở trung vị (`#10`, `#21`, `#24`) do tần suất hóa đơn vận hành nhỏ lẻ cao (`48.28%` tổng số dòng). Khi lọc kiểm soát cỡ mẫu `n >= 100`, `Innovation and Technology` dẫn đầu về trung vị (`$3,000.00`).
3. **Q3 — Hiệu ứng giải ngân cuối tháng có thật ở mức tổng hợp nhưng phân hóa mạnh theo phòng ban (`2025`):** `5` ngày cuối tháng chiếm `16.44%` số ngày lịch nhưng thu hút `22.37%` tổng chi (`+5.93` điểm %), trung vị tăng `+$218.97` (`95% CI [+$138.36, +$283.92]`), giữ dấu dương qua `4` kịch bản độ vững và không dồn vào tháng 12 (`7.59%` tổng tiền). Tuy nhiên hiệu ứng trên từng hóa đơn ở mức nhẹ (`CLES = 0.561`) và phân hóa mạnh qua `13` phòng ban (`5` dương, `7` khoảng tin cậy bao trùm `0`, `1` âm là `Climate Initiatives`).
4. **Q4 — Chênh lệch Hạ tầng và An sinh đến từ quỹ chuyên biệt, không phải `General Fund` (`2025`):** Chênh lệch `+$169.46M` (`84.57%` vs `15.43%`) giữa Hạ tầng và An sinh đến `102.46%` (`+$173.62M`) từ các quỹ chuyên biệt (`Other Funds`). Ngược lại, trong `General Fund` (`$12.31M` của `7` sở), An sinh cao hơn `$4.16M` (`66.91%` khi so `2` khối; giảm về `34.64%` đứng hạng 2 sau An ninh–Hành chính `48.23%` ở mô hình `3` khối độ phủ `77.97%`, và `55.37%` khi hoán đổi `Parks`).
5. **Q5 — `484` dòng `Unassigned` là chi phí dùng chung ERP chứ không phải dữ liệu lỗi ngẫu nhiên (Toàn sổ cái `35,251` dòng):** `484` dòng khuyết phòng ban (`1.37%` số dòng, `$4.05M`, `0` dòng âm) khuyết đồng thời `100%` trên `7` cột kế toán — phản ánh cơ chế hạch toán ERP cho dịch vụ dùng chung toàn thành phố, với trung vị cao hơn rõ (`$797.06` vs `$367.00`, `CLES = 0.6113`). Nếu dùng `dropna()`, ngân sách `Other Utilities` bị hụt `91.38%` và `Credit Card Processing Fees` bị hụt `87.88%`.
6. **Q6 — Dự đoán hóa đơn giá trị lớn theo tách thời gian chặt (`2025–2026`, `33,859` dòng):** Bài toán phân loại nhị phân hóa đơn giá trị lớn (`>= $10,000`, chiếm `8.98%`) áp dụng tách thời gian nghiêm ngặt (`cutoff 2025-10-05`, không rò rỉ cùng ngày), tinh chỉnh siêu tham số bằng `TimeSeriesSplit` CV trên tập Train và đánh giá một lần duy nhất trên tập Test với `Macro F1` / `F1` lớp `1` vượt xa mốc `DummyClassifier`.
