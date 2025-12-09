from fastapi import APIRouter, Depends
from typing import List, Dict, Any
from ....database.database import get_db
from ....utils.hardware import get_hardware_scanner

router = APIRouter()


@router.get("/telemetry", response_model=Dict[str, Any])
async def get_system_telemetry():
    """
    Mendapatkan data telemetri sistem real-time
    Format data mengikuti spesifikasi dari PRD
    """
    scanner = get_hardware_scanner()
    telemetry_data = scanner.scan_system()
    return telemetry_data


@router.get("/devices", response_model=List[Dict[str, Any]])
async def get_available_devices():
    """
    Mendapatkan daftar perangkat keras yang tersedia
    """
    scanner = get_hardware_scanner()
    system_info = scanner.scan_system()
    
    devices = []
    # Tambahkan CPU info
    cpu_info = system_info["cpu"]
    devices.append({
        "type": "cpu",
        "name": cpu_info["model"],
        "id": "cpu",
        "specifications": {
            "cores": cpu_info["logical_cores"],
            "physical_cores": cpu_info["physical_cores"],
            "temperature": cpu_info["temperature_c"]
        }
    })
    
    # Tambahkan GPU info
    for gpu in system_info["gpus"]:
        devices.append({
            "type": "gpu",
            "name": gpu["name"],
            "id": gpu["uuid"],
            "specifications": {
                "memory": gpu["memory"]["total_mb"],
                "temperature": gpu["temperature_c"],
                "compute_capability": gpu.get("compute_capability", "N/A")
            }
        })
    
    return devices