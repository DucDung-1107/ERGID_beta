import os
import subprocess
import time

SERVICE_DIR = os.path.join(os.path.dirname(__file__), '..', 'service')

def is_api_script(filename):
    return filename.endswith('.py') and not filename.startswith('__')

def main():
    # Liệt kê tất cả các file .py trong thư mục service, loại bỏ __pycache__ và các file không phải API
    service_files = [f for f in os.listdir(SERVICE_DIR) if f.endswith('.py') and not f.startswith('__')]

    # Map tên file sang tên service dễ hiểu
    service_name_map = {
        'exact_service.py': 'Extract & Gantt Service',
        'riskgen_service.py': 'RiskGen Service',
        'contract_service.py': 'Contract Analysis Service',
        'contract.py': 'Contract Analysis (Legacy) Service',
        'user_auth_service.py': 'User Auth Service',
        'auth_service.py': 'Auth Service',
    }

    # Gán port tự động, bắt đầu từ 8001
    base_port = 8001
    services = []
    for idx, fname in enumerate(service_files):
        name = service_name_map.get(fname, fname.replace('.py', '').replace('_', ' ').title())
        module = f"service.{fname.replace('.py', '')}:app"
        port = base_port + idx
        services.append({
            "name": name,
            "module": module,
            "port": port
        })

    processes = []

    for svc in services:
        print(f"\nĐang khởi động {svc['name']}...")
        proc = subprocess.Popen([
            "uvicorn",
            svc["module"],
            "--host", "0.0.0.0",
            "--port", str(svc["port"]),
            "--reload"
        ])
        processes.append(proc)
        print(f"{svc['name']} đã bật: http://localhost:{svc['port']}/docs")
        time.sleep(2)  # Đợi 2s cho mỗi service khởi động

    print("\nTất cả service đã được bật. Nhấn Ctrl+C để dừng.")

    try:
        for proc in processes:
            proc.wait()
    except KeyboardInterrupt:
        print("\nĐang tắt các service...")
        for proc in processes:
            proc.terminate()

if __name__ == '__main__':
    main()