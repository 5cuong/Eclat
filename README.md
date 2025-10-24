# Eclat
Các bước để chạy chương trình
chạy theo các bước
1. python eclat.py 
2. python eclat_gui.py để hiện ra cửa sổ để chạy bộ dữ liệu

-- các biến và ý nghĩa


* Minsup:
Ngưỡng thấp nhất để một itemset được coi là "frequent" (phổ biến). Theo sách (trang 243-245, 260), support là tần suất itemset xuất hiện trong database (absolute: count; relative: phần trăm). Minsup lọc patterns ý nghĩa, tránh noise hoặc patterns hiếm. Ví dụ, minsup=1 nghĩa là itemset chỉ cần xuất hiện ít nhất 1 lần (như screenshot, dẫn đến 163 frequent items, hầu hết singletons vì data có 7 transactions với items từ 1-17)
- Support có "relative support" (%) và "absolute support" (count). Nếu relative >= min_sup, thì absolute >= min_sup count (threshold). Nhiều implementation (như Eclat) dùng absolute cho data nhỏ để tránh fraction, nhưng với data lớn (hàng triệu transactions), dùng relative % tiện hơn.
- Khi chọn percen điền 1 nghĩa là 1%. Nên bắt đầu với 0.1-1% cho large DB, test và điều chỉnh dựa trên thời gian chạy. Chọn "Percentage" để áp dụng




* Confidence
Ý nghĩa: Ngưỡng cho association rules (A => B). Theo sách (trang 247-248), confidence = support(A∪B) / support(A), đo độ tin cậy (probability B given A). Confidence cao nghĩa là rule mạnh, hữu ích cho recommendation (e.g., mua A thì mua B). Sách nhấn mạnh support-confidence framework để mining strong rules từ frequent itemsets.
- Ý nghĩa: Đo độ chắc chắn. Ví dụ, confidence 80% nghĩa là 80% trường hợp có A thì cũng có B.

* Delimiter
Cách hoạt động: Trong Read_Data_From_String(): Split row bằng delimiter. Nếu trống, default ' ' để tránh lỗi.

* FreqItems (Frequent Itemsets Dictionary)
Ý nghĩa: Lưu tất cả frequent itemsets và support. Theo sách (trang 260, 272), frequent itemsets là cơ sở cho association mining, dùng cho market basket analysis (tìm patterns phổ biến).

* Support (Support của Itemset)
Ý nghĩa: Count (absolute) hoặc tỷ lệ itemset xuất hiện. Sách (trang 243) định nghĩa support(X) = count(X) / total transactions. Để đo popularity, cơ sở cho minsup.

* Rules (List of Association Rules)
Ý nghĩa: Các quy tắc liên kết (A => B) từ frequent itemsets. Sách (trang 247) dùng cho prediction, recommendation.
Ví dụ: Rule ['4'] ==> ['3'] với support=4, confidence=80% (nếu khớp data).

* Antecendent (List of Antecedents)
Ý nghĩa: Phần antecedent (A trong A => B) từ strong rules. Dùng để phân tích patterns dẫn đến consequent.
Ví dụ: Từ rules như ['4','3'] ==> ['5'], antecedent=('4','3').