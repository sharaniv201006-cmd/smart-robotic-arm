import datetime
import os

def generate_html_report(inspection_data, session_stats, output_path="report.html"):
    """
    Generates a beautiful HTML report summarizing the inspection session.
    """
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Inspection Report</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; color: #333; margin: 0; padding: 40px; }}
            .container {{ max-width: 900px; margin: auto; background: white; padding: 40px; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }}
            h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
            .stats {{ display: flex; gap: 20px; margin: 30px 0; }}
            .stat-box {{ flex: 1; padding: 20px; text-align: center; border-radius: 8px; font-size: 24px; font-weight: bold; color: white; }}
            .bg-blue {{ background: #3498db; }}
            .bg-green {{ background: #2ecc71; }}
            .bg-red {{ background: #e74c3c; }}
            .stat-box span {{ display: block; font-size: 14px; font-weight: normal; margin-top: 5px; opacity: 0.8; }}
            .table-container {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
            th {{ background-color: #f8f9fa; color: #2c3e50; font-weight: 600; }}
            .row-pass {{ background-color: rgba(46, 204, 113, 0.1); }}
            .row-defect {{ background-color: rgba(231, 76, 60, 0.1); }}
            .footer {{ margin-top: 50px; text-align: center; font-size: 12px; color: #7f8c8d; }}
            .badge {{ padding: 5px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; color: white; }}
            .badge-pass {{ background: #2ecc71; }}
            .badge-defect {{ background: #e74c3c; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Automated Quality Inspection Report</h1>
            <p><strong>Date:</strong> {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            <p><strong>System:</strong> Smart Robotic Arm Vision Controller v1.0</p>
            
            <div class="stats">
                <div class="stat-box bg-blue">
                    {session_stats['total']}
                    <span>Total Inspected</span>
                </div>
                <div class="stat-box bg-green">
                    {session_stats['pass']}
                    <span>Passed Items</span>
                </div>
                <div class="stat-box bg-red">
                    {session_stats['defect']}
                    <span>Defective Items</span>
                </div>
            </div>

            <h2>Recent Inspections</h2>
            <table class="table-container">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Time</th>
                        <th>Status</th>
                        <th>Defect Reason</th>
                        <th>IK Target Angle (Base)</th>
                    </tr>
                </thead>
                <tbody>
    """
    
    for item in reversed(inspection_data[-10:]):  # Show last 10
        status_class = "row-pass" if item['status'] == "PASS" else "row-defect"
        badge_class = "badge-pass" if item['status'] == "PASS" else "badge-defect"
        
        target_info = "N/A"
        if item.get('ik_result') and item['ik_result'].get('reachable'):
            target_info = f"{item['ik_result']['angles'][0]}°"

        html_content += f"""
                    <tr class="{status_class}">
                        <td>#{item['id']}</td>
                        <td>{item['time']}</td>
                        <td><span class="badge {badge_class}">{item['status']}</span></td>
                        <td>{item['defect_reason']}</td>
                        <td>{target_info}</td>
                    </tr>
        """
        
    html_content += """
                </tbody>
            </table>
            
            <div class="footer">
                &copy; 2026 Smart Robotic Inspection System. Strictly Confidential.
            </div>
        </div>
    </body>
    </html>
    """
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    return output_path

if __name__ == "__main__":
    generate_html_report([
        {"id": 1, "time": "10:00:00", "status": "PASS", "defect_reason": "None", "ik_result": {}},
        {"id": 2, "time": "10:00:05", "status": "DEFECT", "defect_reason": "Shape Deformation", "ik_result": {"reachable": True, "angles": [45.0, -10.0, 5.0, 0, 0, 0]}}
    ], {"total": 2, "pass": 1, "defect": 1})
    print("Report generated.")
