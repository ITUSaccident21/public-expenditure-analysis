# Hướng Dẫn Đóng Góp & Phối Hợp Dự Án (CONTRIBUTING)
## Đồ án: Phân tích Chi tiêu Công Thành phố Boulder (CSC17104)

Chào mừng các thành viên nhóm! Tài liệu này quy định chuẩn mực làm việc với Git, kiểm thử, phân công trách nhiệm chéo và hướng dẫn chuẩn bị vấn đáp cá nhân nhằm đảm bảo **cả 3 thành viên đều nắm vững toàn bộ quy trình Khoa học Dữ liệu** và tự tin đạt điểm tối đa trong phần Q&A với hội đồng môn học.

---

## 1.  Điều Quan Trọng Nhất (Golden Rules)
1. **Không code chung trên cùng một Notebook:** Mỗi câu hỏi phân tích làm trên một notebook riêng hoặc nhánh riêng. Code dùng chung bắt buộc chuyển hóa thành hàm trong thư mục `src/`.
2. **Clear Output trước khi commit Notebook:** Trừ notebook báo cáo cuối cùng đã merge vào `main`, tất cả commit trong quá trình làm bắt buộc phải Clear Output (`Kernel -> Restart & Clear All Outputs`) để tránh xung đột Git JSON.
3. **Không đẩy thẳng lên `main`:** 100% thay đổi đi qua Pull Request (PR) và phải có ít nhất **1 đồng đội review + chạy kiểm thử (reproduce) thành công** mới được merge.
4. **Vectorization là bắt buộc:** Cấm tuyệt đối dùng vòng lặp `for` duyệt qua từng dòng của DataFrame (`iterrows`, `itertuples`) cho các thao tác mà NumPy/Pandas đã hỗ trợ toán tử mảng.
5. **Chất vấn chéo trước khi nộp:** Không có khái niệm "phần của ai người nấy biết". Mỗi tuần tổ chức 1 buổi Mock Q&A (vấn đáp thử), thành viên này phải phản biện được kết quả của thành viên khác.

---

## 2. Ma Trận Phân Công & Trách Nhiệm 

Để đảm bảo mọi thành viên đều nắm vững các khâu từ dữ liệu thô đến mô hình hóa:

### 2.1. Phân bổ 6 Câu hỏi Phân tích (2 câu/thành viên)
| Thành viên | MSSV | Câu hỏi đảm nhiệm (Owner) | Tiêu chí chiều sâu | Phạm vi kỹ thuật & Notebook |
| :--- | :---: | :--- | :---: | :--- |
| **Nguyễn Minh Hiếu Nhân** | `24120399` | **Q1:** Mức độ tập trung nhà thầu (Pareto 80/20, HHI, Bootstrap CI, CLES)<br>**Q2:** Độ vững thứ hạng phòng ban (Trimmed Sum, Median & kiểm soát cỡ mẫu) | **D3, D5, D6**<br>**D4, D6** | • `notebooks/02_analysis_1.ipynb`<br>• Phân tích Pareto, chỉ số HHI, Mann-Whitney U, Bootstrap CI, CLES.<br>• Kiểm định độ vững thứ hạng (cắt Top `1%`, trung vị, lọc `n >= 100`) & Bump Chart. |
| **Dương Phan Minh Trí** | `24120470` | **Q3:** Nhịp điệu giải ngân `5` ngày cuối tháng & kiểm soát phòng ban<br>**Q4:** Cơ cấu Hạ tầng vs An sinh qua lăng kính `General Fund` và `Other Funds` | **D2–D6**<br>**D3–D6** | • `notebooks/02_analysis_2.ipynb`, `src/act2_utils.py`, `tests/test_act2_utils.py`<br>• Kiểm định đa kịch bản độ vững, Bootstrap CI phân tầng theo `13` phòng ban.<br>• Phân rã nguồn quỹ, kiểm định nhạy cảm `2` khối / `3` khối & hoán đổi `Parks`. |
| **Trương Huệ Trí** | `24120472` | **EDA:** Thu thập & khám phá toàn sổ cái<br>**Q5:** Kiểm toán `484` dòng khuyết phòng ban (`Unassigned`)<br>**Q6:** Bài toán ML dự đoán hóa đơn giá trị lớn (`>= $10,000`) | **EDA**<br>**D2, D3, D5**<br>**ML** | • `notebooks/01_collection_exploration.ipynb`, `02_analysis_3.ipynb`, `03_ml_question.ipynb`<br>• Kiểm toán cơ chế thiếu đồng thời `7` cột ERP & định lượng sai lệch `dropna()`.<br>• Pipeline `scikit-learn`, `Temporal Split` (`cutoff 2025-10-05`), `TimeSeriesSplit` CV, `Macro F1` / `F1` lớp `1`, Error Analysis & Permutation Importance. |

### 2.2. Ma trận Trách nhiệm theo 5 Pha Dự án
| Pha thực hiện | TV1 (Nguyễn Minh Hiếu Nhân) | TV2 (Dương Phan Minh Trí) | TV3 (Trương Huệ Trí) |
| :--- | :--- | :--- | :--- |
| **Pha 1: Data Collection** | Khảo sát dữ liệu, phối hợp kiểm tra nguồn gốc dữ liệu mở TP Boulder và khởi tạo cấu trúc phân tích Hồi 1. | Soạn thảo tài liệu nguồn gốc dữ liệu, thiết lập `environment.yml`, `.gitignore` và kiểm tra License CC0 1.0. | Tải dữ liệu thô `Accounts_Payable_Current.csv` vào `data/raw/`, kiểm tra cấu trúc cột và viết phần Data Collection. |
| **Pha 2: Data Exploration & Cleaning** | Khảo sát phân phối thuộc tính định lượng (`transaction_amount`), tập trung nhà thầu và giá trị cực trị. | Khảo sát chuỗi thời gian (`transaction_date`), phát hiện năm sai lệch/không trọn vẹn và thống nhất phạm vi năm `2025`. | Thực hiện EDA toàn diện (`01_collection_exploration.ipynb`), phân tích trùng lặp line-item và hiện tượng khuyết đồng loạt `7` cột ERP. |
| **Pha 3: Question Formulation** | Đề xuất khung **Q1** (`D3, D5, D6`: tập trung nhà thầu) và **Q2** (`D4, D6`: độ vững thứ hạng phòng ban). | Đề xuất khung **Q3** (`D2–D6`: nhịp giải ngân cuối tháng) và **Q4** (`D3–D6`: Hạ tầng vs An sinh qua nguồn quỹ). | Đề xuất khung **Q5** (`D2, D3, D5`: kiểm toán `484` dòng `Unassigned`) và **Q6** (`ML`: dự báo dòng giao dịch `>= $10,000`). |
| **Pha 4: Core Analysis & Modeling** | Triển khai `02_analysis_1.ipynb` (Pareto, HHI toàn cục & phân tầng, Cluster Bootstrap CI, CLES, Trimmed Sum, Bump Chart). | Triển khai `02_analysis_2.ipynb`, tách module `src/act2_utils.py` và viết `8` unit tests trong `tests/test_act2_utils.py`. | Triển khai `02_analysis_3.ipynb` (Q5) và `03_ml_question.ipynb` (Pipeline ML, Strict Temporal Split, Date-based `TimeSeriesSplit`, Error Analysis). |
| **Pha 5: Synthesis & Defense Prep** | Rà soát nhất quán số liệu Q1–Q2, phối hợp tổng hợp báo cáo và kiểm tra tái lập (Clean run). | Hoàn thiện `README.md`, `slides.pdf`, kiểm tra tái lập toàn bộ notebook và unit tests trên môi trường sạch. | Rà soát nhất quán EDA–Q5–Q6, phối hợp tổng duyệt slide thuyết trình và Mock Q&A nội bộ trước khi nộp. |

---

## 3. Quy Trình Làm Việc Với Git & Jupyter Notebook

### 3.1. Các bước thực hiện một Task
```bash
# 1. Kéo code mới nhất từ main
git switch main && git pull origin main

# 2. Tạo nhánh tính năng theo mã định danh
# Cú pháp: feat/q<số_câu>-<mô_tả_ngắn> hoặc feat/phase<số_pha>-<mô_tả_ngắn>
git switch -c feat/q1-vendor-concentration

# 3. Cài đặt nbstripout để tự động dọn metadata/outputs thừa của notebook
conda activate pfds-boulder
pip install nbstripout
nbstripout --install

# 4. Commit theo đúng quy chuẩn Conventional Commits
git add notebooks/02_analysis_1.ipynb
git commit -m "feat(q1): compute HHI index and vendor concentration curves (D3, D5)"

# 5. Cập nhật nhánh main mới nhất và kiểm tra conflict
git fetch origin && git merge origin/main

# 6. Đẩy lên GitHub và tạo Pull Request (PR)
git push -u origin feat/q1-vendor-concentration
```

### 3.2. Quy ước Commit
- Cú pháp: `loại(phạm_vi): nội dung tóm tắt`
- Các loại (`type`):
  - `feat`: Thêm câu hỏi phân tích, biểu đồ mới, tính năng mới.
  - `fix`: Sửa lỗi công thức, sửa lỗi rò rỉ dữ liệu, sửa bug logic.
  - `refactor`: Tách code từ notebook thành các hàm Python trong `src/`.
  - `docs`: Cập nhật markdown phân tích, README, LLM_USAGE.md.
  - `chore`: Cấu hình môi trường conda, gitignore.
- Các phạm vi (`scope`): `data`, `eda`, `clean`, `q1`, `q2`, `q3`, `q4`, `q5`, `q6-ml`, `src`.

---

## 4. Cơ Chế Review Code Chéo (Bắt Buộc Trước Khi Merge)

| Người tạo PR (Tác giả) | Reviewer chính | Nhiệm vụ bắt buộc của Reviewer |
| :---: | :---: | :--- |
| **TV1** | **TV2** | Kéo nhánh về máy, chạy lại notebook từ trên xuống dưới (`Restart and Run All`) đảm bảo ra cùng kết quả. |
| **TV2** | **TV3** | Kiểm tra biểu đồ: Đủ Title, Axis labels, Units, Legend chưa? Số liệu trong bài viết markdown có khớp biểu đồ không? |
| **TV3** | **TV1** | Kiểm tra cấu trúc code: Đã vector hóa chưa? Có phụ thuộc biến toàn cục (global state) giữa các ô không? |

### Checklist 5 Tiêu chuẩn Khi Duyệt PR:
- [ ] **Reproducibility:** Chạy `Restart & Run All` thành công 100%, không phát sinh lỗi đường dẫn tuyệt đối (bắt buộc dùng đường dẫn tương đối từ gốc project).
- [ ] **No Data Leakage:** Trong bài toán ML, các bước `fit` của Scaler/Encoder nằm hoàn toàn trong tập Train hoặc bọc trong `Pipeline`. Phân chia tập dữ liệu bằng Temporal Split.
- [ ] **Vectorization Check:** Không dùng vòng lặp `for row in df.iterrows()`. Mọi phép tính toán cột đều dùng Pandas/NumPy vectorization.
- [ ] **Chart Polish:** Biểu đồ rõ ràng, đầy đủ nhãn trục, đơn vị tính, tiêu đề và chú giải. Nhận xét markdown nêu số liệu định lượng cụ thể.
- [ ] **Q&A Comprehension:** Người review đã đọc hiểu toàn bộ phân tích và sẵn sàng trả lời thay tác giả nếu được hỏi.

---

## 5. Quy Chuẩn Kỹ Thuật (Data Science Code & Data Hygiene)

1. **Quản lý dữ liệu:**
   - Tập dữ liệu thô `data/raw/Accounts_Payable_Current.csv` (~6.5 MB, giấy phép CC0 1.0) được đính kèm sẵn để tái lập nhanh 100%, đồng thời cung cấp link tải chính thức từ City of Boulder Open Data Portal trong `README.md`. Không commit các file dữ liệu dung lượng lớn hoặc ảnh/artifact sinh tự động (như `figures/`, `.ipynb_checkpoints/`).
2. **Module hóa mã nguồn (`src/`):**
   - Các hàm dùng chung cho phân tích và ước lượng (phân loại khối chính sách, tính `CLES`, Cluster Bootstrap, phân rã nguồn quỹ) được tách vào `src/act2_utils.py`, đi kèm bộ unit tests trong `tests/test_act2_utils.py` để kiểm chứng và tái sử dụng.
3. **Quy chuẩn Machine Learning (Q6):**
   - Bắt buộc thiết lập Dummy Baseline (`DummyClassifier`) để làm mốc so sánh.
   - Bắt buộc giải thích lý do chọn metric (**Macro F1** và **F1 / Recall / Precision lớp 1 (`>= $10,000`)** thay vì chỉ dùng Accuracy vì lớp dòng giao dịch lớn chỉ chiếm `~8.98%`, mất cân bằng lớp mạnh).
   - Bắt buộc có phân tích lỗi (Error Analysis: False Negative, False Positive, `unseen_vendor`) và diễn giải thuộc tính (Permutation Importance).

---

## 6. Chiến Lược Luyện Tập Vấn Đáp (Oral Q&A Defense Strategy)

Để đảm bảo không thành viên nào bị "bắt bí" trong 10 phút hỏi đáp riêng từng người của hội đồng:

### 6.1. Ngân Hàng Câu Hỏi Giảng Viên Thường Xoáy Vào Đồ Án
1. **Khâu Dữ liệu & Tiền xử lý (Mọi thành viên đều phải trả lời được):**
   - *"Tại sao lại xuất hiện 484 dòng khuyết đồng thời ở 7 cột phân loại? Nhóm xử lý thế nào và tại sao không drop?"*
   - *"Các khoản chi có giá trị âm phản ánh nghiệp vụ kế toán gì? Xử lý chúng như thế nào khi tính tổng ngân sách?"*
   - *"Phát hiện outlier bằng phương pháp nào? Outlier trong chi tiêu công có phải là lỗi dữ liệu không hay là hợp đồng hạ tầng hợp lệ?"*
2. **Khâu Phân tích Câu hỏi Chuyên sâu (D2 – D6):**
   - *"Yếu tố nhiễu (confounder) ở câu hỏi của bạn là gì? Nếu không kiểm soát quy mô ngân sách phòng ban hoặc nguồn quỹ thì kết luận bị thiên lệch ra sao?"*
   - *"Chỉ số HHI đo lường điều gì? Ngưỡng nào được coi là thị trường nhà thầu tập trung cao độ?"*
   - *"Tại sao lại dùng Cluster Bootstrap Confidence Interval thay vì chỉ so sánh giá trị trung bình hoặc Bootstrap từng dòng đơn thuần?"*
3. **Khâu Machine Learning (Q6):**
   - *"Tại sao lại chia tập Train/Test theo thời gian (Strict Temporal Split) và dùng Date-based `TimeSeriesSplit` mà không dùng `train_test_split` ngẫu nhiên?"*
   - *"Làm thế nào để chứng minh mô hình không bị rò rỉ dữ liệu (Data Leakage) khi xử lý các nhãn nhà thầu mới xuất hiện?"*
   - *"Mô hình dự đoán sai nhiều nhất ở nhóm nhà cung cấp mới (`unseen_vendor`) hay ở những trường hợp nào? Nguyên nhân nghiệp vụ là gì?"*

### 6.2. Kế hoạch Mock Defense Nội bộ (3 ngày trước buổi báo cáo)
- **Buổi 1 (Day T-3):** TV3 đóng vai Giảng viên chất vấn TV1 và TV2 về Q1–Q4 (các tiêu chí chiều sâu `D2–D6`, thống kê & kiểm định độ vững).
- **Buổi 2 (Day T-2):** TV1 & TV2 đóng vai Giảng viên chất vấn TV3 về EDA, Q5 (`Unassigned`), và Pipeline ML Q6 (Baseline, Metric, Data Leakage, Error Analysis).
- **Buổi 3 (Day T-1):** Tổng duyệt bài thuyết trình đúng 15 phút, tập trung kể câu chuyện dữ liệu (Data Storytelling).
