import os
import pandas as pd
from io import BytesIO
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


class ExportManager:
    @staticmethod
    def to_csv(df, filename):
        os.makedirs("results", exist_ok=True)
        path = os.path.join("results", filename)
        df.to_csv(path, index=False)
        return path

    @staticmethod
    def to_excel(df, cluster_summary, cluster_interpretations):
        buf = BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            # 1. Ghi dữ liệu thô ra các sheet trước
            df.to_excel(writer, sheet_name="Danh sách khách hàng", index=False)
            cluster_summary.to_excel(writer, sheet_name="Báo cáo phân tích nhóm")
            
            interp_df = pd.DataFrame([
                {"Mã nhóm": k, "Tên phân khúc": v["TenCum"], "Mô tả chi tiết hành vi": v["NhanXet"]}
                for k, v in cluster_interpretations.items()
            ])
            interp_df.to_excel(writer, sheet_name="Diễn giải ý nghĩa", index=False)
            
            # Lấy workbook để bắt đầu trang trí thủ công
            workbook = writer.book
            
            # --- Định nghĩa bộ Style cực đẹp ---
            font_family = "Segoe UI"
            
            # Header Style (Xanh Navy Navy sang trọng)
            header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
            header_font = Font(name=font_family, size=11, bold=True, color="FFFFFF")
            
            # Data Style thông thường
            data_font = Font(name=font_family, size=11)
            
            # Highlight nhóm VIP, trung thành, rời bỏ
            color_map_fills = {
                "Khách hàng VIP": PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid"), # Vàng nhạt
                "Khách hàng có nguy cơ rời bỏ": PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"), # Đỏ cam nhạt
                "Khách hàng trung thành": PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid"), # Xanh lá nhạt
                "Khách hàng tiềm năng": PatternFill(start_color="DDEBF7", end_color="DDEBF7", fill_type="solid"), # Xanh dương nhạt
            }
            
            # Căn lề
            align_center = Alignment(horizontal="center", vertical="center")
            align_left = Alignment(horizontal="left", vertical="center")
            align_right = Alignment(horizontal="right", vertical="center")
            
            # Đường viền mỏng tinh tế
            thin_border = Border(
                left=Side(style='thin', color='D9D9D9'),
                right=Side(style='thin', color='D9D9D9'),
                top=Side(style='thin', color='D9D9D9'),
                bottom=Side(style='thin', color='D9D9D9')
            )

            # 2. Trang trí Sheet: Danh sách khách hàng
            ws1 = workbook["Danh sách khách hàng"]
            ws1.views.sheetView[0].showGridLines = True
            
            # Tô màu header sheet 1
            for col_idx in range(1, ws1.max_column + 1):
                cell = ws1.cell(row=1, column=col_idx)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = align_center
            
            # Format dữ liệu khách hàng
            # Tìm xem cột tiền tệ (Monetary) và Cụm nằm ở đâu để format đặc biệt
            monetary_idx = None
            cluster_idx = None
            for col_idx in range(1, ws1.max_column + 1):
                col_name = ws1.cell(row=1, column=col_idx).value
                if col_name and any(k in str(col_name).lower() for k in ["monetary", "giatri", "gia_tri", "money"]):
                    monetary_idx = col_idx
                if col_name == "Cluster":
                    cluster_idx = col_idx
                    
            for row in range(2, ws1.max_row + 1):
                for col in range(1, ws1.max_column + 1):
                    cell = ws1.cell(row=row, column=col)
                    cell.font = data_font
                    cell.border = thin_border
                    
                    # Căn lề số vs chữ
                    if isinstance(cell.value, (int, float)):
                        cell.alignment = align_right
                    else:
                        cell.alignment = align_left
                        
                    # Định dạng cột tiền tệ
                    if col == monetary_idx and isinstance(cell.value, (int, float)):
                        cell.number_format = '#,##0" đ"'
                        
                    # Tô màu dòng theo Nhóm dựa trên giải nghĩa
                    if col == cluster_idx and cluster_interpretations:
                        cluster_val = cell.value
                        if cluster_val in cluster_interpretations:
                            group_name = cluster_interpretations[cluster_val]["TenCum"]
                            if group_name in color_map_fills:
                                # Tô màu cho toàn bộ hàng đó
                                for c in range(1, ws1.max_column + 1):
                                    ws1.cell(row=row, column=c).fill = color_map_fills[group_name]

            # 3. Trang trí Sheet: Báo cáo phân tích nhóm
            ws2 = workbook["Báo cáo phân tích nhóm"]
            ws2.views.sheetView[0].showGridLines = True
            
            # Đổi tên ô A1 trống thành "Mã nhóm"
            ws2.cell(row=1, column=1).value = "Mã nhóm"
            
            # Tô màu header sheet 2
            for col_idx in range(1, ws2.max_column + 1):
                cell = ws2.cell(row=1, column=col_idx)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = align_center
                
            # Định dạng bảng phân tích nhóm
            # Tìm cột tiền tệ trong sheet summary
            mon_summary_idx = []
            for col_idx in range(1, ws2.max_column + 1):
                val = ws2.cell(row=1, column=col_idx).value
                if val and any(k in str(val).lower() for k in ["monetary", "giatri", "gia_tri"]):
                    mon_summary_idx.append(col_idx)

            for row in range(2, ws2.max_row + 1):
                # Lấy tên nhóm ở cột 2
                group_name = ws2.cell(row=row, column=2).value
                row_fill = color_map_fills.get(group_name, PatternFill(fill_type=None))
                
                for col in range(1, ws2.max_column + 1):
                    cell = ws2.cell(row=row, column=col)
                    cell.font = data_font
                    cell.border = thin_border
                    if row_fill.fill_type:
                        cell.fill = row_fill
                    
                    if isinstance(cell.value, (int, float)):
                        cell.alignment = align_right
                    else:
                        cell.alignment = align_left
                        
                    # Format tiền tệ
                    if col in mon_summary_idx and isinstance(cell.value, (int, float)):
                        cell.number_format = '#,##0" đ"'

            # 4. Trang trí Sheet: Diễn giải ý nghĩa
            ws3 = workbook["Diễn giải ý nghĩa"]
            ws3.views.sheetView[0].showGridLines = True
            
            # Tô màu header sheet 3
            for col_idx in range(1, ws3.max_column + 1):
                cell = ws3.cell(row=1, column=col_idx)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = align_center

            for row in range(2, ws3.max_row + 1):
                group_name = ws3.cell(row=row, column=2).value
                row_fill = color_map_fills.get(group_name, PatternFill(fill_type=None))
                
                for col in range(1, ws3.max_column + 1):
                    cell = ws3.cell(row=row, column=col)
                    cell.font = data_font
                    cell.border = thin_border
                    if row_fill.fill_type:
                        cell.fill = row_fill
                    
                    if col == 1:
                        cell.alignment = align_center
                    else:
                        cell.alignment = align_left

            # 5. Tự động giãn cột (Auto-fit) cho cả 3 sheet để tránh lỗi ###
            for sheet in workbook.worksheets:
                for col in sheet.columns:
                    max_len = 0
                    col_letter = get_column_letter(col[0].column)
                    for cell in col:
                        if cell.value:
                            # Tính độ dài chuỗi để giãn dòng
                            val_str = str(cell.value)
                            if cell.number_format and 'đ' in cell.number_format:
                                val_str += " đ" # Cộng thêm ký tự đ để không bị hẹp
                            max_len = max(max_len, len(val_str))
                    # Đặt kích thước cột rộng hơn chiều dài max một chút
                    sheet.column_dimensions[col_letter].width = max(max_len + 4, 12)

        return buf.getvalue()