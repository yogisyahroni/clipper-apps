import psutil
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

# Coba import pynvml, jika gagal tetap lanjutkan
try:
    import pynvml
    PYNVML_AVAILABLE = True
except ImportError:
    pynvml = None
    PYNVML_AVAILABLE = False

logger = logging.getLogger(__name__)


class HardwareScanner:
    """Kelas untuk mendeteksi dan memonitor hardware sistem"""
    
    def __init__(self):
        self.nvml_available = False
        if PYNVML_AVAILABLE:
            try:
                pynvml.nvmlInit()
                self.nvml_available = True
            except Exception as e:
                logger.warning(f"NVML tidak dapat diinisialisasi: {e}")
                self.nvml_available = False
    
    def scan_cpu(self) -> Dict[str, Any]:
        """Mendeteksi informasi CPU"""
        cpu_info = {
            "model": self._get_cpu_model(),
            "total_usage_percent": psutil.cpu_percent(interval=1),
            "cores": psutil.cpu_percent(percpu=True, interval=1),
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "temperature_c": self._get_cpu_temperature()
        }
        return cpu_info
    
    def scan_gpus(self) -> List[Dict[str, Any]]:
        """Mendeteksi informasi GPU yang tersedia"""
        gpus = []
        
        if self.nvml_available and pynvml:
            try:
                device_count = pynvml.nvmlDeviceGetCount()
                for i in range(device_count):
                    handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                    gpu_info = self._get_nvidia_gpu_info(handle, i)
                    gpus.append(gpu_info)
            except Exception as e:
                logger.error(f"Error saat mendeteksi GPU NVIDIA: {e}")
        elif not PYNVML_AVAILABLE:
            logger.warning("pynvml tidak tersedia, deteksi GPU NVIDIA dinonaktifkan")
        
        # Tambahkan GPU terdeteksi lainnya (Intel, AMD) melalui psutil
        # Untuk saat ini hanya menangani NVIDIA melalui NVML
        # Implementasi untuk AMD/Intel bisa ditambahkan kemudian
        
        return gpus
    
    def _get_cpu_model(self) -> str:
        """Mendapatkan model CPU"""
        try:
            # Untuk Windows
            import platform
            return platform.processor()
        except:
            return "Unknown CPU"
    
    def _get_cpu_temperature(self) -> Optional[float]:
        """Mendapatkan suhu CPU jika tersedia"""
        try:
            # Hanya tersedia di beberapa sistem
            temps = psutil.sensors_temperatures()
            if 'coretemp' in temps:
                # Suhu untuk CPU Intel
                return temps['coretemp'][0].current
            elif 'cpu_thermal' in temps:
                # Untuk Raspberry Pi atau sistem lain
                return temps['cpu_thermal'][0].current
            else:
                return None
        except:
            return None
    
    def _get_nvidia_gpu_info(self, handle, index: int) -> Dict[str, Any]:
        """Mendapatkan informasi GPU NVIDIA menggunakan NVML"""
        try:
            # Pastikan pynvml tersedia
            if not pynvml:
                logger.error("pynvml tidak tersedia")
                return {}
                
            # Nama GPU
            name = pynvml.nvmlDeviceGetName(handle).decode('utf-8')
            
            # UUID
            uuid = pynvml.nvmlDeviceGetUUID(handle).decode('utf-8')
            
            # Load dan penggunaan memori
            utilization = pynvml.nvmlDeviceGetUtilizationRates(handle)
            load_percent = utilization.gpu
            memory_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
            
            # Suhu
            temperature = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            
            # Fan speed
            try:
                fan_speed = pynvml.nvmlDeviceGetFanSpeed(handle)
            except:
                fan_speed = None  # Tidak semua GPU mendukung pembacaan fan speed
            
            # Versi driver dan compute capability
            try:
                compute_cap = pynvml.nvmlDeviceGetCudaComputeCapability(handle)
                compute_capability = f"{compute_cap[0]}.{compute_cap[1]}"
            except:
                compute_capability = "N/A"
            
            gpu_info = {
                "index": index,
                "name": name,
                "uuid": uuid,
                "load_percent": load_percent,
                "memory": {
                    "total_mb": memory_info.total // (1024 * 1024),
                    "used_mb": memory_info.used // (1024 * 1024),
                    "free_mb": memory_info.free // (1024 * 1024)
                },
                "temperature_c": temperature,
                "fan_speed_percent": fan_speed,
                "compute_capability": compute_capability,
                "process_active": self._is_gpu_in_use(handle)
            }
            
            return gpu_info
        except Exception as e:
            logger.error(f"Error saat mendapatkan informasi GPU: {e}")
            return {}
    
    def _is_gpu_in_use(self, handle) -> bool:
        """Memeriksa apakah GPU sedang digunakan untuk rendering/AI"""
        try:
            if not pynvml:
                return False
            procs = pynvml.nvmlDeviceGetComputeRunningProcesses(handle)
            return len(procs) > 0
        except:
            return False
    
    def scan_system(self) -> Dict[str, Any]:
        """Mendeteksi semua informasi hardware"""
        timestamp = int(datetime.now().timestamp())
        
        system_info = {
            "timestamp": timestamp,
            "cpu": self.scan_cpu(),
            "gpus": self.scan_gpus(),
            "ram": {
                "total_gb": round(psutil.virtual_memory().total / (1024**3), 2),
                "available_gb": round(psutil.virtual_memory().available / (1024**3), 2),
                "used_gb": round(psutil.virtual_memory().used / (1024**3), 2),
                "percent_used": psutil.virtual_memory().percent
            }
        }
        
        return system_info


# Fungsi untuk mendapatkan scanner hardware
def get_hardware_scanner() -> HardwareScanner:
    return HardwareScanner()