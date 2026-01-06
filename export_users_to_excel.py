#!/usr/bin/env python3
"""
DETECTIFY - Developer Export Tool
Export all users and scan history to Excel spreadsheet
(For Developer Use Only - Run from this folder)
"""

from app_auth import app, db, User
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

def export_users_to_excel():
    """Export all users to Excel spreadsheet"""
    try:
        print("=" * 70)
        print("DETECTIFY - User Export Tool")
        print("=" * 70)
        
        with app.app_context():
            # Get all users from database
            users = User.query.all()
            
            if not users:
                print("✗ No users found in database")
                return
            
            print(f"✓ Found {len(users)} users")
            
            # Create workbook
            wb = Workbook()
            
            # ==================== SUMMARY SHEET ====================
            ws_summary = wb.active
            ws_summary.title = "Summary"
            
            # Define styles
            header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=14)
            stat_fill = PatternFill(start_color="E8E8E8", end_color="E8E8E8", fill_type="solid")
            stat_font = Font(bold=True, size=11)
            border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
            left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)
            
            # Add title
            ws_summary.merge_cells('A1:D1')
            title_cell = ws_summary['A1']
            title_cell.value = "DETECTIFY - User Analytics Summary"
            title_cell.font = header_font
            title_cell.fill = header_fill
            title_cell.alignment = center_align
            title_cell.border = border
            
            # Add statistics
            total_users = len(users)
            total_scans = sum(len(user.histories) for user in users)
            export_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            stats = [
                ("Total Users", total_users),
                ("Total Scans", total_scans),
                ("Export Date", export_date),
            ]
            
            for row_num, (stat_name, stat_value) in enumerate(stats, 3):
                label_cell = ws_summary.cell(row=row_num, column=1)
                label_cell.value = stat_name
                label_cell.font = stat_font
                label_cell.fill = stat_fill
                label_cell.border = border
                label_cell.alignment = left_align
                
                value_cell = ws_summary.cell(row=row_num, column=2)
                value_cell.value = stat_value
                value_cell.border = border
                value_cell.alignment = center_align
            
            ws_summary.column_dimensions['A'].width = 25
            ws_summary.column_dimensions['B'].width = 30
            
            # ==================== USERS SHEET ====================
            ws_users = wb.create_sheet("Users")
            
            # Add headers
            headers = ["User ID", "Username", "Email", "Created Date", "Last Updated", "Total Scans"]
            for col_num, header in enumerate(headers, 1):
                cell = ws_users.cell(row=1, column=col_num)
                cell.value = header
                cell.fill = header_fill
                cell.font = Font(bold=True, color="FFFFFF", size=11)
                cell.alignment = center_align
                cell.border = border
            
            # Set column widths
            ws_users.column_dimensions['A'].width = 12
            ws_users.column_dimensions['B'].width = 18
            ws_users.column_dimensions['C'].width = 30
            ws_users.column_dimensions['D'].width = 20
            ws_users.column_dimensions['E'].width = 20
            ws_users.column_dimensions['F'].width = 15
            
            # Add user data
            for row_num, user in enumerate(users, 2):
                row_data = [
                    user.id,
                    user.username,
                    user.email,
                    user.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                    user.updated_at.strftime("%Y-%m-%d %H:%M:%S"),
                    len(user.histories)
                ]
                
                for col_num, value in enumerate(row_data, 1):
                    cell = ws_users.cell(row=row_num, column=col_num)
                    cell.value = value
                    cell.border = border
                    
                    if col_num == 1 or col_num == 6:  # ID and Total Scans columns
                        cell.alignment = center_align
                    else:
                        cell.alignment = left_align
            
            # ==================== SCAN HISTORY SHEET ====================
            ws_history = wb.create_sheet("Scan History")
            
            # Add history headers
            history_headers = ["User ID", "Username", "Scan Type", "Result", "Confidence", "Timestamp"]
            for col_num, header in enumerate(history_headers, 1):
                cell = ws_history.cell(row=1, column=col_num)
                cell.value = header
                cell.fill = header_fill
                cell.font = Font(bold=True, color="FFFFFF", size=11)
                cell.alignment = center_align
                cell.border = border
            
            # Set column widths for history sheet
            ws_history.column_dimensions['A'].width = 12
            ws_history.column_dimensions['B'].width = 18
            ws_history.column_dimensions['C'].width = 15
            ws_history.column_dimensions['D'].width = 50
            ws_history.column_dimensions['E'].width = 15
            ws_history.column_dimensions['F'].width = 20
            
            # Add history data
            history_row = 2
            for user in users:
                for scan in user.histories:
                    scan_result = scan.result[:50] + "..." if len(scan.result) > 50 else scan.result
                    confidence = f"{round(scan.confidence * 100, 1)}%" if scan.confidence else "N/A"
                    
                    scan_data = [
                        user.id,
                        user.username,
                        scan.scan_type.upper(),
                        scan_result,
                        confidence,
                        scan.timestamp.strftime("%Y-%m-%d %H:%M:%S")
                    ]
                    
                    for col_num, value in enumerate(scan_data, 1):
                        cell = ws_history.cell(row=history_row, column=col_num)
                        cell.value = value
                        cell.border = border
                        
                        if col_num in [1, 5]:  # ID and Confidence columns
                            cell.alignment = center_align
                        else:
                            cell.alignment = left_align
                    
                    history_row += 1
            
            # Save file
            filename = f"detectify_users_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            wb.save(filename)
            
            print("=" * 70)
            print(f"✓ Export successful!")
            print(f"✓ File saved: {filename}")
            print(f"✓ Users exported: {total_users}")
            print(f"✓ Scans exported: {total_scans}")
            print("=" * 70)
            
    except Exception as e:
        print(f"✗ Export failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    export_users_to_excel()
